"""Drive the four-wheel base from the keyboard. Stage 4.

    python drive_base.py --port /dev/ttyACM0 --positive-turns ccw
    python drive_base.py --port COM5 --positive-turns cw --speed 0.15

--positive-turns is what you wrote down in stage 1: which way the motor's
output disc turned, as you looked at the disc, when spin_one.py said
POSITIVE. There is no default, on purpose.

Keys (holding a key repeats it; the speed ramp begins HOLD_S after the last movement key):
    w / s   forward / back          a / d   sideways left / right
    q / e   turn left / right       space   begin the stop ramp
    + / -   faster / slower         x       quit (Ctrl-C also quits)

Settings and safety limits are here and in kiwi_motors.py. Untested on real motors.
"""
import argparse
import os
import queue
import sys
import threading
import time

import kinematics as kin
import kiwi_motors as km

MAX_SPEED_M_S = 0.3        # BASE.md: capped at 0.3 m/s to begin with
MAX_TURN_RAD_S = 0.8       # wheel rim 0.27 m/s when turning on the spot
ACCEL_M_S2 = 0.3           # how quickly the base speeds up and slows down
TURN_ACCEL_RAD_S2 = 1.0
HOLD_S = 0.7               # a key press keeps the base moving this long; holding the key repeats it
MOVES = {"w": (1, 0, 0), "s": (-1, 0, 0), "a": (0, 1, 0), "d": (0, -1, 0), "q": (0, 0, 1), "e": (0, 0, -1)}


class Keys:
    """Reads single key presses without waiting for Enter, on Windows and
    Linux. When the input is not a keyboard (a pipe), reads it as it comes."""

    def __enter__(self):
        self.fd = sys.stdin.fileno()
        self.windows = os.name == "nt"
        self.saved = None
        self.piped = None
        if not sys.stdin.isatty():
            self.piped = queue.SimpleQueue()
            threading.Thread(target=self._read_pipe, daemon=True).start()
        elif not self.windows:
            import termios
            import tty
            self.saved = termios.tcgetattr(self.fd)
            tty.setcbreak(self.fd)
        return self

    def __exit__(self, *exc):
        if self.saved is not None:
            import termios
            termios.tcsetattr(self.fd, termios.TCSADRAIN, self.saved)
        return False

    def _read_pipe(self):
        # Use the same text stream as the startup prompt, which may have
        # already buffered keys following Enter. An idle pipe must never
        # block the motor command loop.
        try:
            while True:
                ch = sys.stdin.read(1) or "x"
                self.piped.put(ch)
                if ch.lower() == "x":
                    return
        except (OSError, UnicodeError) as error:
            self.piped.put(error)

    def read(self) -> str:
        """Every key pressed since the last call ('' if none). 'x' at end of input."""
        if self.piped is not None:
            out = []
            while True:
                try:
                    ch = self.piped.get_nowait()
                except queue.Empty:
                    return "".join(out)
                if isinstance(ch, Exception):
                    raise ch
                out.append(ch)
        if self.windows:
            import msvcrt
            out = ""
            while msvcrt.kbhit():
                out += msvcrt.getwch()
            return out
        import select
        out = b""
        while select.select([self.fd], [], [], 0)[0]:
            chunk = os.read(self.fd, 64)
            if not chunk:
                return out.decode(errors="ignore") + "x"
            out += chunk
        return out.decode(errors="ignore")


def ramp(now: float, target: float, step: float) -> float:
    return now + max(-step, min(step, target - now))


def main() -> None:
    p = argparse.ArgumentParser(description="Drive the base from the keyboard, slowly.")
    p.add_argument("--port", required=True, help="the USB-CAN adapter: /dev/ttyACM0 on Linux, COM5 (or similar) on Windows")
    p.add_argument("--positive-turns", required=True, choices=["ccw", "cw"],
                   help="from stage 1: the way the output disc turned for a positive command, looking at the disc")
    p.add_argument("--speed", type=float, default=0.1, help=f"m/s for w/s/a/d, default 0.1; at most {MAX_SPEED_M_S}")
    p.add_argument("--turn", type=float, default=0.3, help=f"rad/s for q/e, default 0.3; at most {MAX_TURN_RAD_S}")
    a = p.parse_args()
    if not 0 < a.speed <= MAX_SPEED_M_S:
        p.error(f"--speed must be more than 0 and at most {MAX_SPEED_M_S} m/s")
    if not 0 < a.turn <= MAX_TURN_RAD_S:
        p.error(f"--turn must be more than 0 and at most {MAX_TURN_RAD_S} rad/s")

    speed, turn = a.speed, a.turn
    try:
        km.ask_to_start([f"Base on {a.port}, motors 1 to 4, positive turns {a.positive_turns}.",
                         f"Speed {speed} m/s, turn {turn} rad/s; caps {MAX_SPEED_M_S} m/s and {MAX_TURN_RAD_S} rad/s.",
                         "w/s forward/back, a/d sideways, q/e turn, space stop, +/- faster/slower, x quit."])
        with km.Motors(a.port, list(kin.IDS)) as motors, Keys() as keys:
            target, now_cmd = (0.0, 0.0, 0.0), [0.0, 0.0, 0.0]
            last_key = -1e9
            label = "stopped"
            quit_ = False
            while not quit_:
                t = time.monotonic()
                for ch in keys.read().lower():
                    if ch in MOVES:
                        f, l, r = MOVES[ch]
                        target = (f * speed, l * speed, r * turn)
                        label = {"w": "forward", "s": "back", "a": "left", "d": "right",
                                 "q": "turn left", "e": "turn right"}[ch]
                        last_key = t
                    elif ch == " ":
                        target, label = (0.0, 0.0, 0.0), "zero speed requested"
                    elif ch in "+=":
                        speed = min(MAX_SPEED_M_S, round(speed + 0.05, 2))
                        turn = min(MAX_TURN_RAD_S, round(turn + 0.1, 2))
                        print(f"\nspeed {speed} m/s, turn {turn} rad/s")
                    elif ch == "-":
                        speed = max(0.05, round(speed - 0.05, 2))
                        turn = max(0.1, round(turn - 0.1, 2))
                        print(f"\nspeed {speed} m/s, turn {turn} rad/s")
                    elif ch == "x":
                        quit_ = True
                        break
                if quit_:
                    break
                if t - last_key > HOLD_S and target != (0.0, 0.0, 0.0):
                    target, label = (0.0, 0.0, 0.0), "zero target (key released)"
                dv, dw = ACCEL_M_S2 * km.LOOP_S, TURN_ACCEL_RAD_S2 * km.LOOP_S
                now_cmd = [ramp(now_cmd[0], target[0], dv), ramp(now_cmd[1], target[1], dv),
                           ramp(now_cmd[2], target[2], dw)]
                spins = kin.scale_to_cap(kin.wheel_spins(*now_cmd), km.MAX_SPIN_RAD_S)
                cmds = kin.motor_commands(spins, a.positive_turns)
                motors.command(dict(zip(kin.IDS, cmds)))
                print(f"\r{label:24s} forward {now_cmd[0]:+.2f} m/s  left {now_cmd[1]:+.2f} m/s  "
                      f"turn {now_cmd[2]:+.2f} rad/s   ", end="", flush=True)
                time.sleep(km.LOOP_S)
            print()
        print("Done.")
    except km.MotorProblem as e:
        print(f"\nSTOPPED: {e}", file=sys.stderr)
        sys.exit(2)
    except KeyboardInterrupt:
        print("\nStopped by Ctrl-C.")
        sys.exit(130)


if __name__ == "__main__":
    main()
