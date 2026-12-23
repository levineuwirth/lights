"""Colour helpers for the scenes. A colour is an (r, g, b) of 0..255."""
import math

TAU = 2 * math.pi


def mix(a, b, x):
    x = min(1.0, max(0.0, x))
    return tuple(round(p + (q - p) * x) for p, q in zip(a, b))


def wave(x):
    """0..1..0 over each whole x."""
    return (1 - math.cos(TAU * x)) / 2


def ramp(colours, x):
    """the colour x (0..1) of the way along a list of them"""
    x = min(1.0, max(0.0, x)) * (len(colours) - 1)
    k = min(int(x), len(colours) - 2)
    return mix(colours[k], colours[k + 1], x - k)


def drift(colours, x):
    """round and round a list of colours, one per whole x"""
    k = math.floor(x)
    return mix(colours[k % len(colours)], colours[(k + 1) % len(colours)], x - k)
