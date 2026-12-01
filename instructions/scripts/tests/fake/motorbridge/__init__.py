"""A stand-in for the motorbridge package, for testing the programs without
motors. Built from motorbridge 0.6.1's Python source and Damiao's manual, not
from recorded hardware behaviour:
- a motor that is present answers every command and feedback request;
- once enabled in velocity mode it runs at the commanded speed; status code
  1 when enabled, 0 when disabled, the fault code when faulted;
- get_state_snapshot().feedback_age_s is the time since its last answer.

Every call is appended as one JSON line to the file named by FAKE_MB_LOG.
FAKE_MB (JSON) sets the scenario:
  present          motor IDs that answer (default [1, 2, 3, 4])
  fail_after       raise CallError from the Nth send_vel
  interrupt_after  deliver SIGINT while sending the Nth velocity command
  hang_after       block forever in the Nth send_vel
  fault_after      from the Nth send_vel, every motor reports fault_code
  fault_code       default 0xA (over-current)
  silent_after     from the Nth send_vel, no motor answers (power cut)
"""
import json
import os
import signal
import threading
import time
from dataclasses import dataclass
from enum import IntEnum

__version__ = "0.6.1"
_CFG = json.loads(os.environ.get("FAKE_MB", "{}"))
_LOG = os.environ["FAKE_MB_LOG"]
_lock = threading.Lock()
_sends = 0


def _log(op, **kw):
    with _lock, open(_LOG, "a") as f:
        f.write(json.dumps(dict(t=time.monotonic(), op=op, **kw)) + "\n")


class Mode(IntEnum):
    MIT = 1
    POS_VEL = 2
    VEL = 3
    FORCE_POS = 4


class CallError(RuntimeError):
    pass


@dataclass(frozen=True)
class MotorState:
    can_id: int
    arbitration_id: int
    status_code: int
    pos: float
    vel: float
    torq: float
    t_mos: float
    t_rotor: float
    fault_code: int = 0


@dataclass(frozen=True)
class MotorStateSnapshot:
    state: MotorState
    feedback_age_s: float
    feedback_sequence: int


class Motor:
    def __init__(self, motor_id, feedback_id, model):
        self.id, self.fid, self.model = motor_id, feedback_id, model
        self.present = motor_id in _CFG.get("present", [1, 2, 3, 4])
        self.enabled, self.mode, self.vel = False, None, 0.0
        self.fault = _CFG.get("startup_fault", 0)
        self.timeout_ticks = 0
        self.last_reply, self.seq = None, 0

    def _reply(self):
        silent = _CFG.get("silent_after")
        if self.present and not (silent and _sends >= silent):
            self.last_reply, self.seq = time.monotonic(), self.seq + 1

    def enable(self):
        _log("enable", id=self.id)
        self.enabled = self.id not in _CFG.get("reject_enable", [])
        self._reply()

    def disable(self):
        _log("disable", id=self.id)
        self.enabled = False
        self._reply()

    def clear_error(self):
        _log("clear_error", id=self.id)
        self.fault = 0

    def set_can_timeout_ms(self, ms):
        _log("set_can_timeout_ms", id=self.id, value=ms)
        self.timeout_ticks = ms * 20

    def get_register_u32(self, rid, timeout_ms):
        assert rid == 9
        return _CFG.get("timeout_readback", self.timeout_ticks)

    def ensure_mode(self, mode, timeout_ms=1000):
        _log("ensure_mode", id=self.id, value=int(mode))
        if not self.present:
            raise CallError("ensure_mode timed out")
        self.mode = mode

    def send_vel(self, vel):
        global _sends
        with _lock:
            _sends += 1
            n = _sends
        _log("send_vel", id=self.id, value=vel, n=n)
        if n == _CFG.get("interrupt_after"):
            signal.raise_signal(signal.SIGINT)
        if _CFG.get("hang_after") and n >= _CFG["hang_after"]:
            threading.Event().wait()
        if _CFG.get("fail_after") and n >= _CFG["fail_after"]:
            raise CallError("send_vel failed: serial write error")
        if _CFG.get("fault_after") and n >= _CFG["fault_after"]:
            self.fault = _CFG.get("fault_code", 0xA)
        if n == _CFG.get("disable_after"):
            self.enabled = False
        self.vel = vel
        self._reply()

    def request_feedback(self):
        self._reply()

    def get_state_snapshot(self):
        if self.last_reply is None:
            return None
        status = self.fault or (1 if self.enabled else 0)
        vel = self.vel if self.enabled and self.mode == Mode.VEL and not self.fault else 0.0
        st = MotorState(self.id, self.fid, status, 0.0, vel, 0.0, 30.0, 29.0)
        return MotorStateSnapshot(st, time.monotonic() - self.last_reply, self.seq)

    def close(self):
        pass


class Controller:
    def __init__(self, channel="can0"):
        raise CallError("the fake only supports from_dm_serial")

    @classmethod
    def from_dm_serial(cls, serial_port="/dev/ttyACM0", baud=921600):
        self = cls.__new__(cls)
        self.motors = []
        _log("open", port=serial_port, baud=baud)
        return self

    def add_damiao_motor(self, motor_id, feedback_id, model):
        _log("add", id=motor_id, feedback_id=feedback_id, model=model)
        m = Motor(motor_id, feedback_id, model)
        self.motors.append(m)
        return m

    def poll_feedback_once(self):
        pass

    def enable_all(self):
        for m in self.motors:
            m.enable()

    def disable_all(self):
        _log("disable_all")
        for m in self.motors:
            m.enabled = False

    def shutdown(self):
        _log("shutdown")

    def close_bus(self):
        _log("close_bus")

    def close(self):
        _log("close")
