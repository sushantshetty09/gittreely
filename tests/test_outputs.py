import os
import pathlib
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone

from gittreely.outputs import parse

ROOT = pathlib.Path(__file__).parent.parent


class Outputs(unittest.TestCase):
    def test_reads_one_picture_per_line_with_its_options(self):
        text = "\n # the default\n dist/tree.svg\ntree-dark.svg?theme=night\nnoon.svg?hour=12.5\n"
        self.assertEqual(parse(text), [("dist/tree.svg", None), ("tree-dark.svg", 22), ("noon.svg", 12.5)])

    def test_the_sky_can_follow_a_time_zone(self):
        now = datetime(2026, 12, 27, 20, 30, tzinfo=timezone.utc)
        text = "a.svg?utc=5.5\nb.svg?utc=-8\nc.svg?utc=0"
        self.assertEqual(parse(text, now), [("a.svg", 2), ("b.svg", 12.5), ("c.svg", 20.5)])

    def test_mistakes_are_refused(self):
        for text in ("", "tree.gif", "../tree.svg", "/tree.svg", "a.svg?theme=pink", "a.svg?colour=red", "a.svg?hour=24", "a.svg?hour=nan", "a.svg?hour=",
                     "a.svg?utc=15", "a.svg?utc=-13", "a.svg?utc=x", "a.svg?utc=nan"):
            with self.subTest(text), self.assertRaises(ValueError):
                parse(text)

    def test_the_command_draws_every_picture(self):
        with tempfile.TemporaryDirectory() as folder:
            subprocess.run([sys.executable, "-m", "gittreely", "--data", str(ROOT / "tests/fixtures/veteran.json"), "--folder", folder,
                            "--outputs", "tree.svg?theme=day\nmore/dark.svg?theme=night"],
                           check=True, env={**os.environ, "PYTHONPATH": str(ROOT / "packages")})
            self.assertIn('class="day"', (pathlib.Path(folder) / "tree.svg").read_text(encoding="utf-8")[:200])
            self.assertIn('class="night"', (pathlib.Path(folder) / "more/dark.svg").read_text(encoding="utf-8")[:200])
