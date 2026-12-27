import contextlib
import io
import json
import pathlib
import unittest
import xml.etree.ElementTree as ET

from api.svg import FRESH, RETRY, SAVED, cache_rule, local_hour, picture, username

FIXTURES = pathlib.Path(__file__).parent / "fixtures"


def load(name):
    return json.loads((FIXTURES / f"{name}.json").read_text())


class Routes(unittest.TestCase):
    def test_a_browser_gets_the_page_and_a_readme_gets_the_picture(self):
        page, picture_ = json.loads((FIXTURES.parent.parent / "vercel.json").read_text())["rewrites"]
        self.assertEqual(page["source"], picture_["source"])
        self.assertEqual(page["destination"], "/index.html")
        self.assertEqual(page["has"][0]["key"], "accept")
        self.assertNotIn("has", picture_)


class Web(unittest.TestCase):
    def setUp(self):
        SAVED.clear()

    def test_username_comes_from_either_address(self):
        self.assertEqual(username("/api/svg?username=octo-cat"), "octo-cat")
        self.assertEqual(username("/octo-cat"), "octo-cat")

    def test_reads_the_owners_time_zone(self):
        noon = 12 * 3600
        for query, hour in (("?utc=5.5", 17.5), ("?utc=-5", 7), ("?username=a&utc=14", 2), ("", None),
                            ("?utc=99", None), ("?utc=nan", None), ("?utc=<b>", None)):
            with self.subTest(query):
                self.assertEqual(local_hour(f"/a{query}", noon), hour)

    def test_draws_the_tree(self):
        svg, keep = picture("veteran", "", lambda login, token: load("veteran"))
        self.assertIn("@veteran", svg)
        self.assertEqual(keep, FRESH)

    def test_new_commits_show_after_the_fresh_time_and_not_before(self):
        asked = []

        def ask(login, token):
            asked.append(login)
            return {**load("veteran"), "since": 2014 + len(asked)}
        first, _ = picture("veteran", "", ask, now=1000)
        again, _ = picture("Veteran", "", ask, now=1000 + FRESH - 1)
        later, _ = picture("veteran", "", ask, now=1000 + FRESH)
        self.assertEqual(first, again)
        self.assertIn("since 2016", later)
        self.assertEqual(len(asked), 2)

    def test_last_good_tree_stays_when_github_is_down(self):
        def down(login, token):
            raise OSError("secret detail")
        good, _ = picture("veteran", "", lambda login, token: load("veteran"), now=1000)
        with contextlib.redirect_stderr(io.StringIO()):
            svg, keep = picture("veteran", "", down, now=1000 + FRESH)
        self.assertEqual((svg, keep), (good, RETRY))

    def test_only_good_trees_may_be_shown_late(self):
        self.assertIn("stale-while-revalidate", cache_rule(FRESH))
        self.assertNotIn("stale-while-revalidate", cache_rule(RETRY))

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
