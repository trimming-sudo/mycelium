"""Unit and CLI tests for mycelium (standard library only)."""

import os
import subprocess
import sys
import unittest
from pathlib import Path

import mycelium

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "mycelium.py"


class ColorTests(unittest.TestCase):
    def test_scale_clamps(self):
        self.assertEqual(mycelium.scale((10, 200, 300), 2.0), (20, 255, 255))
        self.assertEqual(mycelium.scale((10, 200, 300), -1.0), (0, 0, 0))

    def test_mix_endpoints(self):
        a, b = (0, 10, 20), (100, 110, 120)
        self.assertEqual(mycelium.mix(a, b, 0.0), a)
        self.assertEqual(mycelium.mix(a, b, 1.0), b)
        self.assertEqual(mycelium.mix(a, b, 0.5), (50, 60, 70))

    def test_make_lut_length_and_endpoints(self):
        stops = [(0, 0, 0), (10, 20, 30), (40, 50, 60)]
        lut = mycelium.make_lut(stops, n=256)
        self.assertEqual(len(lut), 256)
        self.assertEqual(lut[0], stops[0])
        self.assertEqual(lut[-1], stops[-1])

    def test_color_lut(self):
        lut = mycelium.color_lut((100, 150, 200))
        self.assertEqual(len(lut), 256)
        self.assertTrue(all(isinstance(c, tuple) and len(c) == 3 for c in lut))

    def test_build_luts(self):
        fg, bg = mycelium.build_luts(mycelium.THEMES["pandora"])
        self.assertEqual(len(fg), 5)
        self.assertEqual(len(bg), 5)
        for lut in fg + bg:
            self.assertEqual(len(lut), 256)
            self.assertTrue(lut[0].startswith("\x1b["))


class ThemeTests(unittest.TestCase):
    def test_theme_names_match_themes(self):
        self.assertEqual(set(mycelium.THEME_NAMES), set(mycelium.THEMES))

    def test_default_theme_is_aurora(self):
        self.assertEqual(mycelium.THEME_NAMES[0], "aurora")

    def test_every_theme_is_complete(self):
        for name, theme in mycelium.THEMES.items():
            with self.subTest(theme=name):
                for key in ("ramp", "pulse", "mush", "spore", "food"):
                    self.assertIn(key, theme)
                self.assertGreaterEqual(len(theme["ramp"]), 2)
                self.assertEqual(len(theme["mush"]), 3)
                for color in [theme["pulse"], theme["spore"], theme["food"], *theme["mush"]]:
                    self.assertEqual(len(color), 3)
                    self.assertTrue(all(0 <= channel <= 255 for channel in color))

    def test_every_theme_builds_luts(self):
        for name in mycelium.THEME_NAMES:
            with self.subTest(theme=name):
                fg, bg = mycelium.build_luts(mycelium.THEMES[name])
                self.assertEqual(len(fg), 5)
                self.assertEqual(len(bg), 5)


class SpreadTests(unittest.TestCase):
    def test_farthest_spot_inside_bounds(self):
        import random

        random.seed(1)
        x, y = mycelium.farthest_spot([], 80, 48)
        self.assertTrue(0 <= x < 80)
        self.assertTrue(0 <= y < 48)

    def test_farthest_spot_stays_away_from_sites(self):
        import random

        random.seed(2)
        sites = [(5.0, 5.0), (75.0, 43.0), (5.0, 43.0), (75.0, 5.0)]
        x, y = mycelium.farthest_spot(sites, 80, 48)
        nearest = min((x - sx) ** 2 + (y - sy) ** 2 for sx, sy in sites) ** 0.5
        self.assertGreater(nearest, 12.0)

    def test_farthest_spot_respects_margins(self):
        import random

        random.seed(3)
        x, y = mycelium.farthest_spot([(1.0, 1.0)], 40, 20, margin=4.0)
        self.assertGreaterEqual(x, 4.0)
        self.assertGreaterEqual(y, 4.0)
        self.assertLessEqual(x, 36.0)
        self.assertLessEqual(y, 16.0)

    def test_tips_default_to_one_colony(self):
        tip = mycelium.Tip(10, 10, 0.0)
        self.assertEqual(tip.colony, 0)


class CliTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_list(self):
        result = self.run_cli("--list")
        self.assertEqual(result.returncode, 0)
        for name in mycelium.THEME_NAMES:
            self.assertIn(name, result.stdout)

    def test_version(self):
        result = self.run_cli("--version")
        self.assertEqual(result.returncode, 0)
        self.assertIn(mycelium.__version__, result.stdout)

    def test_unknown_theme(self):
        result = self.run_cli("--theme", "definitely-not-a-theme")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Unknown theme", result.stderr)

    def test_seed_option(self):
        result = self.run_cli("--seed", "42", "--list")
        self.assertEqual(result.returncode, 0)

    def test_menu_option(self):
        result = self.run_cli("--menu", "--list")
        self.assertEqual(result.returncode, 0)
        self.assertIn("aurora", result.stdout)

    @unittest.skipUnless(os.name == "posix", "needs a POSIX terminal")
    def test_theme_names_are_case_insensitive(self):
        result = self.run_cli("--theme", "PANDORA")
        self.assertEqual(result.returncode, 1)
        self.assertNotIn("Unknown theme", result.stderr)
        self.assertIn("interactive terminal", result.stderr)

    @unittest.skipUnless(os.name == "posix", "needs a POSIX terminal")
    def test_refuses_non_tty(self):
        result = self.run_cli("--theme", "pandora")
        self.assertEqual(result.returncode, 1)
        self.assertIn("interactive terminal", result.stderr)


if __name__ == "__main__":
    unittest.main()
