"""The tree as a web picture: /USERNAME returns that person's tree."""
import os
import re
import sys
import time
from datetime import datetime, timezone
from html import escape
from http.server import BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlsplit

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "packages"))

from gittreely.fetch import collect  # noqa: E402
from gittreely.model import build  # noqa: E402
from gittreely.render import at_hour, draw  # noqa: E402

USERNAME = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})")
FRESH, RETRY = 15 * 60, 60    # seconds a good tree and an error message are kept
IN_BROWSER, STALE = 300, 3600   # after FRESH, an old tree may be shown this long while a new one is drawn
SAVED, MOST_SAVED = {}, 300     # recent trees: spares the GitHub token, and stands in when GitHub is down


def username(path):
    url = urlsplit(path)
    return (parse_qs(url.query).get("username") or [url.path.rstrip("/").rsplit("/", 1)[-1]])[0]


def local_hour(path, now):
    """The hour where the profile's owner lives, from ?utc=5.5 in the address. None if it's missing or wrong."""
    try:
        offset = float(parse_qs(urlsplit(path).query)["utc"][0])
    except (KeyError, ValueError):
        return None
    return (now / 3600 + offset) % 24 if -12 <= offset <= 14 else None


def message(text):
    """GitHub hides pictures that fail, so problems are drawn as a picture too."""
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 240" width="900" height="240" role="img">'
            '<rect width="900" height="240" rx="16" fill="#eef4e9"/><text x="450" y="133" text-anchor="middle" '
            f'font-family="sans-serif" font-size="38" fill="#1d2b22">{escape(text)}</text></svg>')


def save(login, svg, now):
    while len(SAVED) >= MOST_SAVED:
        SAVED.pop(next(iter(SAVED)), None)
    SAVED.pop(login, None)
    SAVED[login] = (now, svg)


def picture(login, token, collect=collect, now=None):
    """Return the SVG and how long it may be kept."""
    if not USERNAME.fullmatch(login):
        return message("That isn't a GitHub username"), FRESH
    now = time.time() if now is None else now
    drawn, saved = SAVED.get(login.lower(), (0, None))
    if saved and now - drawn < FRESH:          # adding ?anything to the address can't force a redraw
        return saved, max(RETRY, int(FRESH - (now - drawn)))
    try:
        data = collect(login, token)
        svg = draw(build(data, datetime.now(timezone.utc).year))
        save(login.lower(), svg, now)
        return svg, FRESH
    except SystemExit as e:
        if "Could not resolve" in str(e) or "No GitHub user" in str(e):
            return message(f"No GitHub user called {login}"), RETRY
        print(e, file=sys.stderr)
    except Exception as e:
        print(type(e).__name__, e, file=sys.stderr)
    return saved or message("The tree is resting. Try again in a minute."), RETRY


def cache_rule(keep):
    late = f", stale-while-revalidate={STALE}" if keep > RETRY else ""
    return f"public, max-age={min(keep, IN_BROWSER)}, s-maxage={keep}{late}"


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        svg, keep = picture(username(self.path), os.environ.get("GITHUB_TOKEN", ""))
        hour = local_hour(self.path, time.time())
        body = (svg if hour is None else at_hour(svg, hour)).encode()
        self.send_response(200)
        self.send_header("Content-Type", "image/svg+xml; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", cache_rule(keep))
        self.send_header("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Access-Control-Allow-Origin", "*")     # public pictures, also shown by the page on GitHub Pages
        self.end_headers()
        self.wfile.write(body)
