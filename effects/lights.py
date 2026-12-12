"""Effects that play with all the LEDs."""
import math
import random

from snowpi.layout import ALL, BODY, EYES, LEFT_EYE, NOSE, RIGHT_EYE


def steady(snowman, stop):
    """Everything on, glowing very gently."""
    for t in stop.frames(20):
        snowman.fill(0.85 + 0.15 * math.sin(2 * math.pi * t / 6))


def walk_through(snowman, stop):
    """Each LED lights in turn: the nose, the eyes, then down the body. A handy check that all nine work."""
    order = [NOSE, LEFT_EYE, RIGHT_EYE] + BODY
    while True:
        for pos in order:
            snowman.off()
            snowman.set(pos, 1)
            if not stop.sleep(0.35):
                return
        snowman.off()
        if not stop.sleep(0.6):
            return


def snowfall(snowman, stop):
    """Snowflakes drift down his body from the top, while his eyes shine."""
    flakes = []          # [position along the body (0 = top), speed in LEDs per second]
    next_flake = 0.0
    last = 0.0
    n = len(BODY)
    for t in stop.frames(40):
        if t >= next_flake:
            flakes.append([-0.5, random.uniform(1.2, 2.6)])
            next_flake = t + random.uniform(0.5, 1.6)
        for flake in flakes:
            flake[0] += (t - last) * flake[1]
        flakes = [f for f in flakes if f[0] < n + 0.5]
        last = t
        for i, pos in enumerate(BODY):
            snowman.set(pos, max([0.08] + [max(0.0, 1 - abs(f[0] - i) / 1.2) for f in flakes]))
        snowman.set_many(EYES, 0.7)
        snowman.set(NOSE, 0.35)


def body_chase(snowman, stop):
    """A bright spot with a fading tail runs up and down his body, and his eyes flash at each end."""
    n = len(BODY)
    for t in stop.frames(40):
        x = (t * 4.0) % (2 * (n - 1))
        pos = x if x <= n - 1 else 2 * (n - 1) - x          # bounce between 0 and n - 1
        for i, led in enumerate(BODY):
            snowman.set(led, max(0.0, 1 - abs(pos - i) / 1.6) ** 1.5)
        at_end = min(pos, n - 1 - pos) < 0.5
        snowman.set_many(EYES, 1.0 if at_end else 0.2)
        snowman.set(NOSE, 0.3)


def twinkle(snowman, stop):
    """Every LED softly fades up and down on its own, at random."""
    start = {p: random.uniform(0, 3) for p in ALL}
    length = {p: random.uniform(1.2, 2.5) for p in ALL}
    for t in stop.frames(30):
        for p in ALL:
            x = (t - start[p]) / length[p]
            if x < 0:
                snowman.set(p, 0)
            elif x < 1:
                snowman.set(p, math.sin(math.pi * x))
            else:
                snowman.set(p, 0)
                start[p] = t + random.uniform(0.2, 2.5)
                length[p] = random.uniform(1.2, 2.5)


def heartbeat(snowman, stop):
    """The whole snowman beats like a heart: lub-dub, then a rest. His nose beats hardest."""
    def pulse(x, width):
        return math.exp(-((x / width) ** 2))

    for t in stop.frames(40):
        x = t % 1.6
        level = max(pulse(x - 0.15, 0.07), 0.7 * pulse(x - 0.45, 0.08))
        snowman.set_many(BODY, 0.06 + 0.7 * level)
        snowman.set_many(EYES, 0.1 + 0.8 * level)
        snowman.set(NOSE, 0.15 + 0.85 * level)


def candle(snowman, stop):
    """Every LED flickers like a candle flame."""
    level = {p: 0.7 for p in ALL}
    target = dict(level)
    for _ in stop.frames(30):
        for p in ALL:
            if random.random() < 0.25:
                target[p] = random.uniform(0.3, 1.0)
            level[p] += (target[p] - level[p]) * 0.3
            snowman.set(p, level[p])


def breathe(snowman, stop):
    """The whole snowman slowly breathes in and out."""
    for t in stop.frames(30):
        snowman.fill(0.5 - 0.5 * math.cos(2 * math.pi * t / 4.5))


def alternate(snowman, stop):
    """His eyes and nose swap with his body, fading in and out in turn."""
    for t in stop.frames(30):
        x = 0.5 + 0.5 * math.sin(2 * math.pi * t / 3.5)
        snowman.set_many(EYES, x)
        snowman.set(NOSE, x)
        snowman.set_many(BODY, 1 - x)


def ripple(snowman, stop):
    """A pulse of light starts at his nose, passes his eyes and runs down his body, again and again."""
    stages = [[NOSE], EYES] + [[led] for led in BODY]
    for t in stop.frames(40):
        phase = (t * 2.2) % (len(stages) + 2)
        for i, group in enumerate(stages):
            snowman.set_many(group, max(0.0, 1 - abs(phase - i) / 1.4) ** 1.5)


def build_a_snowman(snowman, stop):
    """The snowman builds himself: body from the bottom up, then his eyes and finally his nose, then he melts away."""
    steps = [[led] for led in reversed(BODY)] + [EYES, [NOSE]]
    for group in steps:
        snowman.set_many(group, 1)
        if not stop.sleep(0.5):
            return
    if not stop.sleep(2.0):
        return
    for group in reversed(steps):
        snowman.set_many(group, 0)
        if not stop.sleep(0.35):
            return
    stop.sleep(0.8)


def sparkle(snowman, stop):
    """Random LEDs flash brightly and fade away over a dim glow."""
    level = {p: 0.0 for p in ALL}
    for _ in stop.frames(40):
        if random.random() < 0.18:
            level[random.choice(ALL)] = 1.0
        for p in ALL:
            level[p] *= 0.9
            snowman.set(p, max(0.06, level[p]))
