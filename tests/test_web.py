import contextlib
import io
import json
import pathlib
import unittest
import xml.etree.ElementTree as ET

from api.svg import picture, username

FIXTURES = pathlib.Path(__file__).parent / "fixtures"


def load(name):
    return json.loads((FIXTURES / f"{name}.json").read_text())


class Web(unittest.TestCase):
    def test_username_comes_from_either_address(self):
        self.assertEqual(username("/api/svg?username=octo-cat"), "octo-cat")
        self.assertEqual(username("/octo-cat"), "octo-cat")

    def test_draws_the_tree(self):
        svg, keep = picture("veteran", "", lambda login, token: load("veteran"))
        self.assertIn("@veteran", svg)
        self.assertGreater(keep, 3600)

    def test_problems_become_a_readable_picture(self):
        def fail(error):
            def ask(login, token):
                raise error
            return ask
        cases = [("<b>", fail(AssertionError()), "username"),
                 ("nobody", fail(SystemExit("GitHub API error: Could not resolve to a User")), "No GitHub user"),
                 ("octocat", fail(SystemExit("GitHub API error: secret detail")), "resting"),
                 ("octocat", fail(OSError("secret detail")), "resting")]
        for login, ask, expected in cases:
            with self.subTest(expected), contextlib.redirect_stderr(io.StringIO()):
                svg, _ = picture(login, "", ask)
                ET.fromstring(svg)
                self.assertIn(expected, svg)
                self.assertNotIn("secret", svg)
