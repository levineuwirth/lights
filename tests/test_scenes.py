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


class Scenes(unittest.TestCase):
    def test_scenes(self):
        for path in sorted((LIB / "scenes").glob("*.py")):
            for name, draw in importlib.import_module(f"scenes.{path.stem}").SCENES.items():
                with self.subTest(family=path.stem, scene=name):
                    px = [draw(t / 2, z, i, 80)
                          for t in range(240) for z in range(5) for i in range(0, 80, 3)]
                    self.assertTrue(all(isinstance(v, int) and 0 <= v <= 255 for p in px for v in p))
                    # The first blues varied by 0 to 23 in green and looked flat.
                    self.assertGreater(statistics.pstdev(p[1] for p in px), 30)


if __name__ == "__main__":
    unittest.main()
