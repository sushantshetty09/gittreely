"""The tree as a web picture: /USERNAME returns that person's tree."""
import os
import re
import sys
from datetime import datetime, timezone
from html import escape
from http.server import BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlsplit

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tree.fetch import collect  # noqa: E402
from tree.model import build  # noqa: E402
from tree.render import draw  # noqa: E402

USERNAME = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})")
FRESH, RETRY = 6 * 3600, 60   # seconds a good tree and an error message are kept


def username(path):
    url = urlsplit(path)
    return (parse_qs(url.query).get("username") or [url.path.rstrip("/").rsplit("/", 1)[-1]])[0]


def message(text):
    """GitHub hides pictures that fail, so problems are drawn as a picture too."""
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 240" width="900" height="240" role="img">'
            '<rect width="900" height="240" rx="16" fill="#eef4e9"/><text x="450" y="133" text-anchor="middle" '
            f'font-family="sans-serif" font-size="38" fill="#1d2b22">{escape(text)}</text></svg>')


def picture(login, token, collect=collect):
    """Return the SVG and how long it may be kept."""
    if not USERNAME.fullmatch(login):
        return message("That isn't a GitHub username"), FRESH
    try:
        data = collect(login, token)
        return draw(build(data, datetime.now(timezone.utc).year)), FRESH
    except SystemExit as e:
        if "Could not resolve" in str(e) or "No GitHub user" in str(e):
            return message(f"No GitHub user called {login}"), RETRY
        print(e, file=sys.stderr)
    except Exception as e:
        print(type(e).__name__, e, file=sys.stderr)
    return message("The tree is resting. Try again in a minute."), RETRY


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        svg, keep = picture(username(self.path), os.environ.get("GITHUB_TOKEN", ""))
        body = svg.encode()
        self.send_response(200)
        self.send_header("Content-Type", "image/svg+xml; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", f"public, max-age={min(keep, 3600)}, s-maxage={keep}")
        self.send_header("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)
