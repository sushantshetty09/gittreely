"""The list of pictures to draw, one per line, with options as a query string: dist/tree-dark.svg?theme=night"""
from pathlib import PurePosixPath
from urllib.parse import parse_qsl

THEMES = {"auto": None, "day": 12, "night": 22}     # the hour each sky starts from; None follows the viewer's theme


def parse(text):
    """Return (path, hour) for each line. Empty lines and lines starting with # are skipped."""
    lines = [line.strip() for line in text.splitlines()]
    found = [parse_line(line) for line in lines if line and not line.startswith("#")]
    if not found:
        raise ValueError("Name at least one output, such as tree.svg")
    return found


def parse_line(line):
    path, _, query = line.partition("?")
    options = dict(parse_qsl(query, keep_blank_values=True))
    if not path.endswith(".svg") or PurePosixPath(path).is_absolute() or ".." in PurePosixPath(path).parts:
        raise ValueError(f"'{path}' must be an .svg file inside the output folder")
    if unknown := set(options) - {"theme", "hour"}:
        raise ValueError(f"'{line}' has an unknown option: {', '.join(sorted(unknown))}. Use theme or hour")
    if "hour" in options:
        return path, read_hour(options["hour"])
    theme = options.get("theme", "auto")
    if theme not in THEMES:
        raise ValueError(f"'{theme}' isn't a theme. Use {', '.join(THEMES)}")
    return path, THEMES[theme]


def read_hour(text):
    try:
        hour = float(text)
    except ValueError:
        hour = -1
    if not 0 <= hour < 24:
        raise ValueError(f"'{text}' isn't an hour. Use a number from 0 up to 24")
    return hour
