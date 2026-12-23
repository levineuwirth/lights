"""The blue scenes with red and green exchanged: violet, magenta and pink."""
from scenes import blue


def exchanged(f):
    def draw(*led):
        r, g, b = f(*led)
        return g, r, b
    draw.__name__ = f.__name__
    draw.__doc__ = "in violet, magenta and pink"
    return draw


SCENES = {name: exchanged(f) for name, f in blue.SCENES.items()}
