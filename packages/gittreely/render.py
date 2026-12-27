"""Draw the tree as one self-contained, animated SVG. CSS only: README images cannot run scripts."""
import colorsys
import hashlib
import json
import math
import re
from html import escape

from .model import CENTRE, GROUND, at
from .sky import SUNRISE, SUNSET, moving_sky, start

W, H = 900, 580
GUST = 13   # seconds between big gusts
SHAKE = 2 * GUST   # seconds between shakes in a README picture
LOW = 1.25   # hours the sun is low for, the same as in packages/github-tree/github-tree.js

LEAVES = ("M0 0C-5.6-3.4-6.4-10.5 0-18.5C6.4-10.5 5.6-3.4 0 0Z",
          "M0 0C-4.6-2.6-7.2-8.4-.8-19.5C5-13.5 5.4-4.6 0 0Z",
          "M0 0C-6.8-2.6-6.6-9.4 .6-16.8C7-9.8 5.8-2.8 0 0Z")
HALVES = ("M0 0C6-3.4 6.4-10.5 0-18.5Q1-9 0 0Z",
          "M0 0C5.4-4.6 5-13.5-.8-19.5Q1-9 0 0Z",
          "M0 0C5.8-2.8 7-9.8 .6-16.8Q1-8 0 0Z")

FLAT = .13   # how far a shadow reaches down the grass for each unit of tree height

DAY = ("--s0:#cfe6f5;--s1:#f3f8f1;--h1:#bfd8c0;--h2:#a3c69a;--g0:#86b26d;--g1:#5f8f50;--ink:#16241c;--soft:#21382b;--gr:#5a8a49;"
       "--sh:#1f3a22;--shade:.2;--star:0;--sun:1;--beam:#fff0b8;--halo:.9;--wash:.3;--lit:none")
LOW_SUN = ("--s0:#8fa3d4;--s1:#ffd2a1;--h1:#c9a08f;--h2:#a39a6d;--g0:#90a35c;--g1:#668c50;--ink:#16241c;--soft:#21382b;--gr:#5c7a3f;"
           "--sh:#33291f;--shade:.28;--star:0;--sun:1;--beam:#ffb35c;--halo:1;--wash:.55;--lit:sepia(.18) saturate(1.15)")
NIGHT = ("--s0:#0b1424;--s1:#1d3146;--h1:#1a2f3d;--h2:#1b3532;--g0:#2c4a35;--g1:#1b3125;--ink:#eaf2ec;--soft:#a9bdb3;--gr:#35573c;"
         "--sh:#02060a;--shade:.5;--star:.8;--sun:0;--beam:#bcd2ff;--halo:.75;--wash:.42;--lit:brightness(.68) saturate(.8)")
# Without a class the picture follows the viewer's theme. at_hour() sets it from a clock, and so does github-tree.js on a web page.
THEMES = f"svg{{{DAY}}}@media(prefers-color-scheme:dark){{svg{{{NIGHT}}}}}svg.day{{{DAY}}}svg.low-sun{{{LOW_SUN}}}svg.night{{{NIGHT}}}"

CSS = """
text{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
%s
.s0{stop-color:var(--s0)}.s1{stop-color:var(--s1)}.h1{fill:var(--h1)}.h2{fill:var(--h2)}.g0{stop-color:var(--g0)}.g1{stop-color:var(--g1)}
.ink{fill:var(--ink)}.soft{fill:var(--soft)}.gr{stroke:var(--gr)}.star{opacity:var(--star)}.sun{opacity:var(--sun)}.moon{opacity:calc(1 - var(--sun))}
.beam{stop-color:var(--beam)}.halo{opacity:var(--halo)}.wash{opacity:var(--wash)}.lit{filter:var(--lit)}
.orb{transform:translate(var(--lx,118px),var(--ly,96px));transition:transform .6s ease-out}
.rise{animation:rise 3.5s cubic-bezier(.2,.7,.2,1) both}@keyframes rise{from{transform:translateY(380px)}}
.wash{animation:glow 3.5s ease-in both}@keyframes glow{from{opacity:0}}
.sh{fill:var(--sh);opacity:calc(var(--shade)*var(--high,1))}
.cast{transform-origin:%dpx %dpx;transform:matrix(1,0,calc(var(--lean,.62)/%s),1,0,0);transition:transform .6s ease-out}
.t,.b,.w{animation:var(--k) %ds cubic-bezier(.45,0,.55,1) infinite}
.t{--k:trunk;rotate:calc(var(--wind,0)*1.1deg)}.b{--k:branch;rotate:calc(var(--wind-b,0)*2.1deg)}.w{--k:twig;rotate:calc(var(--wind-w,0)*4.6deg)}
.grow:nth-child(even)>.b{rotate:calc(var(--wind-b,0)*2.7deg)}.w:nth-child(even){rotate:calc(var(--wind-w,0)*3.4deg)}
@keyframes trunk{0%%,100%%{transform:rotate(-.15deg)}14%%{transform:rotate(.35deg)}24%%{transform:rotate(.05deg)}40%%{transform:rotate(1.15deg)}50%%{transform:rotate(.7deg)}58%%{transform:rotate(1deg)}76%%{transform:rotate(-.3deg)}88%%{transform:rotate(.15deg)}}
@keyframes branch{0%%,100%%{transform:rotate(-.6deg)}14%%{transform:rotate(1.1deg)}24%%{transform:rotate(0)}40%%{transform:rotate(3deg)}50%%{transform:rotate(1.5deg)}58%%{transform:rotate(2.5deg)}76%%{transform:rotate(-1.1deg)}88%%{transform:rotate(.6deg)}}
@keyframes twig{0%%,100%%{transform:rotate(-1.6deg)}8%%{transform:rotate(1.8deg)}16%%{transform:rotate(-.8deg)}27%%{transform:rotate(2deg)}40%%{transform:rotate(7deg)}46%%{transform:rotate(3.6deg)}53%%{transform:rotate(6.4deg)}61%%{transform:rotate(2.4deg)}76%%{transform:rotate(-2.8deg)}88%%{transform:rotate(1.2deg)}}
.f{animation:flutter 2.6s ease-in-out infinite}
@keyframes flutter{0%%,100%%{transform:rotate(-7deg)}30%%{transform:rotate(8deg) scaleX(.72)}55%%{transform:rotate(-2deg) scaleX(1)}78%%{transform:rotate(11deg) scaleX(.5)}}
.grow{animation:grow 1.5s cubic-bezier(.2,.75,.25,1) both}@keyframes grow{from{transform:scale(0)}}
.fall{opacity:0;animation-timing-function:linear}.shaken .fall{animation-name:fall}
@keyframes fall{0%%{transform:translate(0,0) rotate(0);opacity:0}4%%{opacity:1}18%%{transform:translate(calc(var(--s)*46px),calc(var(--d)*.2)) rotate(70deg)}36%%{transform:translate(calc(var(--s)*8px),calc(var(--d)*.46)) rotate(-35deg)}54%%{transform:translate(calc(var(--s)*62px),calc(var(--d)*.74)) rotate(80deg)}70%%,90%%{transform:translate(calc(var(--s)*34px),var(--d)) rotate(100deg);opacity:1}100%%{transform:translate(calc(var(--s)*34px),var(--d)) rotate(100deg);opacity:0}}
.shade{animation:shade %ds cubic-bezier(.45,0,.55,1) infinite;translate:calc(var(--wind,0)*7px)}
@keyframes shade{0%%,100%%{transform:translateX(-2px)}14%%{transform:translateX(4px)}24%%{transform:none}40%%{transform:translateX(13px)}50%%{transform:translateX(7px)}58%%{transform:translateX(11px)}76%%{transform:translateX(-4px)}88%%{transform:translateX(2px)}}
svg:not(.live) :is(.t,.b,.w){animation-name:var(--k),jolt;animation-duration:%ds,%ds}.t{--j:.7deg}.b{--j:1.4deg}.w{--j:2.6deg}
@keyframes jolt{0%%,28%%,37%%,100%%{rotate:0deg}28.9%%{rotate:calc(var(--j)*2.6)}29.9%%{rotate:calc(var(--j)*-2.6)}30.9%%{rotate:calc(var(--j)*2.3)}31.9%%{rotate:calc(var(--j)*-2)}33%%{rotate:calc(var(--j)*1.5)}34.2%%{rotate:calc(var(--j)*-1)}35.6%%{rotate:calc(var(--j)*.5)}}
svg:not(.live) .fall{animation-name:fall;animation-iteration-count:infinite;animation-delay:calc(3.5s + var(--i)*.35s)!important}
svg:not(.live) :nth-child(even)>.fall{animation-name:shed;animation-duration:%ds!important;animation-delay:calc(var(--i)*.05s)!important}
@keyframes shed{0%%,18%%{transform:none;opacity:0}19%%{opacity:1}22.3%%{transform:translate(calc(var(--s)*46px),calc(var(--d)*.2)) rotate(70deg)}26.6%%{transform:translate(calc(var(--s)*8px),calc(var(--d)*.46)) rotate(-35deg)}31%%{transform:translate(calc(var(--s)*62px),calc(var(--d)*.74)) rotate(80deg)}34.8%%,39.6%%{transform:translate(calc(var(--s)*34px),var(--d)) rotate(100deg);opacity:1}42%%,100%%{transform:translate(calc(var(--s)*34px),var(--d)) rotate(100deg);opacity:0}}
@media(prefers-reduced-motion:reduce){*{animation:none!important}.fall{display:none}}
""" % (THEMES, CENTRE, GROUND + 4, FLAT, GUST, GUST, GUST, SHAKE, SHAKE)


PALETTES = {time: dict(pair.split(":", 1) for pair in colours.split(";")) for time, colours in (("day", DAY), ("low", LOW_SUN), ("night", NIGHT))}
MOVING_SKY = moving_sky(PALETTES, FLAT)

SKY_LIGHT = ('<g class="orb"><g class="rise"><circle class="halo" r="125" fill="url(#beam)"/>'
             '<g class="sun"><circle r="33" fill="#ffe08a"/><circle r="28" fill="#fff6d6"/></g>'
             '<g class="moon"><circle r="30" fill="#eef2fa"/><g fill="#c6d0e3"><circle cx="-10" cy="-8" r="7.5"/><circle cx="9" cy="-13" r="4"/>'
             '<circle cx="12" cy="6" r="6.5"/><circle cx="-6" cy="12" r="4.5"/><circle cx="-19" cy="7" r="3"/><circle cx="3" cy="-1" r="2.500"/></g></g></g></g>')


def leaf_colour(hexcol, depth, autumn, tone, light):
    """More commits give a deeper, richer leaf. After a year without any, it turns autumn brown."""
    h, l, s = colorsys.rgb_to_hls(*(int(hexcol[i:i + 2], 16) / 255 for i in (1, 3, 5)))
    grey = s < .12
    l = .68 - .26 * depth + .05 * light + .025 * tone
    s = .06 if grey else min(.78, max(s, .6) * (.88 + .2 * depth))
    rgb = colorsys.hls_to_rgb(h, l, s)
    other, k = ((.72, .43, .17), .68) if autumn else ((.36, .62, .27), .06)
    return "#" + "".join(f"{round(255 * (a * (1 - k) + b * k)):02x}" for a, b in zip(rgb, other))


def stem(pts, w0, w1):
    """A tapered limb as a filled outline."""
    left, right, n = [], [], len(pts) - 1
    for i, (x, y) in enumerate(pts):
        (ax, ay), (bx, by) = pts[max(0, i - 1)], pts[min(n, i + 1)]
        d = math.hypot(bx - ax, by - ay) or 1
        w = (w0 + (w1 - w0) * i / n) / 2
        nx, ny = -(by - ay) / d * w, (bx - ax) / d * w
        left.append((x + nx, y + ny))
        right.append((x - nx, y - ny))
    return smooth(left) + "L" + smooth(right[::-1])[1:] + "Z"


def smooth(p):
    out = f"M{p[0][0]:.1f} {p[0][1]:.1f}"
    for i in range(1, len(p) - 1):
        mx, my = (p[i][0] + p[i + 1][0]) / 2, (p[i][1] + p[i + 1][1]) / 2
        out += f"Q{p[i][0]:.1f} {p[i][1]:.1f} {mx:.1f} {my:.1f}"
    return out + f"L{p[-1][0]:.1f} {p[-1][1]:.1f}"


def fit(tree):
    """Scale about the foot of the trunk so that every tree fills the frame."""
    pts = [p for b in tree["branches"] for t in b["twigs"] for s, _ in t["stems"] for p in s] + tree["trunk"]
    up = GROUND - min(y for _, y in pts) + 16
    out = max(abs(x - CENTRE) for x, _ in pts) + 16
    return min(1.35, (GROUND - 28) / up, 385 / out)


def leaf(lf, branch, mid):
    light = max(-1, min(1, (mid[1] - lf["y"]) / 60 + (mid[0] - lf["x"]) / 140)) + (0 if lf["front"] else -1.3)
    fill = leaf_colour(branch["lang"]["color"], branch["depth"], branch["autumn"], lf["tone"], light)
    use = f'<use href="#l{lf["shape"]}"'
    if lf["flutter"] < .55:
        use += f' class="f" style="animation-delay:-{lf["flutter"] * 9:.1f}s"'
    return (f'<g transform="translate({lf["x"]:.1f} {lf["y"]:.1f})rotate({math.degrees(lf["angle"]):.0f})'
            f'scale({lf["size"]:.2f})" fill="{fill}">{use}/></g>')


def draw(tree):
    rnd, branches, k = tree["rnd"], tree["branches"], fit(tree)
    login, n, used = escape(tree["login"]), len(branches), tree["used"]
    note = ("Waiting for the first commit" if not used else
            f'{used} language{"s" if used > 1 else ""} · growing since {tree["since"]}')
    lag = lambda x: f"{(x - CENTRE) / 260 - 3:.2f}s"      # a gust reaches the left side first
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
         f'aria-label="{login}\'s contribution tree. {note}.">', f"<metadata>{escape(json.dumps(numbers(tree)))}</metadata><style>{MOVING_SKY}{CSS}</style><defs>",
         '<linearGradient id="sky" x2="0" y2="1"><stop class="s0"/><stop class="s1" offset="1"/></linearGradient>',
         '<linearGradient id="gnd" x2="0" y2="1"><stop class="g0"/><stop class="g1" offset="1"/></linearGradient>',
         '<linearGradient id="bark"><stop stop-color="#8d6a4c"/><stop offset=".45" stop-color="#6d4e37"/><stop offset="1" stop-color="#452f21"/></linearGradient>',
         '<radialGradient id="beam"><stop class="beam" stop-opacity=".75"/><stop class="beam" offset=".25" stop-opacity=".34"/><stop class="beam" offset=".6" stop-opacity=".09"/><stop class="beam" offset="1" stop-opacity="0"/></radialGradient>',
         '<linearGradient id="fade"><stop stop-color="#000"/><stop offset=".22" stop-color="#fff"/><stop offset="1" stop-color="#fff"/></linearGradient>',
         f'<mask id="edge" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}"><rect width="{W}" height="{H}" fill="url(#fade)"/></mask>',
         '<filter id="soft" x="-20%" y="-60%" width="140%" height="220%"><feGaussianBlur stdDeviation="5 2.2"/></filter>',
         f'<clipPath id="card"><rect width="{W}" height="{H}" rx="16"/></clipPath>']
    for i in range(3):
        tip = LEAVES[i].split("C")[1].split("-")[-1]
        o.append(f'<g id="l{i}"><path d="M0 4V0" stroke="#5d4a2c" stroke-width="1"/><path d="{LEAVES[i]}"/>'
                 f'<path d="{HALVES[i]}" fill="#000" opacity=".13"/>'
                 f'<path d="M0 0V-{float(tip) - 3:.1f}M0-5L-2.8-8M0-5L2.8-8M0-9L-2.4-12M0-9L2.4-12" stroke="#fff" stroke-opacity=".3" stroke-width=".7" fill="none"/></g>')
    o.append(f'</defs><g clip-path="url(#card)"><rect width="{W}" height="{H}" fill="url(#sky)"/>')
    for _ in range(38):
        o.append(f'<circle class="star" cx="{rnd.uniform(0, W):.0f}" cy="{rnd.uniform(0, 300):.0f}" r="{rnd.uniform(.5, 1.3):.1f}" fill="#fff"/>')
    o.append(SKY_LIGHT)
    o.append(f'<path class="h1" d="M0 446Q160 384 340 432T660 424T{W} 408V{H}H0Z"/><path class="h2" d="M0 470Q220 420 460 462T{W} 446V{H}H0Z"/>')
    o.append(f'<path d="M0 {GROUND - 2}Q{CENTRE} {GROUND - 22} {W} {GROUND - 2}V{H}H0Z" fill="url(#gnd)"/>')
    o += shadow(tree, k) + grass(rnd, 60, GROUND - 10, GROUND + 4)

    o.append(f'<g transform="translate({CENTRE} {GROUND})scale({k:.3f})translate({-CENTRE} {-GROUND})">')
    origin = lambda p: f"transform-origin:{p[0]:.1f}px {p[1]:.1f}px"
    o.append(f'<g class="lit"><g class="t" style="{origin(tree["trunk"][0])};animation-delay:-3s">')
    order = sorted(range(n), key=lambda i: (i % 3, i))
    for pos, i in enumerate(order):
        if pos == n // 2:
            o += trunk(tree)
        o.append(branch_svg(branches[i], .25 + i * .16, lag, origin))
    o += tags(tree, k, origin)
    o.append("</g></g></g>")
    o += falling(tree, k) + grass(rnd, 46, GROUND + 6, GROUND + 30)
    o.append('<g mask="url(#edge)"><g class="orb"><circle class="wash" r="640" fill="url(#beam)"/></g></g>')     # light falling on the tree and grass
    o.append(f'<text class="ink" x="28" y="{H - 34}" font-size="17" font-weight="700">@{login}</text>'
             f'<text class="soft" x="28" y="{H - 15}" font-size="12">{note}</text></g></svg>')
    return own_ids("\n".join(o), tree["login"])


def at_hour(svg, hour):
    """Put the sun or moon where it stands at an hour from 0 to 24. The same sums as skyAt in packages/github-tree/github-tree.js."""
    is_day = SUNRISE <= hour < SUNSET
    part = (hour - SUNRISE) / (SUNSET - SUNRISE) if is_day else (hour - SUNSET) % 24 / (24 - SUNSET + SUNRISE)
    climb = math.sin(math.pi * part) ** .6
    x = 70 + 260 * part if part < .5 else 830 - 260 * (1 - part)
    y = 415 - 325 * climb
    is_low = is_day and min(hour - SUNRISE, SUNSET - hour) < LOW
    lean = max(-1.5, min(1.5, .7 * (450 - x) / (470 - y)))
    return svg.replace("<svg ", f'<svg class="{"low-sun" if is_low else "day" if is_day else "night"}" '
                       f'style="--lx:{x:.1f}px;--ly:{y:.1f}px;--lean:{lean:.3f};--high:{.45 + .55 * climb:.2f};{start(hour)}" ', 1)


def numbers(tree):
    """The counts behind the drawing, so a web page can show the same ones."""
    return {"login": tree["login"], "since": tree["since"], "languages": [
        {**{key: b["lang"][key] for key in ("name", "commits", "color")}, "resting": b["autumn"],
         "leaf": leaf_colour(b["lang"]["color"], b["depth"], b["autumn"], 0, 0)} for b in tree["branches"] if b["lang"]["commits"]]}


def own_ids(svg, login):
    """Give ids a prefix of their own, so several trees can share one web page."""
    key = "t" + hashlib.sha256(login.lower().encode()).hexdigest()[:6]
    return re.sub(r'(id="|href="#|url\(#)', lambda m: f"{m[1]}{key}-", svg)


def branch_svg(b, delay, lag, origin):
    bark = "#5f4431"
    back, front = [], []
    for t in b["twigs"]:
        lv = t["leaves"]
        mid = (sum(l["x"] for l in lv) / len(lv), sum(l["y"] for l in lv) / len(lv)) if lv else (0, 0)
        wood = "".join(f'<path d="{stem(p, w, .6)}" fill="{bark}"/>' for p, w in t["stems"])
        inner = "".join(leaf(l, b, mid) for l in lv if not l["front"]) + wood + "".join(leaf(l, b, mid) for l in lv if l["front"])
        svg = f'<g class="w" style="{origin(t["base"])};animation-delay:{lag(t["base"][0])}">{inner}</g>'
        (front if len(front) <= len(back) else back).append(svg)
    x, y = b["pts"][0]
    wood = (f'<path d="{stem(b["pts"], b["width"], 1.4)}" fill="{bark}"/>'
            f'<path d="{smooth([(px - .2 * b["width"], py - .18 * b["width"]) for px, py in b["pts"][:-2]])}" fill="none" stroke="#a07d5c" stroke-opacity=".45" stroke-width="{b["width"] * .14:.1f}" stroke-linecap="round"/>')
    return (f'<g class="grow" style="{origin((x, y))};animation-delay:{delay:.2f}s"><g class="b" style="{origin((x, y))};'
            f'animation-delay:{lag(b["pts"][-1][0])}">{"".join(back)}{wood}{"".join(front)}</g></g>')


def trunk(tree):
    rnd, pts, w = tree["rnd"], tree["trunk"], tree["width"]
    x, y = pts[0]
    fx, fy, _ = at(pts, .2)
    fw = w * .43
    out = [f'<path d="M{x - w * 1.25:.1f} {y + 5}Q{x - w * .5:.1f} {y - 3} {fx - fw:.1f} {fy:.1f}L{fx + fw:.1f} {fy:.1f}Q{x + w * .5:.1f} {y - 3} {x + w * 1.35:.1f} {y + 6}Q{x + w * .4:.1f} {y + 1} {x + w * .1:.1f} {y + 7}Q{x - w * .5:.1f} {y + 1} {x - w * 1.25:.1f} {y + 5}Z" fill="url(#bark)"/>',
           f'<path d="{stem(pts, w, w * .3)}" fill="url(#bark)"/>']
    for _ in range(9 + int(w / 3)):                       # bark
        i = rnd.randrange(0, len(pts) - 3)
        off = rnd.uniform(-.36, .36) * w * (1 - .7 * i / len(pts))
        seg = [(px + off + rnd.uniform(-.7, .7), py) for px, py in pts[i:i + 3]]
        out.append(f'<path d="{smooth(seg)}" fill="none" stroke="{rnd.choice(("#3a2619", "#a98564"))}" stroke-opacity=".4" stroke-width="{rnd.uniform(.7, 1.6):.1f}" stroke-linecap="round"/>')
    return out


def tags(tree, k, origin):
    """A small wooden tag hangs from each branch with its language on it."""
    out, placed, size = [], [], 11 / k
    for b in sorted(tree["branches"], key=lambda b: -b["pts"][0][1]):
        name, best = escape(b["lang"]["name"]), None
        w, h = (len(b["lang"]["name"]) * 6.7 + 14) / k, 18 / k
        for t in (.78, .62, .9, .48, .99, .35):
            p = b["pts"][round(t * (len(b["pts"]) - 1))]
            for drop in (16, 30, 46, 64, 84):
                box = (p[0] - w / 2, p[1] + drop / k, p[0] + w / 2, p[1] + drop / k + h)
                if box[3] < GROUND - 14 and abs(p[0] - CENTRE) > w / 2 + tree["width"] / 2 and all(
                        box[2] + 5 < q[0] or q[2] + 5 < box[0] or box[3] + 4 < q[1] or q[3] + 4 < box[1] for q in placed):
                    best = (p, drop / k, box)
                    break
            if best:
                break
        if not best:
            p = b["pts"][-1]
            best = (p, 16 / k, (p[0] - w / 2, p[1] + 16 / k, p[0] + w / 2, p[1] + 16 / k + h))
        p, drop, box = best
        placed.append(box)
        paper, ink, edge = ("#f3e3c6", "#3b2a1b", "#8a6746") if b["lang"]["commits"] else ("#dcd8ce", "#5b564c", "#a39c8e")
        out.append(f'<g class="grow" style="{origin(p)};animation-delay:1.9s"><g class="w" style="{origin(p)};animation-delay:-{3 + len(placed) * .4:.1f}s">'
                   f'<path d="M{p[0]:.1f} {p[1]:.1f}V{box[1]:.1f}" stroke="#4b3526" stroke-width="1"/>'
                   f'<rect x="{box[0]:.1f}" y="{box[1]:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{4 / k:.1f}" fill="{paper}" stroke="{edge}"/>'
                   f'<rect x="{box[0]:.1f}" y="{box[1]:.1f}" width="{4 / k:.1f}" height="{h:.1f}" rx="{2 / k:.1f}" fill="{b["lang"]["color"]}"/>'
                   f'<text x="{p[0] + 1.5 / k:.1f}" y="{box[1] + h * .7:.1f}" font-size="{size:.1f}" text-anchor="middle" fill="{ink}">{name}</text></g></g>')
    return out


def shadow(tree, k):
    """The same tree laid on the grass, moving with the wind. The "cast" style leans it away from the light."""
    def lay(x, y):
        return CENTRE + (x - CENTRE) * k * .8, GROUND + 4 + (GROUND - y) * k * FLAT
    wood, blobs = [], []
    wood.append(stem([lay(*p) for p in tree["trunk"]], tree["width"] * k, 4))
    for b in tree["branches"]:
        wood.append(stem([lay(*p) for p in b["pts"]], b["width"] * k * .7, 1))
        for t in b["twigs"]:
            if t["leaves"]:
                x, y = lay(*t["stems"][0][0][3])
                r = 11 + 3.6 * math.sqrt(len(t["leaves"]))
                blobs.append(f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{r * 1.35 * k:.0f}" ry="{r * .34 * k:.0f}"/>')
            else:
                wood += [stem([lay(*p) for p in s], 2, .5) for s, _ in t["stems"][:1]]
    return [f'<g class="sh"><g filter="url(#soft)"><g class="shade" style="animation-delay:-3s"><g class="cast"><path d="{"".join(wood)}"/>{"".join(blobs)}</g></g></g></g>']


def grass(rnd, n, y0, y1):
    out = []
    for i in range(5):
        d = ""
        for _ in range(n // 5):
            x, y, h = rnd.uniform(0, W), rnd.uniform(y0, y1), rnd.uniform(6, 13)
            for dx in (-3, 0, 3.5):
                d += f"M{x:.0f} {y:.0f}q{dx / 3:.1f}-{h * .6:.1f} {dx + 1:.1f}-{h - abs(dx):.1f}"
        out.append(f'<path class="gr" d="{d}" fill="none" stroke-width="1.3" stroke-linecap="round" opacity=".8"/>')
    return out


def falling(tree, k):
    """Loose leaves. In a picture half fall all the time and half when it shakes. On a web page they wait for the class "shaken"."""
    rnd, out = tree["rnd"], []
    pool = [(b, l) for b in tree["branches"] for t in b["twigs"] for l in t["leaves"]]
    if not pool:
        return out
    ageing = [p for p in pool if p[0]["autumn"]]          # autumn branches shed more
    for i in range(min(26, 4 + len(pool) // 12)):
        b, l = rnd.choice(ageing if ageing and i % 3 else pool)
        x, y = CENTRE + (l["x"] - CENTRE) * k, GROUND + (l["y"] - GROUND) * k
        fill = leaf_colour(b["lang"]["color"], b["depth"], b["autumn"], 0, 0)
        out.append(f'<g transform="translate({x:.0f} {y:.0f})" fill="{fill}"><g class="fall" style="--i:{i};--d:{GROUND + rnd.uniform(4, 40) - y:.0f}px;--s:{rnd.choice((-1, 1)) * rnd.uniform(.5, 1.5):.2f};'
                   f'animation-duration:{rnd.uniform(5, 9):.1f}s;animation-delay:{i * .09:.2f}s"><use href="#l{l["shape"]}"/></g></g>')
    return out
