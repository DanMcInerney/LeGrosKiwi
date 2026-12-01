"""Turn one motor slowly one way, then the other. Stage 1 and stage 2.

Examples (use your own port: Linux /dev/ttyACM0, Windows COM5 or similar):
    python spin_one.py --port /dev/ttyACM0 --id 1 --read      # only read its state; nothing moves
    python spin_one.py --port /dev/ttyACM0 --id 1             # 1.0 rad/s, 3 s each way
    python spin_one.py --port COM5 --id 1 --speed 2 --seconds 5

Settings and safety limits are in kiwi_motors.py. Untested on real motors.
"""
import argparse
import sys

import kiwi_motors as km


def main() -> None:
    p = argparse.ArgumentParser(description="Turn one wheel motor slowly both ways.")
    p.add_argument("--port", required=True, help="the USB-CAN adapter: /dev/ttyACM0 on Linux, COM5 (or similar) on Windows")
    p.add_argument("--id", type=lambda s: int(s, 0), required=True, help="the motor's CAN ID, 1 to 4")
    p.add_argument("--speed", type=float, default=1.0, help=f"rad/s, default 1.0 (about 10 rpm); at most {km.MAX_SPIN_RAD_S}")
    p.add_argument("--seconds", type=float, default=3.0, help="how long to turn each way, default 3")
    p.add_argument("--read", action="store_true", help="only read and print the motor's state; nothing moves")
    a = p.parse_args()
    if not 0 < a.speed <= km.MAX_SPIN_RAD_S:
        p.error(f"--speed must be more than 0 and at most {km.MAX_SPIN_RAD_S} rad/s")
    if not 0 < a.seconds <= 30:
        p.error("--seconds must be more than 0 and at most 30")

    try:
        if a.read:
            km.read_states(a.port, [a.id])
            return
        km.ask_to_start([f"Motor {a.id} on {a.port}",
                         f"turns at +{a.speed} rad/s for {a.seconds} s, stops for 1 s,",
                         f"turns at -{a.speed} rad/s for {a.seconds} s, then stops and is disabled."])
        with km.Motors(a.port, [a.id]) as motors:
            print(f"\n>>> POSITIVE: +{a.speed} rad/s. Watch which way the tape flag turns.")
            motors.hold({a.id: a.speed}, a.seconds)
            print("\n>>> stop")
            motors.hold({a.id: 0.0}, 1.0)
            print(f"\n>>> NEGATIVE: -{a.speed} rad/s")
            motors.hold({a.id: -a.speed}, a.seconds)
            print("\n>>> stop")
            motors.hold({a.id: 0.0}, 1.0)
        print("Done.")
    except km.MotorProblem as e:
        print(f"\nSTOPPED: {e}", file=sys.stderr)
        sys.exit(2)
    except KeyboardInterrupt:
        print("\nStopped by Ctrl-C.")
        sys.exit(130)


if __name__ == "__main__":
    main()
