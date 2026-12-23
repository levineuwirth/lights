"""Two pulses over whatever is playing: green for success, red for failure."""
import math

from colour import mix

COLOURS = {"ok": (0, 255, 50), "fail": (255, 0, 0)}
PULSE = 0.8  # seconds
LENGTH = 2 * PULSE


def over(base, kind, dt):
    """the colour over base, dt seconds in: the same beat for the whole case"""
    if not 0 <= dt < LENGTH:
        return base
    dimmed = mix(base, (0, 0, 0), min(1, dt / 0.15, (LENGTH - dt) / 0.15))
    return mix(dimmed, COLOURS[kind], math.sin(math.pi * dt / PULSE) ** 2)


def stepped(base, kind, dt):
    """the same in a few steps, for a part that should not be written every frame"""
    if not 0 <= dt < LENGTH:
        return base
    return mix((0, 0, 0), COLOURS[kind], round(4 * math.sin(math.pi * dt / PULSE) ** 2) / 4)
