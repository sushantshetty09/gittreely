"""The moving sky of a README picture: the sun and moon cross it in real time, starting from the hour it is drawn for.

On a web page github-tree.js adds the class "live", which turns this off and follows the real clock instead."""
import math

DAY_LENGTH = 24 * 60 * 60   # seconds in a real day; the sun and the moon each cross the sky once in it
SUNRISE, SUNSET = 6, 18      # hours
DAY_START, NIGHT_START = 10, 21   # where the day begins in light and dark mode when the owner's hour isn't known

# Hours at which each palette is fully shown. The colours blend in between.
TIMES = ((0, "night"), (5, "night"), (6.5, "low"), (8.5, "day"), (15.5, "day"), (17.5, "low"), (19, "night"), (24, "night"))
COLOURS = ((".s0", "stop-color", "--s0"), (".s1", "stop-color", "--s1"), (".g0", "stop-color", "--g0"), (".g1", "stop-color", "--g1"),
           (".beam", "stop-color", "--beam"), (".h1", "fill", "--h1"), (".h2", "fill", "--h2"), (".ink", "fill", "--ink"),
           (".soft", "fill", "--soft"), (".sh", "fill", "--sh"), (".gr", "stroke", "--gr"), (".star", "opacity", "--star"))
LIGHT = {"night": "brightness(.68) saturate(.8) sepia(0)", "low": "brightness(1) saturate(1.15) sepia(.18)", "day": "brightness(1) saturate(1) sepia(0)"}


def start(hour):
    """The animation delay that opens the picture at an hour from 0 to 24."""
    return f"--start:-{hour / 24 * DAY_LENGTH:.2f}s"


def frames(name, steps):
    return f"@keyframes {name}{{{''.join(f'{at:g}%{{{rule}}}' for at, rule in steps)}}}"


def crossing(part, flat, is_setting):
    """Sun or moon at a part, 0 to 1, of its way over the sky. It rises left of the tree and sets right of it, so leaves never hide it for hours."""
    climb = math.sin(math.pi * part) ** .6
    x, y = 830 - 260 * (1 - part) if is_setting else 70 + 260 * part, 490 - 400 * climb
    lean = max(-1.5, min(1.5, .7 * (450 - x) / max(20, 470 - y)))
    return f"transform:translate({x:.0f}px,{y:.0f}px)", f"transform:matrix(1,0,{lean / flat:.2f},1,0,0)"


def moving_sky(palettes, flat):
    """CSS for the whole cycle. palettes maps "day", "low" and "night" to their colours."""
    rules, css = [], []
    for selector, prop, key in COLOURS:
        name = "sky-" + key[2:]
        css.append(frames(name, [(hour / 24 * 100, f"{prop}:{palettes[time][key]}") for hour, time in TIMES]))
        rules.append((selector, name, DAY_LENGTH))
    css.append(frames("sky-lit", [(hour / 24 * 100, f"filter:{LIGHT[time]}") for hour, time in TIMES]))
    css.append(frames("sky-sun", [(0, "opacity:0"), (24.99, "opacity:0"), (25, "opacity:1"), (75, "opacity:1"), (75.01, "opacity:0"), (100, "opacity:0")]))
    css.append(frames("sky-moon", [(0, "opacity:1"), (24.99, "opacity:1"), (25, "opacity:0"), (75, "opacity:0"), (75.01, "opacity:1"), (100, "opacity:1")]))
    rules += [(".lit", "sky-lit", DAY_LENGTH), (".sun", "sky-sun", DAY_LENGTH), (".moon", "sky-moon", DAY_LENGTH)]

    # Sun and moon share one path, 12 hours each. The jump from setting to rising is halfway, at 6 and 18 o'clock.
    # At 12 and 0 o'clock they slip behind the tree to the other side within seconds.
    steps = [(50 * i / 12, .5 + i / 24, True) for i in range(13)] + [(50.01 + 49.98 * i / 12, i / 24, False) for i in range(13)] + [(100, .5, True)]
    css.append(frames("sky-orb", [(at, crossing(part, flat, is_setting)[0]) for at, part, is_setting in steps]))
    css.append(frames("sky-cast", [(at, crossing(part, flat, is_setting)[1]) for at, part, is_setting in steps]))
    for name, most in (("halo", .9), ("wash", .4), ("shade", .3)):
        css.append(frames(f"sky-{name}", [(0, f"opacity:{most}"), (35, f"opacity:{most}"), (50, "opacity:0"), (65, f"opacity:{most}"), (100, f"opacity:{most}")]))
    rules += [(f".{part}", f"sky-{part}", DAY_LENGTH / 2) for part in ("orb", "cast", "halo", "wash")]
    body = "".join(f"svg:not(.live) {selector}{{animation:{name} {seconds:g}s linear var(--start) infinite}}"
                   for selector, name, seconds in rules if selector != ".sh")
    body += f"svg:not(.live) .sh{{animation:sky-sh {DAY_LENGTH}s linear var(--start) infinite,sky-shade {DAY_LENGTH / 2:g}s linear var(--start) infinite}}"
    return (f"svg{{{start(DAY_START)}}}@media(prefers-color-scheme:dark){{svg{{{start(NIGHT_START)}}}}}{body}" + "".join(css))
