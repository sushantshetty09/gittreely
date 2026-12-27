"""Build the website for GitHub Pages: python packages/demo/build.py OUTPUT_FOLDER"""
import json
import os
import pathlib
import re
import shutil
import sys
import urllib.request
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "packages"))

from gittreely.fetch import collect  # noqa: E402
from gittreely.model import build as shape  # noqa: E402
from gittreely.render import draw  # noqa: E402

BASE = "/gittreely/"
SERVER = "https://github-contribution-tree.vercel.app"   # draws trees for the preview; the same address is in public/app.js
POLICY = ("default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; font-src 'self'; "
          "img-src 'self' https://avatars.githubusercontent.com; "
          f"connect-src 'self' {SERVER} https://api.github.com https://raw.githubusercontent.com; "
          "base-uri 'none'; form-action 'self'")
PROFILE = ("login", "name", "avatar_url", "bio", "public_repos", "followers", "created_at")   # what the page shows


def profile(login, token):
    req = urllib.request.Request(f"https://api.github.com/users/{login}",
                                 headers={"Authorization": f"bearer {token}", "User-Agent": "gittreely"})
    with urllib.request.urlopen(req, timeout=10) as res:
        person = json.load(res)
    return {key: person[key] for key in PROFILE}


def draw_examples(out, token, collect=collect, profile=profile):
    """Draw the example trees ahead of time, so they open at once. The page asks the server for any that are missing."""
    folder = out / "trees"
    folder.mkdir(exist_ok=True)
    for login in re.findall(r'data-name="([\w-]+)"', (out / "index.html").read_text(encoding="utf-8")):
        try:
            svg = draw(shape(collect(login, token), datetime.now(timezone.utc).year))
            person = json.dumps(profile(login, token))
        except (Exception, SystemExit) as e:
            print(f"::warning::The example tree of {login} wasn't drawn: {type(e).__name__}")
            continue
        (folder / f"{login}.svg").write_text(svg, encoding="utf-8")
        (folder / f"{login}.json").write_text(person, encoding="utf-8")


def build(out, token=None):
    shutil.copytree(ROOT / "packages" / "demo" / "public", out, dirs_exist_ok=True)
    shutil.copy(ROOT / "packages" / "github-tree" / "github-tree.js", out)
    if token:
        draw_examples(out, token)
    tag = f'<meta charset="utf-8">\n<meta http-equiv="Content-Security-Policy" content="{POLICY}">'
    for page in out.glob("*.html"):
        html = re.sub(r'((?:href|src)="|url\()/(?!/)', rf"\g<1>{BASE}", page.read_text(encoding="utf-8"))
        page.write_text(html.replace('<meta charset="utf-8">', tag, 1), encoding="utf-8")
    home = (out / "index.html").read_text(encoding="utf-8")
    (out / "404.html").write_text(home, encoding="utf-8")     # lets /gittreely/USERNAME open the page
    first = re.search(r'data-name="([\w-]+)"', home)[1]
    if (out / "trees" / f"{first}.svg").exists():
        early = f'<link rel="preload" href="{BASE}trees/{first}.svg" as="fetch" crossorigin>\n</head>'
        (out / "index.html").write_text(home.replace("</head>", early, 1), encoding="utf-8")


if __name__ == "__main__":
    build(pathlib.Path(sys.argv[1]), os.environ.get("GITHUB_TOKEN"))
