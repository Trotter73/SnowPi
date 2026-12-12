"""
Where everything is on the Ryanteck SnowPi.

LEDs are numbered by *position* in the lists below, not by GPIO pin. The pins come from the SnowPi demo pages
(thepihut.com, "Ryanteck SnowPi - Demo 2"): the nose is GPIO 25, the eyes are 23 (his left) and 24 (his right), and
the six body ("tummy") LEDs are 7, 8, 9, 17, 18 and 22.
"""

# GPIO (BCM) pin for each position.
NOSE = 0
LEFT_EYE = 1
RIGHT_EYE = 2
PINS = [25, 23, 24, 7, 8, 9, 17, 18, 22]

EYES = [LEFT_EYE, RIGHT_EYE]

# The six body LEDs. Effects that move "down" the snowman use this order from the top (nearest the head) to the
# bottom. The SnowPi documentation doesn't say where each body LED sits, so this is the pin order from the demo
# and may be wrong: run `python3 identify.py --body` to see the order they really light in, and if it isn't top to
# bottom, put the positions 3 to 8 below in the right order (for example BODY = [3, 5, 4, 6, 8, 7]).
BODY = [3, 4, 5, 6, 7, 8]

ALL = [NOSE] + EYES + BODY
