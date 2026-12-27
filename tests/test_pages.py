import importlib.util
import pathlib
import tempfile
import unittest

ROOT = pathlib.Path(__file__).parent.parent
spec = importlib.util.spec_from_file_location("build_pages", ROOT / "packages" / "demo" / "build.py")
pages = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pages)


class Pages(unittest.TestCase):
    def test_every_local_link_works_under_the_project_folder(self):
        with tempfile.TemporaryDirectory() as folder:
            out = pathlib.Path(folder)
            pages.build(out)
            for page in out.glob("*.html"):
                html = page.read_text(encoding="utf-8")
                self.assertIn("Content-Security-Policy", html)
                self.assertNotRegex(html, r'(href|src)="/(?!gittreely/)')
                for name in pages.re.findall(r'(?:href|src)="/gittreely/([^"]+)"', html):
                    self.assertTrue((out / name).is_file(), name)
            self.assertEqual((out / "404.html").read_text(encoding="utf-8"), (out / "index.html").read_text(encoding="utf-8"))

    def test_the_page_and_the_build_use_the_same_server(self):
        self.assertIn(f'"{pages.SERVER}"', (ROOT / "packages" / "demo" / "public" / "app.js").read_text(encoding="utf-8"))
