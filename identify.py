#!/usr/bin/env python3
"""
Check the SnowPi's wiring and find out where each LED is, by lighting them in a known order.

    python3 identify.py --order     nose, left eye, right eye, then the six body LEDs one at a time
    python3 identify.py --body      just the body LEDs, one at a time, in the order the program thinks is top to bottom
    python3 identify.py --eyes      the two eyes alternately
    python3 identify.py --pins      print the position to GPIO pin table
    python3 identify.py --all       light everything

"Left" and "right" are the snowman's own, as in the SnowPi demos. Press Ctrl+C to stop.
"""
import argparse
import sys

from snowpi.control import Control, Shutdown
from snowpi.driver import SnowPi
from snowpi.layout import ALL, BODY, EYES, LEFT_EYE, NOSE, PINS, RIGHT_EYE

NAMES = {NOSE: "nose", LEFT_EYE: "left eye", RIGHT_EYE: "right eye"}


def name(pos):
    return NAMES[pos] if pos in NAMES else "body %d" % (BODY.index(pos) + 1)


def main(argv=None, pin_factory=None):
    parser = argparse.ArgumentParser(description="Identify the SnowPi's LEDs")
    group = parser.add_mutually_exclusive_group(required=True)
    for opt in ("order", "body", "eyes", "pins", "all"):
        group.add_argument("--" + opt, action="store_true")
    parser.add_argument("--delay", type=float, default=1.0, help="seconds per step (default 1.0)")
    args = parser.parse_args(argv)

    if args.pins:
        for pos in ALL:
            print("%-10s GPIO %d" % (name(pos), PINS[pos]))
        return 0

    shutdown = Shutdown()
    shutdown.install_signal_handlers()
    stop = Control(shutdown)
    try:
        snowman = SnowPi(pin_factory)
    except Exception as e:
        print("Could not set up the GPIO pins: %s" % e, file=sys.stderr)
        return 1
    try:
        if args.all:
            snowman.fill(1)
            while stop.sleep(0.5):
                pass
        else:
            groups = ([[NOSE], [LEFT_EYE], [RIGHT_EYE]] + [[p] for p in BODY] if args.order
                      else [[p] for p in BODY] if args.body else [[LEFT_EYE], [RIGHT_EYE]])
            while not stop():
                for g in groups:
                    snowman.off()
                    snowman.set_many(g, 1)
                    print("lit:", ", ".join(name(p) for p in g), flush=True)
                    if not stop.sleep(args.delay):
                        break
                snowman.off()
                stop.sleep(1.0)
    except KeyboardInterrupt:
        pass
    finally:
        snowman.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
