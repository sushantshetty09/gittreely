"""Read a developer's public GitHub history and summarise it per language."""
import json
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

API = "https://api.github.com/graphql"

CREATED = "query($login:String!){user(login:$login){createdAt}}"
YEAR = """query($login:String!,$from:DateTime!,$to:DateTime!){user(login:$login){
  contributionsCollection(from:$from,to:$to){
    commitContributionsByRepository(maxRepositories:100){
      contributions(first:1,orderBy:{field:OCCURRED_AT,direction:DESC}){totalCount nodes{occurredAt}}
      repository{nameWithOwner isFork isPrivate
        languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name color}}}}}}}}"""

# Files that say how a project is set up, not what someone writes.
IGNORE = {"Dockerfile", "Makefile", "Procfile", "Batchfile", "CMake", "Mako", "Roff"}
MIN_SHARE = 0.05   # a language must be at least 5% of a repo to earn credit for its commits


def graphql(query, variables, token):
    req = urllib.request.Request(
        API,
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "github-contribution-tree"})
    with urllib.request.urlopen(req, timeout=10) as res:
        body = json.load(res)
    if body.get("errors"):
        raise SystemExit("GitHub API error: " + "; ".join(e.get("message", "?") for e in body["errors"]))
    return body["data"]


def collect(login, token, now=None, query=graphql):
    """Return the summary that the tree is drawn from."""
    now = now or datetime.now(timezone.utc)
    user = query(CREATED, {"login": login}, token)["user"]
    if not user:
        raise SystemExit(f"No GitHub user called '{login}'")
    since, langs = int(user["createdAt"][:4]), {}

    def ask(year):
        end = now.strftime("%Y-%m-%dT%H:%M:%SZ") if year == now.year else f"{year}-12-31T23:59:59Z"
        return query(YEAR, {"login": login, "from": f"{year}-01-01T00:00:00Z", "to": end}, token)

    years = range(since, now.year + 1)
    with ThreadPoolExecutor(6) as pool:            # several years at once, so older accounts load quickly
        answers = list(pool.map(ask, years))
    for year, data in zip(years, answers):
        for item in data["user"]["contributionsCollection"]["commitContributionsByRepository"]:
            add_repo(langs, item, year, now)
    return summary(login, since, langs)


def add_repo(langs, item, year, now):
    repo, done = item["repository"], item["contributions"]
    if repo["isPrivate"] or repo["isFork"] or not done["totalCount"]:
        return
    edges = [e for e in repo["languages"]["edges"] if e["node"]["name"] not in IGNORE]
    total = sum(e["size"] for e in edges)
    edges = [e for e in edges if total and e["size"] / total >= MIN_SHARE]
    total = sum(e["size"] for e in edges)
    last = datetime.fromisoformat(done["nodes"][0]["occurredAt"].replace("Z", "+00:00"))
    for e in edges:
        lang = langs.setdefault(e["node"]["name"], {
            "commits": 0.0, "first_year": year, "days_since": 10 ** 6, "repos": set(), "color": e["node"]["color"]})
        lang["commits"] += done["totalCount"] * e["size"] / total
        lang["first_year"] = min(lang["first_year"], year)
        lang["days_since"] = min(lang["days_since"], max(0, (now - last).days))
        lang["repos"].add(repo["nameWithOwner"])


def summary(login, since, langs):
    rows = [{"name": name, "commits": max(1, round(v["commits"])), "first_year": v["first_year"],
             "days_since": v["days_since"], "repos": len(v["repos"]), "color": v["color"] or "#8b949e"}
            for name, v in langs.items()]
    rows.sort(key=lambda r: (-r["commits"], r["name"]))
    return {"login": login, "since": since, "languages": rows}
