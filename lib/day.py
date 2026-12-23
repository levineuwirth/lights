"""Scenes by time of day, and the welcome that leads into them.

LIGHTS_HOUR=22.5 pretends it is half past ten in the evening.
"""
import importlib
import os
import time

from colour import mix

# From this hour: family, scene, brightness.
SCHEDULE = [
    (6, "forest", "canopy", 1.0),
    (10, "blue", "tide", 1.0),
    (17, "sunset", "afterglow", 1.0),
    (22, "ember", "coals", 0.6),
]
FADE = 10 / 60  # hours to pass from one to the next
WELCOME = 3.6  # seconds for the comet to cross the case
BLACK, ICE = (0, 0, 0), (150, 230, 255)

COUNT = 6  # stops; the player sets the real number
SCENES, _hour = {}, [None, 0.0]


def at(hour):
    """-> (entry, entry before it, how far faded from that one: 0..1)"""
    k = max((k for k, e in enumerate(SCHEDULE) if e[0] <= hour), default=-1)
    since = (hour - SCHEDULE[k][0]) % 24
    return SCHEDULE[k], SCHEDULE[k - 1], min(1, since / FADE)


def hour(t):
    if _hour[0] != int(t):  # look at the clock once a second
        now = time.localtime()
        pretend = os.environ.get("LIGHTS_HOUR")
        _hour[:] = int(t), float(pretend) % 24 if pretend else now.tm_hour + now.tm_min / 60 + now.tm_sec / 3600
    return _hour[1]


def paint(entry, t, led):
    _, family, name, level = entry
    return mix(BLACK, importlib.import_module(f"scenes.{family}").SCENES[name](t, *led), level)


def auto(t, led, spot):
    """the scene for the hour"""
    entry, before, x = at(hour(t))
    c = paint(entry, t, led)
    return c if x >= 1 else mix(paint(before, t, led), c, x)


def hello(t, led, spot):
    """a comet crosses the dark case, and the hour's scene is lit behind it"""
    z, i, n = spot
    age = t - (z + i / n) * WELCOME / COUNT
    if age < 0:
        return BLACK
    return mix(ICE, auto(t, led, spot), age / 1.4) if age < 1.4 else auto(t, led, spot)


def gpu(name, t):
    if name == "hello" and t < WELCOME:
        return BLACK
    entry, before, x = at(hour(t))
    e = entry if x > 0.5 else before
    colour = getattr(importlib.import_module(f"scenes.{e[1]}"), "GPU", (0, 40, 255))
    return mix(BLACK, colour, e[3])


SCENES.update(auto=auto, hello=hello)
