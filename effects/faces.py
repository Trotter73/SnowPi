"""Effects that give the snowman some character: eyes, nose and a message."""
import math
import random

from snowpi.layout import BODY, EYES, LEFT_EYE, NOSE, RIGHT_EYE

MORSE = {
    "A": ".-", "B": "-...", "C": "-.-.", "D": "-..", "E": ".", "F": "..-.", "G": "--.", "H": "....", "I": "..",
    "J": ".---", "K": "-.-", "L": ".-..", "M": "--", "N": "-.", "O": "---", "P": ".--.", "Q": "--.-", "R": ".-.",
    "S": "...", "T": "-", "U": "..-", "V": "...-", "W": ".--", "X": "-..-", "Y": "-.--", "Z": "--..",
}


def blink_eyes(snowman, stop):
    """The snowman blinks and winks now and then, with a softly glowing nose and a gentle glow in his body."""
    next_event, event, event_end = 2.0, None, 0.0
    for t in stop.frames(40):
        if event is None and t >= next_event:
            event = random.choice(("blink", "blink", "blink", "wink_left", "wink_right", "double"))
            event_end = t + (0.7 if event == "double" else 0.18)
        left = right = 1.0
        if event:
            if t >= event_end:
                event, next_event = None, t + random.uniform(1.5, 4.5)
            elif event == "double":
                closed = int((event_end - t) / 0.12) % 2 == 1
                left = right = 0.0 if closed else 1.0
            else:
                left = 0.0 if event in ("blink", "wink_left") else 1.0
                right = 0.0 if event in ("blink", "wink_right") else 1.0
        snowman.set(LEFT_EYE, left)
        snowman.set(RIGHT_EYE, right)
        snowman.set(NOSE, 0.55 + 0.15 * math.sin(t * 1.5))
        snowman.set_many(BODY, 0.2 + 0.1 * math.sin(t * 0.8))


def look_around(snowman, stop):
    """His eyes glance from side to side, as if watching the snow fall, while his body twinkles."""
    side, switch = 0, 0.0
    level = {LEFT_EYE: 1.0, RIGHT_EYE: 0.2}
    phase = [random.uniform(0, 6) for _ in BODY]
    for t in stop.frames(40):
        if t >= switch:
            side = random.choice((-1, 0, 1))
            switch = t + random.uniform(0.8, 2.5)
        target = {LEFT_EYE: 1.0 if side <= 0 else 0.15, RIGHT_EYE: 1.0 if side >= 0 else 0.15}
        for eye in EYES:
            level[eye] += (target[eye] - level[eye]) * 0.25
            snowman.set(eye, level[eye])
        for i, pos in enumerate(BODY):
            snowman.set(pos, 0.15 + 0.35 * (0.5 + 0.5 * math.sin(t * 1.3 + phase[i])))
        snowman.set(NOSE, 0.4)


def rudolph(snowman, stop):
    """His nose glows bright and pulses like Rudolph's, while the rest of him keeps a quiet glow."""
    for t in stop.frames(40):
        beat = 0.5 + 0.5 * math.sin(2 * math.pi * t / 2.5)
        snowman.set(NOSE, 0.25 + 0.75 * beat ** 1.5)
        snowman.set_many(EYES, 0.5 + 0.2 * beat)
        snowman.set_many(BODY, 0.08 + 0.1 * beat)


def morse_merry(snowman, stop):
    """His nose flashes "MERRY CHRISTMAS" in Morse code, with his eyes dimly lit."""
    unit = 0.22
    signal = []
    for word in ("MERRY", "CHRISTMAS"):
        for letter in word:
            for symbol in MORSE[letter]:
                signal.append((1, unit if symbol == "." else 3 * unit))
                signal.append((0, unit))
            signal.append((0, 2 * unit))     # gap between letters (one unit already added)
        signal.append((0, 4 * unit))         # gap between words (3 units already added)
    snowman.set_many(EYES, 0.25)
    snowman.set_many(BODY, 0.05)
    while True:
        for on, length in signal:
            snowman.set(NOSE, on)
            if not stop.sleep(length):
                return
        if not stop.sleep(2.5):
            return
