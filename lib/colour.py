"""Colour helpers for the scenes. A colour is an (r, g, b) of 0..255."""
import math

TAU = 2 * math.pi


def family():
    """-> (scenes by name, the @scene that adds one)

    @scene(by_fan=True) is for a scene that needs `lights map`: its zones are
    then fans, RAM sticks and the board's strip, and i / n is how far round.
    """
    scenes = {}

    def scene(f=None, *, by_fan=False):
        def add(f):
            f.by_fan = by_fan
            scenes[f.__name__] = f
            return f
        return add(f) if f else add
    return scenes, scene


def noise(seed, t):
    """0..1, wandering smoothly, a new value each whole t"""
    def at(k):
        return math.sin(k * 12.9898 + seed * 78.233) * 43758.5453 % 1
    k = math.floor(t)
    x = t - k
    x = x * x * (3 - 2 * x)
    return at(k) * (1 - x) + at(k + 1) * x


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
