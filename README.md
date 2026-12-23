# lights

Scenes and animations for PC case lights, through
[OpenRGB](https://openrgb.org).

```
lights                 list everything
lights off             dark
lights ff6a00          one colour everywhere
lights blue tide       an animation; `lights blue` lists them
lights temp            follow the CPU temperature, blue to red
```

## Setup

Needs Linux, Nix and a running OpenRGB server. `lights temp` reads AMD's
`k10temp` sensor.

```
nix build .#python -o .python
ln -s "$PWD/bin/lights" ~/.local/bin/lights
```

Set your own device names, as `openrgb --list-devices` shows them, at the top
of `bin/lights` and `lib/play.py`.

## Adding an animation

Write a short function marked `@scene` in `lib/scenes/blue.py`. Check it with
`python3 tests/test_scenes.py`, which needs no lights.

## License

MIT
