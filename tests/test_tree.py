import json
import pathlib
import re
import unittest
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

from gittreely.fetch import collect
from gittreely.model import MAX_BRANCHES, MAX_LEAVES, MIN_BRANCHES, build, depth, leaf_count
from gittreely.render import at_hour, draw, leaf_colour

FIXTURES = pathlib.Path(__file__).parent / "fixtures"
NOW = datetime(2026, 12, 26, tzinfo=timezone.utc)


def load(name):
    return json.loads((FIXTURES / f"{name}.json").read_text())


def leaves(tree):
    return {b["lang"]["name"]: sum(len(t["leaves"]) for t in b["twigs"]) for b in tree["branches"]}


def lightness(colour):
    return sum(int(colour[i:i + 2], 16) for i in (1, 3, 5))


class Shape(unittest.TestCase):
    def test_own_languages_come_first_then_common_ones(self):
        for path in FIXTURES.glob("*.json"):
            with self.subTest(path.stem):
                data = load(path.stem)
                got, own = leaves(build(data, 2026)), {l["name"] for l in data["languages"]}
                self.assertGreaterEqual(len(got), MIN_BRANCHES)
                self.assertLessEqual(len(got), MAX_BRANCHES)
                self.assertTrue(own <= set(got) or len(own) > MAX_BRANCHES)
                for name, count in got.items():
                    self.assertEqual(count > 0, name in own, name)

    def test_no_commits_means_named_bare_branches(self):
        tree = build(load("empty"), 2026)
        self.assertEqual(sum(leaves(tree).values()), 0)
        svg = draw(tree)
        self.assertIn("Waiting for the first commit", svg)
        self.assertIn(">JavaScript</text>", svg)

    def test_oldest_language_grows_lowest(self):
        years = [b["lang"]["first_year"] for b in build(load("veteran"), 2026)["branches"]]
        self.assertEqual(years, sorted(years))

    def test_more_commits_more_leaves(self):
        counts = [leaf_count(c, 1) for c in (0, 1, 5, 50, 250)]
        self.assertEqual(counts, sorted(set(counts)))

    def test_more_commits_darker_leaves(self):
        for colour in ("#3178c6", "#f1e05a", "#555555"):
            shades = [lightness(leaf_colour(colour, depth(c), False, 0, 0)) for c in (1, 20, 500)]
            self.assertEqual(shades, sorted(set(shades), reverse=True))

    def test_leaf_limit(self):
        self.assertLessEqual(sum(leaves(build(load("polyglot"), 2026)).values()), MAX_LEAVES + 10)


class Drawing(unittest.TestCase):
    def test_every_sample_is_valid_small_and_script_free(self):
        for path in FIXTURES.glob("*.json"):
            with self.subTest(path.stem):
                svg = draw(build(load(path.stem), 2026))
                ET.fromstring(svg)
                self.assertLess(len(svg.encode()), 400_000)
                self.assertNotRegex(svg, r"<script|\bon\w+=|https?://(?!www\.w3\.org)")

    def test_same_person_same_tree_other_person_other_tree(self):
        data = load("veteran")
        a, b = draw(build(data, 2026)), draw(build(data, 2026))
        c = draw(build({**data, "login": "someone-else"}, 2026))
        self.assertEqual(a, b)
        self.assertNotEqual(re.findall(r'd="[^"]+"', a), re.findall(r'd="[^"]+"', c))

    def test_two_trees_can_share_a_page(self):
        ids = [set(re.findall(r'id="([^"]+)"', draw(build(load(n), 2026)))) for n in ("veteran", "empty")]
        self.assertFalse(ids[0] & ids[1])

    def test_leaves_on_a_web_page_fall_only_after_a_shake(self):
        svg = draw(build(load("veteran"), 2026))
        self.assertIn('class="fall"', svg)
        self.assertEqual(re.findall(r"\s*([^{}]*)\{[^{}]*animation(?:-name)?:fall\b", svg[:svg.index("</style>")]), [".shaken .fall", "svg:not(.live) .fall"])

    def test_only_a_picture_shakes_by_itself(self):
        svg = draw(build(load("veteran"), 2026))
        for rule in ("svg:not(.live) :nth-child(even)>.fall{animation-name:shed", "svg:not(.live) :is(.t,.b,.w){animation-name:var(--k),jolt"):
            self.assertIn(rule, svg)

    def test_sun_and_moon_move_in_a_picture_in_real_time(self):
        svg = draw(build(load("veteran"), 2026))
        for part in ("sky-orb", "sky-sun", "sky-moon", "sky-cast", "sky-s0"):
            self.assertIn(f"@keyframes {part}{{", svg)
            self.assertIn(f"{{animation:{part} ", svg)
        self.assertIn("--start:-43200.00s", at_hour(svg, 12))
        self.assertIn("animation:sky-orb 43200s ", svg)       # 12 hours from rising to setting

    def test_sun_and_moon_stay_clear_of_the_leaves(self):
        svg = draw(build(load("veteran"), 2026))
        orb = re.search(r"@keyframes sky-orb\{(.*?)\}\}", svg)[1]
        places = [int(x) for x in re.findall(r"translate\((\d+)px", orb)]
        self.assertTrue(places)
        self.assertFalse([x for x in places if 200 < x < 700])

    def test_sky_follows_the_hour(self):
        svg = draw(build(load("veteran"), 2026))
        for hour, time in ((0, "night"), (5.9, "night"), (6, "low-sun"), (12, "day"), (17.9, "low-sun"), (18, "night"), (23.9, "night")):
            with self.subTest(hour):
                self.assertEqual(ET.fromstring(at_hour(svg, hour)).get("class"), time)
        self.assertIn("--ly:90.0px", at_hour(svg, 12))

    def test_has_a_sun_a_moon_and_a_shadow_that_can_turn(self):
        svg = draw(build(load("veteran"), 2026))
        for part in ('class="sun"', 'class="moon"', 'class="wash"', 'class="cast"', "svg.night{", "svg.low-sun{", "prefers-color-scheme:dark"):
            self.assertIn(part, svg)

    def test_carries_the_numbers_it_was_drawn_from(self):
        data = load("veteran")
        meta = ET.fromstring(draw(build(data, 2026))).find("{http://www.w3.org/2000/svg}metadata")
        got = {l["name"]: l["commits"] for l in json.loads(meta.text)["languages"]}
        self.assertEqual(got, {l["name"]: l["commits"] for l in data["languages"]})

    def test_names_are_escaped(self):
        data = load("one-language")
        data["languages"][0]["name"] = "<b>&"
        ET.fromstring(draw(build(data, 2026)))


class Fetch(unittest.TestCase):
    def fake(self, repos):
        def query(q, variables, token):
            if "createdAt" in q:
                return {"user": {"createdAt": "2025-03-01T00:00:00Z"}}
            year = variables["from"][:4]
            return {"user": {"contributionsCollection": {"commitContributionsByRepository": repos.get(year, [])}}}
        return query

    def repo(self, name, commits, last, langs, fork=False, private=False):
        return {"contributions": {"totalCount": commits, "nodes": [{"occurredAt": last}]},
                "repository": {"nameWithOwner": name, "isFork": fork, "isPrivate": private, "languages": {
                    "edges": [{"size": s, "node": {"name": n, "color": "#123456"}} for n, s in langs.items()]}}}

    def test_commits_are_shared_between_languages(self):
        got = collect("x", "t", NOW, self.fake({
            "2025": [self.repo("x/a", 10, "2025-12-01T00:00:00Z", {"Python": 100})],
            "2026": [self.repo("x/a", 20, "2026-12-20T00:00:00Z", {"Python": 75, "HTML": 25, "Dockerfile": 900}),
                     self.repo("x/fork", 99, "2026-12-20T00:00:00Z", {"C": 1}, fork=True),
                     self.repo("x/secret", 99, "2026-12-20T00:00:00Z", {"Rust": 1}, private=True)]}))
        langs = {l["name"]: l for l in got["languages"]}
        self.assertEqual(set(langs), {"Python", "HTML"})
        self.assertEqual((langs["Python"]["commits"], langs["HTML"]["commits"]), (25, 5))
        self.assertEqual((langs["Python"]["first_year"], langs["Python"]["days_since"], langs["Python"]["repos"]), (2025, 6, 1))

    def test_no_history(self):
        self.assertEqual(collect("x", "t", NOW, self.fake({}))["languages"], [])


if __name__ == "__main__":
    unittest.main()
