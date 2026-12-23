"""Play a scene, LED by LED, through the OpenRGB server.

usage: play.py FAMILY [SCENE [SECONDS]]
       play.py flash ok|fail

FAMILY is a file in scenes/. No SCENE lists them; no SECONDS plays until stopped.
SIGUSR1 and SIGUSR2 pulse green or red over a scene without interrupting it.
"flash" pulses over black, and exits 3 if another scene cut it short.
"""
import importlib
import math
import signal
import sys
import time

import layout
import signals

FPS = 20
BOARD, GPU, RAM = "X870 Steel Legend", "7900 XTX Phantom", "ENE DRAM"
# In direct mode this board shows red as green and green as red. Its built-in
# modes, the RAM and the GPU do not.
SWAPPED = (BOARD,)
GPU_COLOUR = (0, 40, 255)  # held still during animations, unless the family sets GPU


def main():
    family, name = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else ""
    flash = {"kind": None, "start": 0.0}

    def ripple(kind):
        flash.update(kind=kind, start=time.monotonic())

    signal.signal(signal.SIGUSR1, lambda *_: ripple("ok"))
    signal.signal(signal.SIGUSR2, lambda *_: ripple("fail"))
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(3 if family == "flash" else 0))

    if family == "flash":
        module, draw = None, lambda *_: (0, 0, 0)
    else:
        module = importlib.import_module(f"scenes.{family}")
        if name not in module.SCENES:
            for f in module.SCENES.values():
                print(f"  {f.__name__:8} {f.__doc__}")
            sys.exit(2 if name else 0)
        draw = module.SCENES[name]
    seconds = float(sys.argv[3]) if len(sys.argv) > 3 else math.inf
    fans = layout.load()
    by_fan = getattr(draw, "by_fan", False)
    if by_fan and not fans:
        sys.exit("lights: run `lights map` first, to find the fans")

    from openrgb import OpenRGBClient
    from openrgb.utils import RGBColor

    devices = [d for d in OpenRGBClient(name="lights").devices
               if any(k in d.name for k in (BOARD, GPU, RAM))]
    gpus = [d for d in devices if GPU in d.name]
    strips = [d for d in devices if GPU not in d.name]
    if not strips:
        sys.exit("lights: OpenRGB shows no board or RAM")
    for d in devices:
        d.set_mode("direct")

    def gpu(colour):
        for d in gpus:
            d.set_colors([RGBColor(*colour)] * len(d.leds), fast=True)

    # What each LED tells its scene: zone, place, length.
    zones = [(z.name, len(z.leds)) for d in strips for z in d.zones]
    stops, mapped = layout.parts(zones, fans or {})
    if by_fan:
        module.COUNT = stops
    targets, k = [], 0
    for nth, d in enumerate(strips):
        leds = []
        for z in d.zones:
            plain = [(nth * 10 + z.id, i, len(z.leds)) for i in range(len(z.leds))]
            leds += mapped[k] if by_fan else plain
            k += 1
        targets.append((d, leds))

    rest = (0, 0, 0) if family == "flash" else getattr(module, "GPU", GPU_COLOUR)
    if family == "flash":
        ripple(name)
    shown = None
    start = due = time.monotonic()
    try:
        while (t := (now := time.monotonic()) - start) < seconds:
            kind, dt = flash["kind"], now - flash["start"]
            if kind and dt >= signals.LENGTH:
                kind = flash["kind"] = None
            colour = signals.stepped(rest, kind, dt) if kind else rest
            if colour != shown:
                gpu(colour)
                shown = colour
            if family == "flash" and not kind:
                break
            for d, leds in targets:
                swap = any(k in d.name for k in SWAPPED)
                frame = []
                for led in leds:
                    c = draw(t, *led) if led else (0, 0, 0)
                    if kind:
                        c = signals.over(c, kind, dt)
                    if swap:
                        c = (c[1], c[0], c[2])
                    frame.append(RGBColor(*c))
                d.set_colors(frame, fast=True)
            due = max(due + 1 / FPS, time.monotonic())
            time.sleep(max(0, due - time.monotonic()))
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
