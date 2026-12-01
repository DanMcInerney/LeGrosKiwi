"""Tests for the stage test programs, run against a fake motorbridge.

    python -m unittest discover -s instructions/scripts/tests -v

The programs are run as the builder runs them (command line, keyboard on
stdin); tests/fake/motorbridge stands in for the motors and logs every call.
Nothing here proves the programs work on real motors.
"""
import json
import math
import os
import py_compile
import random
import subprocess
import sys
import tempfile
import threading
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(SCRIPTS))
sys.path.insert(0, SCRIPTS)
import kinematics as kin  # noqa: E402

PROGRAMS = ["kiwi_motors.py", "kinematics.py", "spin_one.py", "spin_four.py", "drive_base.py"]


class Run:
    """One program run against the fake, with its output collected as it comes."""

    def __init__(self, program, args, scenario=None):
        self.log = tempfile.NamedTemporaryFile(suffix=".jsonl", delete=False).name
        env = dict(os.environ, PYTHONPATH=os.path.join(HERE, "fake"), FAKE_MB_LOG=self.log,
                   FAKE_MB=json.dumps(scenario or {}), PYTHONUNBUFFERED="1")
        self.p = subprocess.Popen([sys.executable, os.path.join(SCRIPTS, program), *args], cwd=SCRIPTS, env=env,
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        self.out = ""
        self._t = threading.Thread(target=self._read, daemon=True)
        self._t.start()

    def _read(self):
        for line in self.p.stdout:
            self.out += line

    def send(self, text):
        self.p.stdin.write(text)
        self.p.stdin.flush()

    def wait_for(self, what, timeout=10.0):
        """Wait until `what` (text in the output, or a predicate on the call log) is true."""
        end = time.monotonic() + timeout
        while time.monotonic() < end:
            if (what in self.out) if isinstance(what, str) else what(self.calls()):
                return
            if self.p.poll() is not None:
                self._t.join(1)
                if (what in self.out) if isinstance(what, str) else what(self.calls()):
                    return
                raise AssertionError(f"program ended before {what!r}:\n{self.out}")
            time.sleep(0.02)
        raise AssertionError(f"timed out waiting for {what!r}:\n{self.out}")

    def finish(self, timeout=15.0):
        code = self.p.wait(timeout)
        self._t.join(2)
        if not self.p.stdin.closed:
            self.p.stdin.close()
        self.p.stdout.close()
        return code

    def calls(self):
        if not os.path.exists(self.log):
            return []
        with open(self.log) as f:
            return [json.loads(line) for line in f if line.strip()]


def run_to_end(program, args, scenario=None, stdin="\n"):
    r = Run(program, args, scenario)
    r.send(stdin)
    r.p.stdin.close()
    return r, r.finish()


def ops(calls):
    return [c["op"] for c in calls]


class Compile(unittest.TestCase):
    def test_programs_compile(self):
        for name in PROGRAMS:
            py_compile.compile(os.path.join(SCRIPTS, name), doraise=True)


class Geometry(unittest.TestCase):
    def test_matches_the_cad(self):
        sys.path.insert(0, os.path.join(ROOT, "cad"))
        import params as P
        with open(os.path.join(ROOT, "docs", "footprint", "fit.json"), encoding="utf-8") as f:
            selected = next(r for r in json.load(f)["candidates"] if r["id"] == "24x22")
        wheel = selected["transforms_by_label"]["wheel_0"]
        # Nexus 14085: centre plane is 14 mm outboard of the mounting face.
        # Derive its coordinates from the fixed pod, independently of the drive constants.
        along_axle = P.HUB_FLANGE_X + 28.0 / 2
        projection = along_axle / math.sqrt(2)
        self.assertAlmostEqual(kin.HALF_LENGTH_M * 1000, P.POD_FACE_X + wheel["dx"] + projection, places=3)
        self.assertAlmostEqual(kin.HALF_WIDTH_M * 1000, P.POD_FACE_Y + wheel["dy"] + projection, places=3)
        self.assertAlmostEqual(kin.WHEEL_RADIUS_M * 1000, P.WHEEL_D / 2)

    def test_each_wheel_rolls_without_slipping(self):
        # Law: the hub's velocity along the wheel's rolling direction equals
        # minus spin x radius (positive spin = counter-clockwise seen from outside).
        rnd = random.Random(1)
        for _ in range(200):
            vx, vy, wz = rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-2, 2)
            for th, spin in zip(kin.THETA_DEG, kin.wheel_spins(vx, vy, wz)):
                t = math.radians(th)
                px = math.copysign(kin.HALF_LENGTH_M, math.cos(t))
                py = math.copysign(kin.HALF_WIDTH_M, math.sin(t))
                hub = (vx - wz * py, vy + wz * px)                       # rigid body: v + w x p
                along = hub[0] * -math.sin(t) + hub[1] * math.cos(t)    # rolling direction: axle turned +90 deg
                self.assertAlmostEqual(spin * kin.WHEEL_RADIUS_M, -along, places=9)

    def test_direction_table_from_the_manual(self):
        # Requirement, worked out like a car: driving forward, the left wheels turn
        # counter-clockwise seen from the left, the right wheels clockwise seen from the right.
        # Order: front-left, rear-left, rear-right, front-right.
        expect = {(1, 0, 0): "++--", (0, 1, 0): "-++-", (0, 0, 1): "----"}
        for cmd, signs in expect.items():
            got = "".join("+" if s > 0 else "-" for s in kin.wheel_spins(*cmd))
            self.assertEqual(got, signs, cmd)

    def test_cap_keeps_direction(self):
        spins = kin.wheel_spins(0.3, 0.3, 0.8)
        capped = kin.scale_to_cap(spins, 4.0)
        self.assertLessEqual(max(abs(s) for s in capped), 4.0 + 1e-12)
        ratios = {round(c / s, 9) for c, s in zip(capped, spins)}
        self.assertEqual(len(ratios), 1)

    def test_cw_motors_get_the_opposite_command(self):
        spins = kin.wheel_spins(0.1, 0, 0)
        self.assertEqual(kin.motor_commands(spins, "cw"), [-s for s in spins])
        self.assertEqual(kin.motor_commands(spins, "ccw"), spins)


class SpinOne(unittest.TestCase):
    def test_startup_fault_and_failed_timeout_readback_block_enable(self):
        for cfg in ({"startup_fault": 4}, {"timeout_readback": 0}):
            with self.subTest(cfg=cfg):
                r, code = run_to_end("spin_one.py", ["--port", "COM5", "--id", "1"], cfg)
                self.assertNotEqual(code, 0, r.out)
                self.assertNotIn("enable", ops(r.calls()))
                self.assertNotIn("clear_error", ops(r.calls()))

    def test_required_enabled_feedback_and_unexpected_disable(self):
        for cfg, error in (({"reject_enable": [1]}, "No enabled-state acknowledgement"),
                           ({"disable_after": 4}, "unexpectedly disabled")):
            with self.subTest(cfg=cfg):
                r, code = run_to_end("spin_one.py", ["--port", "COM5", "--id", "1"], cfg)
                self.assertNotEqual(code, 0, r.out)
                self.assertIn(error, r.out)
                self.assertIn("disable_all", ops(r.calls()))
                if "reject_enable" in cfg:
                    self.assertFalse(any(c["op"] == "send_vel" and c["value"] for c in r.calls()))

    def test_normal_run(self):
        r, code = run_to_end("spin_one.py", ["--port", "/dev/ttyACM0", "--id", "1", "--seconds", "0.3"])
        self.assertEqual(code, 0, r.out)
        c = r.calls()
        o = ops(c)
        self.assertEqual(c[0], {**c[0], "op": "open", "port": "/dev/ttyACM0", "baud": 921600})
        self.assertIn({"op": "add", "id": 1, "feedback_id": 0x11, "model": "4310"},
                      [{k: v for k, v in x.items() if k != "t"} for x in c])
        self.assertLess(o.index("set_can_timeout_ms"), o.index("enable"))
        self.assertLess(o.index("ensure_mode"), o.index("enable"))
        self.assertEqual([x["value"] for x in c if x["op"] == "set_can_timeout_ms"], [200])
        self.assertEqual([x["value"] for x in c if x["op"] == "ensure_mode"], [3])        # velocity mode
        speeds = [x["value"] for x in c if x["op"] == "send_vel"]
        self.assertEqual(max(speeds), 1.0)
        self.assertEqual(min(speeds), -1.0)
        self.assertEqual(speeds[-1], 0.0)
        self.assertEqual(o[-3:], ["disable_all", "shutdown", "close"])

    def test_read_only_never_enables(self):
        r, code = run_to_end("spin_one.py", ["--port", "COM5", "--id", "2", "--read"], {"present": [2]}, stdin="")
        self.assertEqual(code, 0, r.out)
        self.assertNotIn("enable", ops(r.calls()))
        self.assertNotIn("send_vel", ops(r.calls()))
        self.assertIn("motor 2", r.out)

    def test_speed_over_the_cap_is_refused_before_connecting(self):
        r, code = run_to_end("spin_one.py", ["--port", "COM5", "--id", "1", "--speed", "4.5"])
        self.assertEqual(code, 2)
        self.assertEqual(r.calls(), [])

    def test_ctrl_c_disables(self):
        r, code = run_to_end("spin_one.py", ["--port", "/dev/ttyACM0", "--id", "1", "--seconds", "20"],
                             {"interrupt_after": 6})
        self.assertEqual(code, 130, r.out)
        o = ops(r.calls())
        self.assertEqual(o[-3:], ["disable_all", "shutdown", "close"])

    def test_error_from_the_adapter_disables(self):
        r, code = run_to_end("spin_one.py", ["--port", "/dev/ttyACM0", "--id", "1"], {"fail_after": 20})
        self.assertNotEqual(code, 0)
        self.assertIn("serial write error", r.out)
        self.assertIn("disable_all", ops(r.calls()))

    def test_hung_program_is_stopped_by_the_watchdog(self):
        r, code = run_to_end("spin_one.py", ["--port", "/dev/ttyACM0", "--id", "1", "--seconds", "20"],
                             {"hang_after": 30})
        self.assertEqual(code, 3, r.out)
        self.assertIn("WATCHDOG", r.out)
        c = r.calls()
        hang_t = [x["t"] for x in c if x["op"] == "send_vel"][-1]
        stop_t = [x["t"] for x in c if x["op"] == "disable_all"][0]
        self.assertLess(stop_t - hang_t, 1.0)

    def test_fault_stops_with_its_name(self):
        r, code = run_to_end("spin_one.py", ["--port", "/dev/ttyACM0", "--id", "1"], {"fault_after": 10})
        self.assertEqual(code, 2)
        self.assertIn("over-current", r.out)
        self.assertIn("disable_all", ops(r.calls()))

    def test_stop_button_cutting_power_is_noticed(self):
        r, code = run_to_end("spin_one.py", ["--port", "/dev/ttyACM0", "--id", "1", "--seconds", "20"],
                             {"silent_after": 25})
        self.assertEqual(code, 2)
        self.assertIn("stopped answering", r.out)
        self.assertIn("disable_all", ops(r.calls()))


class SpinFour(unittest.TestCase):
    def test_missing_motor_stops_before_enabling(self):
        r, code = run_to_end("spin_four.py", ["--port", "/dev/ttyACM0"], {"present": [1, 2, 4]})
        self.assertEqual(code, 2)
        self.assertIn("No answer from motor 3 (rear-right)", r.out)
        self.assertNotIn("enable", ops(r.calls()))

    def test_one_at_a_time_then_all(self):
        r, code = run_to_end("spin_four.py", ["--port", "/dev/ttyACM0", "--seconds", "0.2"])
        self.assertEqual(code, 0, r.out)
        sends = [x for x in r.calls() if x["op"] == "send_vel"]
        moving = []                                     # which motors turn, in order of first movement
        for x in sends:
            if x["value"] != 0 and x["id"] not in moving:
                moving.append(x["id"])
        self.assertEqual(moving, [1, 2, 3, 4])
        together = [k for k in range(0, len(sends) - 3, 4) if all(s["value"] == 1.0 for s in sends[k:k + 4])]
        self.assertTrue(together, "the four never turned together")
        self.assertTrue(all(s["value"] == 0 for s in sends[:together[0]] if s["id"] == 4 and s["n"] <= sends[0]["n"] + 40))
        self.assertEqual(ops(r.calls())[-3:], ["disable_all", "shutdown", "close"])


class DriveBase(unittest.TestCase):
    def drive(self, positive_turns):
        r = Run("drive_base.py", ["--port", "/dev/ttyACM0", "--positive-turns", positive_turns])
        r.send("\n")
        r.wait_for("Motors enabled")
        t_key = time.monotonic()
        r.send("w")
        # forward at 0.1 m/s: each wheel at 0.1 x 0.7071 / 0.076 = 0.930 rad/s
        target = 0.1 * math.sqrt(0.5) / kin.WHEEL_RADIUS_M

        def last_cmds(c):
            last = {}
            for x in c:
                if x["op"] == "send_vel":
                    last[x["id"]] = x["value"]
            return last

        r.wait_for(lambda c: all(abs(abs(v) - target) < 1e-6 for v in last_cmds(c).values()) and len(last_cmds(c)) == 4)
        forward = last_cmds(r.calls())
        r.wait_for(lambda c: any(x["op"] == "send_vel" and x["t"] > t_key + 0.7 for x in c)
                   and all(v == 0 for v in last_cmds(c).values()))
        r.send("x")
        code = r.finish()
        return r, code, forward

    def test_forward_ccw(self):
        r, code, fwd = self.drive("ccw")
        self.assertEqual(code, 0, r.out)
        self.assertEqual([fwd[i] > 0 for i in (1, 2, 3, 4)], [True, True, False, False])
        self.assertEqual(ops(r.calls())[-3:], ["disable_all", "shutdown", "close"])
        self.assertLessEqual(max(abs(x["value"]) for x in r.calls() if x["op"] == "send_vel"), 4.0)

    def test_forward_cw_flips_every_motor(self):
        r, code, fwd = self.drive("cw")
        self.assertEqual(code, 0, r.out)
        self.assertEqual([fwd[i] > 0 for i in (1, 2, 3, 4)], [False, False, True, True])

    def test_piped_keys_after_enter_and_eof(self):
        r, code = run_to_end("drive_base.py", ["--port", "COM5", "--positive-turns", "ccw"], stdin="\n+")
        self.assertEqual(code, 0, r.out)
        self.assertIn("speed 0.15 m/s", r.out)
        self.assertEqual(ops(r.calls())[-3:], ["disable_all", "shutdown", "close"])

    def test_positive_turns_is_required(self):
        r, code = run_to_end("drive_base.py", ["--port", "/dev/ttyACM0"])
        self.assertEqual(code, 2)
        self.assertEqual(r.calls(), [])


if __name__ == "__main__":
    unittest.main()
