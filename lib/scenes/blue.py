"""Blue scenes, for long sessions.

A scene is a function of time in seconds, zone, LED and zone length that
returns a colour. Mark one with @scene and it appears in `lights blue`; its
docstring is its line in the list.
"""
import math
import random

from colour import drift, mix, ramp, wave

# Blue sits near full in most of these, so what the eye tells apart is the
# green, the red and the dark: keep neighbours in a palette far apart in those.
DARK, VIOLET, BLUE, AZURE, CYAN, TEAL, ICE = (
    (0, 0, 12), (110, 0, 255), (0, 10, 255), (0, 90, 255),
    (0, 200, 255), (0, 210, 150), (150, 230, 255))
SCENES = {}


def scene(f):
    SCENES[f.__name__] = f
    return f


@scene
def tide(t, z, i, n):
    """slow swells crossing each other, their colour turning as they go"""
    a = wave(i / 20 - t / 7 + z * 0.2)
    b = wave(i / 13 + t / 11)
    body = drift([BLUE, VIOLET, AZURE, TEAL], t / 10 + z * 0.4)
    # Two waves averaged hug the middle: stretch them back out.
    return ramp([DARK, body, CYAN, ICE], (0.65 * a + 0.35 * b - 0.12) / 0.76)


@scene
def deep(t, z, i, n):
    """the calmest: long breaths up from the dark, each to a new colour"""
    x = t / 12 + z * 0.08
    peak = [BLUE, CYAN, VIOLET, AZURE, TEAL][math.floor(x) % 5]
    return mix(DARK, peak, wave(x))


@scene
def comet(t, z, i, n):
    """bright heads with fading tails, each comet its own colour"""
    k, behind = divmod(t * 12 - i, 16)
    tail = [AZURE, VIOLET, CYAN, BLUE, TEAL][int(k + z) % 5]
    return mix((0, 0, 8), ICE if behind < 1 else tail, math.exp(-behind / 3.5))


@scene
def aurora(t, z, i, n):
    """curtains of violet, blue, cyan and teal, brightening and dimming"""
    c = ramp([VIOLET, BLUE, CYAN, TEAL], wave(i / 24 - t / 9 + z * 0.3))
    return mix(DARK, c, 0.25 + 0.75 * wave(i / 17 + t / 13))


@scene
def stars(t, z, i, n):
    """a dark sky slowly changing hue, with glints of several colours"""
    r = random.Random(z * 1000 + i)
    period = r.uniform(4, 11)
    k, phase = divmod(t + r.uniform(0, period), period)
    glint = [ICE, CYAN, VIOLET, ICE, TEAL][int(k + i) % 5]
    sky = drift([(0, 4, 60), (30, 0, 60), (0, 25, 50)], t / 12 + z * 0.3)
    return mix(sky, glint, math.exp(-phase * 1.8))
