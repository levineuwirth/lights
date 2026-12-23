"""Orange, rose and purple, going down into night."""
from colour import drift, family, mix, ramp, wave

NIGHT, PURPLE, MAGENTA, ROSE, ORANGE, GOLD = (
    (10, 0, 25), (90, 0, 200), (200, 0, 130), (255, 0, 45), (255, 50, 0), (255, 130, 0))
GPU = (255, 25, 10)
SCENES, scene = family()


@scene(by_fan=True)
def horizon(t, z, i, n):
    """every fan a sky, gold at one side and purple at the other, turning"""
    return ramp([GOLD, ORANGE, ROSE, MAGENTA, PURPLE], wave(i / n - t / 14 + z * 0.12))


@scene
def afterglow(t, z, i, n):
    """long breaths, each to a new colour of the evening"""
    x = t / 10 + z * 0.08
    peak = [ORANGE, ROSE, PURPLE, GOLD, MAGENTA][int(x) % 5]
    return mix(NIGHT, peak, wave(x))


@scene
def clouds(t, z, i, n):
    """bands of cloud lit from below, drifting past each other"""
    sky = drift([ORANGE, ROSE, MAGENTA, PURPLE, ROSE], t / 8 + z * 0.3 + i / 16)
    return mix(sky, NIGHT, wave(i / 10 + t / 6 + z * 0.4) * wave(i / 7 - t / 9) * 1.3)
