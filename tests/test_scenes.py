"""Every scene gives valid colours and is not flat. Needs no lights.

python3 tests/test_scenes.py
"""
import statistics
import sys
import unittest
from pathlib import Path

LIB = Path(__file__).resolve().parent.parent / "lib"
sys.path.insert(0, str(LIB))
import importlib

import day
import layout
import signals


class Scenes(unittest.TestCase):
    def test_scenes(self):
        for path in sorted((LIB / "scenes").glob("*.py")):
            for name, draw in importlib.import_module(f"scenes.{path.stem}").SCENES.items():
                with self.subTest(family=path.stem, scene=name):
                    px = [draw(t / 2, z, i, 80)
                          for t in range(240) for z in range(5) for i in range(0, 80, 3)]
                    self.assertTrue(all(isinstance(v, int) and 0 <= v <= 255 for p in px for v in p))
                    # The first blues varied by 0 to 23 in green, 0 in red: flat.
                    self.assertGreater(max(statistics.pstdev(p[c] for p in px) for c in (0, 1)), 30)

    def test_pulse(self):
        base = (0, 90, 255)
        for kind, colour in signals.COLOURS.items():
            for f in (signals.over, signals.stepped):
                px = [f(base, kind, k / 50) for k in range(200)]
                self.assertTrue(all(isinstance(v, int) and 0 <= v <= 255 for p in px for v in p))
                self.assertEqual(f(base, kind, signals.LENGTH), base)
                for peak in (0.5, 1.5):
                    self.assertEqual(f(base, kind, peak * signals.PULSE), colour)

    def test_day(self):
        want = {0: "ember", 5.9: "ember", 6.5: "forest", 12: "blue", 18: "sunset", 23: "ember"}
        for h, family in want.items():
            self.assertEqual((day.at(h)[0][1], day.at(h)[2]), (family, 1))
        entry, before, x = day.at(17 + day.FADE / 2)
        self.assertEqual((entry[1], before[1]), ("sunset", "blue"))
        self.assertAlmostEqual(x, 0.5)
        self.assertEqual(day.at(6)[1][1], "ember")  # the fade out of the night
        for t in range(0, 80):
            for z in range(day.COUNT):
                c = day.hello(t / 10, (z, 1, 8), (z, 1, 8))
                self.assertTrue(all(isinstance(v, int) and 0 <= v <= 255 for v in c))
        self.assertEqual(day.hello(0.1, (5, 0, 8), (5, 0, 8)), day.BLACK)

    def test_parts(self):
        zones = [("DRAM", 2), ("RGB", 1), ("Addressable Header 1", 5), ("Addressable Header 2", 2)]
        stops, leds = layout.parts(zones, {"Addressable Header 1": [2, 1], "Addressable Header 2": []})
        self.assertEqual(stops, 3)
        self.assertEqual(leds[0], [(2, 0, 2), (2, 1, 2)])
        self.assertEqual(leds[2], [(0, 0, 2), (0, 1, 2), (1, 0, 1), None, None])
        self.assertEqual(leds[3], [None, None])


if __name__ == "__main__":
    unittest.main()
