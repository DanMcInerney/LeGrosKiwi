"""Turn the four wheel motors one at a time, then all together. Stages 3 and 4.

Examples (use your own port: Linux /dev/ttyACM0, Windows COM5 or similar):
    python spin_four.py --port /dev/ttyACM0 --read          # only read all four; nothing moves
    python spin_four.py --port /dev/ttyACM0                 # 1.0 rad/s, 2 s each way, each motor
    python spin_four.py --port COM5 --ids 2,3               # only motors 2 and 3

Settings and safety limits are in kiwi_motors.py. Untested on real motors.
"""
import argparse
import sys

import kiwi_motors as km


def main() -> None:
    p = argparse.ArgumentParser(description="Turn the wheel motors one at a time, then together.")
    p.add_argument("--port", required=True, help="the USB-CAN adapter: /dev/ttyACM0 on Linux, COM5 (or similar) on Windows")
    p.add_argument("--ids", default="1,2,3,4", help="motor CAN IDs, comma-separated, default 1,2,3,4")
    p.add_argument("--speed", type=float, default=1.0, help=f"rad/s, default 1.0 (about 10 rpm); at most {km.MAX_SPIN_RAD_S}")
    p.add_argument("--seconds", type=float, default=2.0, help="how long to turn each way, default 2")
    p.add_argument("--read", action="store_true", help="only read and print the motors' state; nothing moves")
    a = p.parse_args()
    ids = [int(s, 0) for s in a.ids.split(",")]
    if len(set(ids)) != len(ids) or not all(1 <= i <= 4 for i in ids):
        p.error("--ids must be different numbers from 1 to 4")
    if not 0 < a.speed <= km.MAX_SPIN_RAD_S:
        p.error(f"--speed must be more than 0 and at most {km.MAX_SPIN_RAD_S} rad/s")
    if not 0 < a.seconds <= 30:
        p.error("--seconds must be more than 0 and at most 30")

    try:
        if a.read:
            km.read_states(a.port, ids)
            return
        km.ask_to_start([f"Motors {', '.join(map(str, ids))} on {a.port}.",
                         f"Each in turn: +{a.speed} rad/s for {a.seconds} s, then -{a.speed} rad/s.",
                         "Then all together, both ways. Then stop and disable."])
        stopped = {i: 0.0 for i in ids}
        with km.Motors(a.port, ids) as motors:
            for i in ids:
                print(f"\n>>> {km.name(i).upper()} only: +{a.speed} rad/s")
                motors.hold({**stopped, i: a.speed}, a.seconds)
                print(f">>> {km.name(i)}: -{a.speed} rad/s")
                motors.hold({**stopped, i: -a.speed}, a.seconds)
                motors.hold(stopped, 1.0)
            print(f"\n>>> ALL: +{a.speed} rad/s")
            motors.hold({i: a.speed for i in ids}, a.seconds)
            print(f">>> ALL: -{a.speed} rad/s")
            motors.hold({i: -a.speed for i in ids}, a.seconds)
            motors.hold(stopped, 1.0)
        print("Done.")
    except km.MotorProblem as e:
        print(f"\nSTOPPED: {e}", file=sys.stderr)
        sys.exit(2)
    except KeyboardInterrupt:
        print("\nStopped by Ctrl-C.")
        sys.exit(130)


if __name__ == "__main__":
    main()
