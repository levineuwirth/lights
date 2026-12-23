"""Scenes that know where each fan is. They need `lights map` first.

Here a zone is one stop: a fan, a RAM stick or the board's own strip, and
i / n is how far round it an LED sits.
"""
import math

from colour import drift, family, mix, ramp, wave
from scenes.blue import AZURE, BLUE, CYAN, DARK, ICE, TEAL, VIOLET

COUNT = 6  # stops; the player sets the real number
SCENES, scene = family()


@scene(by_fan=True)
def relay(t, z, i, n):
    """one comet laps a fan, then hops to the next, all round the case"""
    lap = 1.1
    age = (t / lap - z - i / n) % COUNT * lap
    colour = drift([AZURE, CYAN, VIOLET, BLUE], (t - age) / 9)
    return mix(mix((0, 0, 14), colour, math.exp(-age * 1.3)), ICE, math.exp(-age * 9))


@scene(by_fan=True)
def orbit(t, z, i, n):
    """a comet circling every fan, neighbours half a turn apart"""
    behind = (t / 2.6 + z / 2 - i / n) % 1
    colour = drift([BLUE, CYAN, VIOLET, TEAL], t / 8 + z * 0.5)
    return mix(mix(DARK, colour, math.exp(-behind * 3.5)), ICE, math.exp(-behind * 25))


@scene(by_fan=True)
def twirl(t, z, i, n):
    """each fan half violet, half cyan, slowly turning"""
    return ramp([VIOLET, BLUE, CYAN], wave(i / n - t / 5 + z / 3))


@scene(by_fan=True)
def pulse(t, z, i, n):
    """whole fans swell one after another"""
    x = t / 5 - z / COUNT
    return ramp([DARK, drift([BLUE, VIOLET, AZURE, TEAL], math.floor(x)), ICE],
                wave(x) ** 2 * 0.8)
