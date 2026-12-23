"""Greens with gold light coming through."""
import math

from colour import drift, family, mix, noise, ramp, wave

NIGHT, PINE, LEAF, MOSS, GOLD, SUN = (
    (0, 10, 2), (0, 60, 12), (0, 190, 20), (70, 170, 0), (255, 130, 0), (255, 190, 40))
GPU = (0, 130, 20)
SCENES, scene = family()


@scene
def canopy(t, z, i, n):
    """leaves shifting, with patches of sun between them"""
    leaf = ramp([PINE, LEAF, MOSS], wave(i / 9 - t / 8 + z * 0.3))
    sun = noise(z * 100 + i // 2, t / 2.5)
    return mix(leaf, GOLD, (sun - 0.6) * 3)


@scene
def fireflies(t, z, i, n):
    """a dark wood, with gold lights coming and going"""
    glow = noise(z * 100 + i, t / 1.6)
    wood = mix(NIGHT, PINE, wave(t / 14 + z * 0.2))
    return mix(wood, SUN, max(0, glow - 0.65) * 3)


@scene(by_fan=True)
def breeze(t, z, i, n):
    """a gust crossing the case fan by fan, turning the leaves gold"""
    gust = math.exp(-(((t / 1.2 - z - i / n) % 6) * 0.8))
    leaf = drift([LEAF, MOSS, PINE], t / 9 + z * 0.4 + i / n)
    return mix(mix(NIGHT, leaf, 0.45), GOLD if gust > 0.8 else MOSS, gust)
