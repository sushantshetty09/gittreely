"""Turn a summary into the shape of a tree: trunk, one branch per language, leaves."""
import hashlib
import math
import random

GROUND, CENTRE = 486, 450
MAX_BRANCHES, MAX_LEAVES = 10, 700


# Every tree shows at least this many languages. The ones a person hasn't used stay bare.
MIN_BRANCHES = 8
COMMON = [("JavaScript", "#f1e05a"), ("Python", "#3572A5"), ("TypeScript", "#3178c6"), ("Java", "#b07219"),
          ("C++", "#f34b7d"), ("C#", "#178600"), ("Go", "#00ADD8"), ("PHP", "#4F5D95")]


def depth(commits):
    """0.0 for a first commit, rising to 1.0 at about 500. Deeper means a darker, richer leaf."""
    return min(1.0, math.log(max(1, commits)) / math.log(500))


def leaf_count(commits, days):
    if not commits:
        return 0
    return max(3, round(min(7 * commits ** 0.6, 200) * (0.45 if days > 365 else 1)))


def choose(languages):
    """The person's own languages, then common ones they haven't used, as bare branches."""
    used = sorted((l for l in languages if l["commits"] > 0), key=lambda l: -l["commits"])[:MAX_BRANCHES]
    names = {l["name"] for l in used}
    spare = [{"name": n, "commits": 0, "first_year": 0, "days_since": 0, "repos": 0, "color": c}
             for n, c in COMMON if n not in names][:max(0, MIN_BRANCHES - len(used))]
    return spare, sorted(used, key=lambda l: (l["first_year"], -l["commits"]))   # oldest language lowest


def limb(rnd, x, y, angle, length, bend, steps=7):
    """A curved stem. Angle is measured from straight up; stems curve back towards the light."""
    pts = [(x, y)]
    for _ in range(steps):
        angle += -angle * bend / steps + rnd.uniform(-.09, .09)
        x += math.sin(angle) * length / steps
        y -= math.cos(angle) * length / steps
        pts.append((x, y))
    return pts, angle


def at(pts, t):
    i = min(int(t * (len(pts) - 1)), len(pts) - 2)
    f = t * (len(pts) - 1) - i
    (x0, y0), (x1, y1) = pts[i], pts[i + 1]
    return x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, math.atan2(x1 - x0, y0 - y1)


def build(data, this_year):
    rnd = random.Random(int(hashlib.sha256(data["login"].lower().encode()).hexdigest()[:12], 16))
    spare, used = choose(data["languages"])
    langs = spare + used                           # bare branches sit low, as on a real tree
    age = max(1, this_year - data["since"] + 1)
    n, top = len(langs), math.log(2 + max(l["commits"] for l in langs))

    height = 104 + 6 * min(age, 12) + 5 * n
    width = 15 + 2.1 * min(age, 14)
    trunk, _ = limb(rnd, CENTRE, GROUND, rnd.uniform(-.06, .06), height, 1.2, 9)

    counts = [leaf_count(l["commits"], l["days_since"]) for l in langs]
    scale = min(1, MAX_LEAVES / max(1, sum(counts)))
    side, branches = rnd.choice((-1, 1)), []
    room = [.55 if i < len(spare) else 1 for i in range(1, n)]     # leafy branches get more of the trunk
    for i, lang in enumerate(langs):
        rise = sum(room[:i]) / sum(room)
        t = .36 + .64 * rise
        x, y, _ = at(trunk, min(t, .999))
        angle = side * (1.35 - .95 * rise) * rnd.uniform(.9, 1.1)
        size = .62 + .38 * math.log(1 + lang["commits"]) / top if lang["commits"] else .52
        length = (225 - 45 * rise) * size
        thick = max(3.2, width * (.52 - .16 * t) * (.6 + .4 * size))
        if t == 1.0:
            thick = width * .34                    # the newest language carries on from the trunk
        pts, _ = limb(rnd, x, y, angle, length, .36)
        branches.append({"lang": lang, "pts": pts, "width": thick, "side": side,
                         "depth": depth(lang["commits"]), "autumn": lang["days_since"] > 365,
                         "twigs": twigs(rnd, pts, length, thick, lang, round(counts[i] * scale))})
        side = -side
    return {"login": data["login"], "since": data["since"], "used": len(used), "trunk": trunk, "width": width,
            "branches": branches, "rnd": rnd}


def twigs(rnd, pts, length, thick, lang, leaves):
    out, m = [], 7 + min(lang["repos"], 7)
    for j in range(m):
        t = .26 + .74 * (j + 1) / m
        x, y, heading = at(pts, min(t, .999))
        s = 1 if j % 2 else -1
        turn = rnd.uniform(-.2, .2) if j == m - 1 else s * rnd.uniform(.5, 1.05)
        size = length * rnd.uniform(.32, .46) * (1.2 - .5 * t)
        w = max(1.1, thick * (1 - .75 * t) * .55)
        main, _ = limb(rnd, x, y, heading + turn, size, .35, 5)
        stems = [(main, w)]
        for k in range(rnd.choice((2, 3))):
            sx, sy, sh = at(main, rnd.uniform(.3, .85))
            sub, _ = limb(rnd, sx, sy, sh + (1 if k % 2 else -1) * rnd.uniform(.5, .95),
                          size * rnd.uniform(.35, .55), .2, 3)
            stems.append((sub, max(.8, w * .5)))
        out.append({"base": (x, y), "stems": stems, "leaves": []})
    for _ in range(leaves):
        twig = rnd.choice(out)
        stem = rnd.choice(twig["stems"])[0]
        x, y, heading = at(stem, 1 - rnd.random() ** 1.5 * .8 - .001)
        twig["leaves"].append({"x": x, "y": y, "angle": heading + rnd.choice((-1, 1)) * rnd.uniform(.25, 1.35),
                               "size": rnd.uniform(.8, 1.3), "shape": rnd.randrange(3),
                               "front": rnd.random() < .6, "tone": rnd.uniform(-1, 1), "flutter": rnd.random()})
    return out
