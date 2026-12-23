"""Play a scene, LED by LED, through the OpenRGB server.

usage: play.py FAMILY [SCENE [SECONDS]]

FAMILY is a file in scenes/. No SCENE lists them; no SECONDS plays until stopped.
"""
import importlib
import math
import signal
import sys
import time

FPS = 20
BOARD, GPU, RAM = "X870 Steel Legend", "7900 XTX Phantom", "ENE DRAM"
GPU_COLOUR = (0, 40, 255)  # held still during animations


def main():
    family = sys.argv[1]
    scenes = importlib.import_module(f"scenes.{family}").SCENES
    name = sys.argv[2] if len(sys.argv) > 2 else ""
    if name not in scenes:
        for f in scenes.values():
            print(f"  {f.__name__:8} {f.__doc__}")
        sys.exit(2 if name else 0)
    seconds = float(sys.argv[3]) if len(sys.argv) > 3 else math.inf

    from openrgb import OpenRGBClient
    from openrgb.utils import RGBColor

    draw = scenes[name]
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    client = OpenRGBClient(name="lights")
    targets = []
    for d in client.devices:
        if not any(k in d.name for k in (BOARD, GPU, RAM)):
            continue
        d.set_mode("direct")
        if GPU in d.name:
            d.set_colors([RGBColor(*GPU_COLOUR)] * len(d.leds), fast=True)
        else:
            z0 = len(targets) * 10
            targets.append((d, [(z0 + z.id, i, len(z.leds))
                                for z in d.zones for i in range(len(z.leds))]))
    if not targets:
        sys.exit("lights: OpenRGB shows no board or RAM")

    start = due = time.monotonic()
    try:
        while (t := time.monotonic() - start) < seconds:
            for d, leds in targets:
                d.set_colors([RGBColor(*draw(t, *led)) for led in leds], fast=True)
            due = max(due + 1 / FPS, time.monotonic())
            time.sleep(max(0, due - time.monotonic()))
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
