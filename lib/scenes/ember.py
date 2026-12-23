"""Deep reds that glow and flicker."""
from colour import family, mix, noise, ramp, wave

ASH, COAL, RED, ORANGE, FLAME = (
    (8, 1, 0), (80, 8, 0), (255, 28, 0), (255, 75, 0), (255, 140, 10))
GPU = (220, 35, 0)
SCENES, scene = family()


@scene
def coals(t, z, i, n):
    """a banked fire: each coal brightening and dimming in its own time"""
    heat = 0.7 * noise(z * 100 + i, t / 2.5) + 0.3 * wave(t / 11 + z * 0.2)
    return ramp([ASH, COAL, RED, ORANGE, FLAME], heat * 1.3 - 0.15)


@scene
def flicker(t, z, i, n):
    """open flame"""
    heat = 0.6 * noise(z * 100 + i, t * 3.5) + 0.4 * noise(z, t * 1.8)
    return ramp([COAL, RED, ORANGE, FLAME], heat * 1.4 - 0.2)


@scene(by_fan=True)
def bellows(t, z, i, n):
    """air blown through the case, each fan flaring in turn"""
    blown = wave(t / 4.5 - z / 5) ** 2
    heat = blown * 0.75 + 0.25 * noise(z * 100 + i, t * 2.5)
    return ramp([ASH, COAL, RED, ORANGE, FLAME], heat * 1.05)
