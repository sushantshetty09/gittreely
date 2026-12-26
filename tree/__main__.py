"""python -m tree <username> [-o tree.svg] [--data summary.json]"""
import argparse
import json
import os
from datetime import datetime, timezone

from .fetch import collect
from .model import build
from .render import draw


def main():
    ap = argparse.ArgumentParser(prog="tree", description="Draw a GitHub contribution tree.")
    ap.add_argument("username", nargs="?")
    ap.add_argument("-o", "--output", default="tree.svg")
    ap.add_argument("--data", help="draw from a saved summary instead of asking GitHub")
    ap.add_argument("--save", help="also save the summary as JSON")
    a = ap.parse_args()
    if a.data:
        with open(a.data) as f:
            data = json.load(f)
    else:
        token = os.environ.get("GITHUB_TOKEN")
        if not a.username or not token:
            ap.error("give a username, and set GITHUB_TOKEN")
        data = collect(a.username, token)
    if a.save:
        with open(a.save, "w") as f:
            json.dump(data, f, indent=2)
    folder = os.path.dirname(a.output)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(a.output, "w", encoding="utf-8") as f:
        f.write(draw(build(data, datetime.now(timezone.utc).year)))


if __name__ == "__main__":
    main()
