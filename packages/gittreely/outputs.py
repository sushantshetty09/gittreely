"""The list of pictures to draw, one per line, with options as a query string: dist/tree-dark.svg?theme=night"""
from datetime import datetime, timezone
from pathlib import PurePosixPath
from urllib.parse import parse_qsl

THEMES = {"auto": None, "day": 12, "night": 22}     # the hour each sky starts from; None follows the viewer's theme


def parse(text, now=None):
    """Return (path, hour) for each line. Empty lines and lines starting with # are skipped."""
    lines = [line.strip() for line in text.splitlines()]
    now = now or datetime.now(timezone.utc)
    found = [parse_line(line, now) for line in lines if line and not line.startswith("#")]
    if not found:
        raise ValueError("Name at least one output, such as tree.svg")
    return found


def parse_line(line, now):
    path, _, query = line.partition("?")
    options = dict(parse_qsl(query, keep_blank_values=True))
    if not path.endswith(".svg") or PurePosixPath(path).is_absolute() or ".." in PurePosixPath(path).parts:
        raise ValueError(f"'{path}' must be an .svg file inside the output folder")
    if unknown := set(options) - {"theme", "hour", "utc"}:
        raise ValueError(f"'{line}' has an unknown option: {', '.join(sorted(unknown))}. Use theme, hour or utc")
    if "hour" in options:
        return path, read_number(options["hour"], 0, 23.999, "an hour. Use a number from 0 up to 24")
    if "utc" in options:
        offset = read_number(options["utc"], -12, 14, "a time zone. Use the hours from UTC, from -12 to 14")
        return path, (now.hour + now.minute / 60 + offset) % 24
    theme = options.get("theme", "auto")
    if theme not in THEMES:
        raise ValueError(f"'{theme}' isn't a theme. Use {', '.join(THEMES)}")
    return path, THEMES[theme]


def read_number(text, least, most, meaning):
    try:
        number = float(text)
    except ValueError:
        number = float("nan")
    if not least <= number <= most:
        raise ValueError(f"'{text}' isn't {meaning}")
    return number
