import contextlib
import importlib.util
import io
import json
import pathlib
import tempfile
import unittest

ROOT = pathlib.Path(__file__).parent.parent
PUBLIC = ROOT / "packages" / "demo" / "public"
spec = importlib.util.spec_from_file_location("build_pages", ROOT / "packages" / "demo" / "build.py")
pages = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pages)


class Pages(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.out = pathlib.Path(folder.name)

    def read(self, name):
        return (self.out / name).read_text(encoding="utf-8")

    def test_every_local_link_works_under_the_project_folder(self):
        pages.build(self.out)
        for page in self.out.glob("*.html"):
            html = page.read_text(encoding="utf-8")
            self.assertIn("Content-Security-Policy", html)
            self.assertNotRegex(html, r'((href|src)="|url\()/(?!gittreely/)')
            for name in pages.re.findall(r'(?:(?:href|src)="|url\()/gittreely/([^")]+)', html):
                self.assertTrue((self.out / name).is_file(), name)
        self.assertEqual(self.read("404.html"), self.read("index.html"))

    def test_examples_are_drawn_ahead_and_one_failure_does_not_stop_the_rest(self):
        def collect(login, token):
            if login == "mojombo":
                raise SystemExit("GitHub is down")
            return json.loads((ROOT / "tests/fixtures/veteran.json").read_text())
        pages.shutil.copy(PUBLIC / "index.html", self.out)
        with contextlib.redirect_stdout(io.StringIO()) as said:
            pages.draw_examples(self.out, "", collect, lambda login, token: {"login": login})
        self.assertIn("mojombo", said.getvalue())
        self.assertFalse((self.out / "trees/mojombo.svg").exists())
        for login in ("torvalds", "defunkt", "pjhyett"):
            self.assertIn("<metadata>", self.read(f"trees/{login}.svg"))
            self.assertEqual(json.loads(self.read(f"trees/{login}.json")), {"login": login})

    def test_the_page_and_the_build_use_the_same_server(self):
        self.assertIn(f'"{pages.SERVER}"', (PUBLIC / "app.js").read_text(encoding="utf-8"))

    def test_the_lines_people_copy_only_point_to_github(self):
        plant = (PUBLIC / "plant.js").read_text(encoding="utf-8")
        self.assertNotIn("vercel.app/$", plant)
        self.assertNotIn("SERVER", plant)

    def test_pages_load_nothing_from_other_sites(self):
        for page in PUBLIC.glob("*.html"):
            self.assertNotRegex(page.read_text(encoding="utf-8"), r'<(?:link|script|img)[^>]*(?:href|src)="https?:', page.name)
