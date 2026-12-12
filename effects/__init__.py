"""
Every effect is a function `effect(snowman, stop)`. It should run until `stop()` is true (or `stop.sleep()`
returns False) and then return. Add new ones to EFFECTS below: the name is what shows on the web page
and in schedule.json, and the first line of the docstring is shown by `python3 main.py --list`.
"""
from effects.faces import blink_eyes, look_around, morse_merry, rudolph
from effects.lights import (alternate, body_chase, breathe, build_a_snowman, candle, heartbeat, ripple, snowfall,
                            sparkle, steady, twinkle, walk_through)

EFFECTS = {f.__name__: f for f in [
    steady, walk_through, blink_eyes, look_around, rudolph, snowfall, body_chase, twinkle, heartbeat, candle,
    breathe, alternate, ripple, build_a_snowman, sparkle, morse_merry,
]}
