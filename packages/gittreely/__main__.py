"""python -m gittreely <username> [--outputs "tree.svg"] [--folder dist] [--data summary.json]"""
import argparse
import json
import os
from datetime import datetime, timezone
from pathlib import Path

from . import __version__
from .fetch import collect
from .model import build
from .outputs import parse
from .render import at_hour, draw


def main():
    ap = argparse.ArgumentParser(prog="gittreely", description="Grow a tree from a GitHub user's public commits.")
    ap.add_argument("username", nargs="?")
    ap.add_argument("--version", action="version", version=__version__)
    ap.add_argument("-o", "--outputs", default="tree.svg", help="pictures to draw, one per line, such as tree.svg?theme=night")
    ap.add_argument("--folder", default=".", help="where the pictures go")
    ap.add_argument("--data", help="draw from a saved summary instead of asking GitHub")
    a = ap.parse_args()
    try:
        outputs = parse(a.outputs)
    except ValueError as e:
        ap.error(str(e))
    if a.data:
        data = json.loads(Path(a.data).read_text(encoding="utf-8"))
    else:
        token = os.environ.get("GITHUB_TOKEN")
        if not a.username or not token:
            ap.error("give a username, and set GITHUB_TOKEN")
        data = collect(a.username, token)
    svg = draw(build(data, datetime.now(timezone.utc).year))
    for path, hour in outputs:
        file = Path(a.folder, path)
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(svg if hour is None else at_hour(svg, hour), encoding="utf-8")


if __name__ == "__main__":
    main()
