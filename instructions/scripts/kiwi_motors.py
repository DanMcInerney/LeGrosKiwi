"""The safety layer every LeGrosKiwi test program goes through.

It talks to Damiao DM-J4310-2EC motors through the Damiao USB-CAN adapter
with Seeed's motorbridge library (the route Seeed's reBot arm software uses).

Requested behaviour (physical stops and coast distance need bench verification):
- Velocity control only, and no wheel spin faster than MAX_SPIN_RAD_S.
- The program requests zero speed and disables motors when its context ends.
  A broken link can prevent delivery of those commands.
- Two watchdogs:
  * In the program: if no command has been sent for WATCHDOG_S seconds (the
    program has hung), a separate thread attempts to disable the motors and kills the
    program.
  * In each motor: its communication-loss protection is set to
    CAN_TIMEOUT_MS. If commands stop arriving for that long, for any reason
    including a crashed laptop or a pulled USB cable, the firmware is expected to
    remove torque and report fault D ("communication lost"). Wheels may coast.
    motorbridge writes this as
    register 9 (TIMEOUT) in units of 50 microseconds; it is not saved to the
    motor's memory, so it is set again every time a program starts.
- It stops with a clear message if a motor does not answer or reports a fault.

Everything it uses is set in the constants below. Nothing is read from
elsewhere.
"""
from __future__ import annotations

import math
import os
import sys
import threading
import time

MODEL = "4310"              # motorbridge's name for the DM-J4310 family
FEEDBACK_OFFSET = 0x10      # master (feedback) ID = CAN ID + 0x10, as on the arm
SERIAL_BAUD = 921600        # the USB-CAN adapter's serial speed, as in Seeed's examples
MAX_SPIN_RAD_S = 4.0        # hard cap: 38 rpm, 0.30 m/s at the rim of a 152 mm wheel
CAN_TIMEOUT_MS = 200        # firmware communication-loss timeout, verified at startup
LOOP_S = 0.02               # send commands 50 times a second
FEEDBACK_EVERY = 5          # ask each motor for its state every 5th loop (10 times a second)
WATCHDOG_S = 0.5            # program watchdog
FEEDBACK_STALE_S = 0.5      # a motor that has not answered for this long is treated as lost
REPORT_EVERY_S = 1.0        # print the motors' state this often
MIN_MOTORBRIDGE = (0, 6, 0)

FAULTS = {0x3: "output shaft calibration error", 0x4: "sensor output error", 0x5: "motor encoder calibration error",
          0x8: "over-voltage", 0x9: "under-voltage", 0xA: "over-current",
          0xB: "driver over-temperature", 0xC: "motor coil over-temperature",
          0xD: "communication lost", 0xE: "overload"}
WHEEL_NAMES = {1: "front-left", 2: "rear-left", 3: "rear-right", 4: "front-right"}


class MotorProblem(RuntimeError):
    """A motor did not answer, or reported a fault."""


def load_motorbridge():
    try:
        import motorbridge
    except ImportError as e:
        raise SystemExit("motorbridge is not installed. Run:  pip install motorbridge   "
                         "(inside the environment you made in stage 1)") from e
    version = tuple(int(p) for p in motorbridge.__version__.split(".")[:3])
    if version < MIN_MOTORBRIDGE:
        raise SystemExit(f"motorbridge {motorbridge.__version__} is too old; these programs need "
                         f"{'.'.join(map(str, MIN_MOTORBRIDGE))} or newer. Run:  pip install -U motorbridge")
    return motorbridge


def name(motor_id: int) -> str:
    return f"motor {motor_id} ({WHEEL_NAMES.get(motor_id, 'bench')})"


def ask_to_start(lines: list[str]) -> None:
    """Print what is about to happen and wait for Enter. Ctrl-C here ends the
    program before anything moves."""
    print()
    for line in lines:
        print("  " + line)
    print()
    input("Wheels off the ground, hands and cables clear, stop button within reach? Press Enter to start, Ctrl-C to cancel. ")


def read_states(port: str, ids: list[int]) -> None:
    """Read and print each motor's state without enabling anything."""
    mb = load_motorbridge()
    print(f"Opening {port} (reading only, motors stay disabled)")
    ctrl = mb.Controller.from_dm_serial(port, SERIAL_BAUD)
    try:
        motors = {i: ctrl.add_damiao_motor(i, i + FEEDBACK_OFFSET, MODEL) for i in ids}
        snaps = _wait_for_feedback(ctrl, motors)
        for i, snap in snaps.items():
            print("  " + _describe(i, snap.state))
    finally:
        ctrl.close()


def _wait_for_feedback(ctrl, motors: dict, timeout_s: float = 1.0, *, enabling: bool = False) -> dict:
    deadline = time.monotonic() + timeout_s
    snaps = {}
    while time.monotonic() < deadline and len(snaps) < len(motors):
        for i, m in motors.items():
            m.request_feedback()
        time.sleep(LOOP_S)
        ctrl.poll_feedback_once()
        for i, m in motors.items():
            s = m.get_state_snapshot()
            if s is None or s.feedback_age_s >= FEEDBACK_STALE_S:
                continue
            if enabling and s.state.status_code != 1:
                if s.state.status_code == 0:
                    continue
                raise MotorProblem(f"Enable failed. {_describe(i, s.state)}")
            snaps[i] = s
    missing = [i for i in motors if i not in snaps]
    if missing:
        if enabling:
            raise MotorProblem("No enabled-state acknowledgement from " + ", ".join(name(i) for i in missing))
        raise MotorProblem(
            "No answer from " + ", ".join(name(i) for i in missing) + ". Check: power is on and the stop button is "
            "released; the motor's light is on; the CAN lead is plugged into the adapter; the motor really has this "
            "CAN ID (see stage 1, 'Set the motor's ID'); the --port is right.")
    return snaps


def _describe(motor_id: int, st) -> str:
    status = {0: "disabled", 1: "enabled"}.get(st.status_code, FAULTS.get(st.status_code, f"code {st.status_code}"))
    return (f"{name(motor_id)}: speed {st.vel:+.2f} rad/s, position {st.pos:+.2f} rad, "
            f"driver {st.t_mos:.0f} C, coil {st.t_rotor:.0f} C, status {status}")


class Motors:
    """Use as `with Motors(port, [1, 2]) as motors:`. On entry: checks every
    motor reports disabled without faults, checks the motor-side timeout, selects
    velocity mode and enables. On exit, however the block ends: commands zero
    speed, disables every motor and closes the adapter."""

    def __init__(self, port: str, ids: list[int]):
        self.port, self.ids = port, list(ids)
        self.ctrl = None
        self.motors = {}
        self.last_cmd = {i: 0.0 for i in self.ids}
        self._kick = time.monotonic()
        self._stopping = threading.Event()
        self._watchdog = None
        self._loops = 0
        self._last_report = 0.0

    def __enter__(self) -> "Motors":
        mb = load_motorbridge()
        print(f"Opening {self.port}")
        self.ctrl = mb.Controller.from_dm_serial(self.port, SERIAL_BAUD)
        try:
            self.motors = {i: self.ctrl.add_damiao_motor(i, i + FEEDBACK_OFFSET, MODEL) for i in self.ids}
            snapshots = _wait_for_feedback(self.ctrl, self.motors)
            for i, snap in snapshots.items():
                if snap.state.status_code != 0:
                    raise MotorProblem(f"Expected a disabled drive. {_describe(i, snap.state)}. "
                                       "Inspect the drive and resolve its state before enabling.")
            for i, m in self.motors.items():
                m.set_can_timeout_ms(CAN_TIMEOUT_MS)
                # Damiao TIMEOUT (register 9) uses 50 microsecond ticks.
                if m.get_register_u32(9, 1000) != CAN_TIMEOUT_MS * 20:
                    raise MotorProblem(f"{name(i)} did not confirm its communication timeout")
                m.ensure_mode(mb.Mode.VEL, 1000)
            print(f"Motor-side timeout set to {CAN_TIMEOUT_MS} ms; velocity mode selected.")
            for m in self.motors.values():
                m.enable()
            _wait_for_feedback(self.ctrl, self.motors, enabling=True)
            print("Motors enabled: " + ", ".join(name(i) for i in self.ids))
            self._kick = time.monotonic()
            self._watchdog = threading.Thread(target=self._watch, name="watchdog", daemon=True)
            self._watchdog.start()
        except BaseException:
            self._stop()
            raise
        return self

    def __exit__(self, exc_type, exc, tb) -> bool:
        problems = self._stop()
        if problems and exc is None:
            raise MotorProblem("stopping failed: " + "; ".join(problems))
        return False

    def command(self, spins: dict[int, float]) -> None:
        """Send one velocity command (rad/s) to each motor named in spins.
        Refuses any speed over MAX_SPIN_RAD_S."""
        for i, s in spins.items():
            if i not in self.motors:
                raise ValueError(f"motor {i} was not opened")
            if not math.isfinite(s) or abs(s) > MAX_SPIN_RAD_S + 1e-9:
                raise ValueError(f"{name(i)}: {s:+.2f} rad/s is over the {MAX_SPIN_RAD_S} rad/s cap")
        for i, s in spins.items():
            self.motors[i].send_vel(float(s))
            self.last_cmd[i] = float(s)
        self._loops += 1
        if self._loops % FEEDBACK_EVERY == 0:
            for m in self.motors.values():
                m.request_feedback()
        self.ctrl.poll_feedback_once()
        self._check()
        self._kick = time.monotonic()

    def hold(self, spins: dict[int, float], seconds: float) -> None:
        """Keep sending the same command for `seconds`, printing the state."""
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            self.command(spins)
            time.sleep(LOOP_S)

    def _check(self) -> None:
        now = time.monotonic()
        lines = []
        for i, m in self.motors.items():
            snap = m.get_state_snapshot()
            if snap is None or snap.feedback_age_s > FEEDBACK_STALE_S:
                raise MotorProblem(f"{name(i)} stopped answering. Was the stop button pressed, or a cable pulled?")
            status = snap.state.status_code
            if status == 0:
                raise MotorProblem(f"{name(i)} unexpectedly disabled while driving")
            if status != 1:
                raise MotorProblem(f"{name(i)} reports a fault: {FAULTS.get(status, f'unknown status {status}')}")
            lines.append(f"  cmd {self.last_cmd[i]:+.2f} | " + _describe(i, snap.state))
        if now - self._last_report >= REPORT_EVERY_S:
            self._last_report = now
            print("\n".join(lines), flush=True)

    def _watch(self) -> None:
        while not self._stopping.wait(0.05):
            if time.monotonic() - self._kick > WATCHDOG_S:
                print(f"\nWATCHDOG: no motor command for {WATCHDOG_S} s. Disabling the motors and ending the program.",
                      file=sys.stderr, flush=True)
                t = threading.Thread(target=self.ctrl.disable_all, daemon=True)
                t.start()
                t.join(0.3)
                os._exit(3)

    def _stop(self) -> list[str]:
        """Zero speed, disable, close. Returns what went wrong, after telling the user."""
        self._stopping.set()
        if self.ctrl is None:
            return []
        problems = []
        for i, m in self.motors.items():
            try:
                m.send_vel(0.0)
            except Exception as e:  # keep going: disabling matters more
                problems.append(f"zero speed to {name(i)}: {e}")
        try:
            self.ctrl.disable_all()
        except Exception as e:
            problems.append(f"disable: {e}")
        try:
            self.ctrl.shutdown()
            self.ctrl.close()
        except Exception as e:
            problems.append(f"closing the adapter: {e}")
        self.ctrl = None
        if problems:
            print("\nCOULD NOT CONFIRM THE MOTORS STOPPED (" + "; ".join(problems) + ").\n"
                  "Use the physical power cut now and wait for motion to cease.", file=sys.stderr, flush=True)
        else:
            print("Motor disable requested. Confirm the wheels have stopped before approaching.", flush=True)
        return problems
