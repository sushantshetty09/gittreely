"""Build the GitHub Pages copy of the site: python packages/demo/build.py OUTPUT_FOLDER"""
import json
import pathlib
import re
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
BASE = "/gittreely/"
SERVER = "https://github-contribution-tree.vercel.app"   # draws the trees; the same address is in public/app.js


def policy():
    """The home page's security policy from vercel.json, as a tag, because Pages can't send headers."""
    headers = json.loads((ROOT / "vercel.json").read_text(encoding="utf-8"))["headers"]
    home = next(rule for rule in headers if rule["source"] == "/")["headers"]
    value = next(h["value"] for h in home if h["key"] == "Content-Security-Policy")
    value = value.replace("connect-src 'self'", f"connect-src 'self' {SERVER}").replace("; frame-ancestors 'none'", "")
    return f'<meta http-equiv="Content-Security-Policy" content="{value}">'


def build(out):
    shutil.copytree(ROOT / "packages" / "demo" / "public", out, dirs_exist_ok=True)
    shutil.copy(ROOT / "packages" / "github-tree" / "github-tree.js", out)
    for page in out.glob("*.html"):
        html = re.sub(r'(href|src)="/(?!/)', rf'\1="{BASE}', page.read_text(encoding="utf-8"))
        page.write_text(html.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n' + policy(), 1), encoding="utf-8")
    shutil.copy(out / "index.html", out / "404.html")     # lets /gittreely/USERNAME open the page


if __name__ == "__main__":
    build(pathlib.Path(sys.argv[1]))
