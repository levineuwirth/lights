"""Which LEDs on the addressable headers belong to which fan.

Written by `lights map`: {"Addressable Header 1": [12, 12], ...}, the number of
LEDs on each fan in the order they are chained. Reorder the headers in the file
to change the order the scenes visit them in.
"""
import json
import os
from pathlib import Path

PATH = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / "lights/layout.json"


def load():
    try:
        return json.loads(PATH.read_text())
    except FileNotFoundError:
        return None


def save(layout):
    PATH.parent.mkdir(parents=True, exist_ok=True)
    PATH.write_text(json.dumps(layout, indent=2) + "\n")


def parts(zones, layout):
    """[(zone name, LED count)] over all devices -> (stops, [per zone: its LEDs])

    Each LED is (stop, place in stop, stop length), or None if no fan has it.
    Stops are the fans in layout order, then any other strip of two or more.
    """
    where, stop = {}, 0
    for name, fans in layout.items():
        leds = []
        for n in fans:
            leds += [(stop, i, n) for i in range(n)]
            stop += 1
        where[name] = leds
    out = []
    for name, count in zones:
        if name.startswith("Addressable"):
            leds = where.get(name, [])[:count]
            leds += [None] * (count - len(leds))
        elif count > 1:
            leds = [(stop, i, count) for i in range(count)]
            stop += 1
        else:
            leds = [(0, 0, 1)] * count
        out.append(leds)
    return stop, out
