# lights

Scenes and animations for PC case lights, through
[OpenRGB](https://openrgb.org).

```
lights                 list everything
lights off             dark
lights ff6a00          one colour everywhere
lights blue tide       an animation; `lights blue` lists them;
                       also dusk, forest, sunset, ember and fans
lights temp            follow the CPU temperature, blue to red
lights hello           a welcome, then scenes by time of day (`lib/day.py`)
lights run COMMAND     run it, then pulse green or red by how it went
lights map             find where each fan begins, for `lights fans`
```

## Setup

Needs Linux, Nix and a running OpenRGB server. `lights temp` reads AMD's
`k10temp` sensor.

```
nix build .#python -o .python
ln -s "$PWD/bin/lights" ~/.local/bin/lights
```

Set your own device names, as `openrgb --list-devices` shows them, at the top
of `bin/lights` and `lib/play.py`. If direct mode shows red as green on your
board, that is `SWAPPED` in `lib/play.py` and `direct` in `bin/lights`.

## Adding an animation

Write a short function marked `@scene` in a file in
`lib/scenes/`. Check it with
`python3 tests/test_scenes.py`, which needs no lights.

## License

MIT
