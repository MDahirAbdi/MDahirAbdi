#!/usr/bin/env python3
"""Fetch live public GitHub data and render stats + activity SVGs.

Usage:   python3 scripts/build_stats.py [--out dist]
Env:     GITHUB_TOKEN (provided by Actions) or PROFILE_TOKEN (optional, see SETUP.md)
         GH_USER (defaults to the repository owner)

Guarantees: nothing is written unless EVERY request succeeded and the data passed
validation, so the previously published files are never replaced by partial data.
Numbers are only ever taken from the API, never typed in.
"""
import argparse, datetime as dt, json, math, os, sys, time, urllib.error, urllib.request
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import *

USER = os.environ.get("GH_USER") or os.environ.get("GITHUB_REPOSITORY_OWNER") or "MDahirAbdi"
TOKEN = os.environ.get("PROFILE_TOKEN") or os.environ.get("GITHUB_TOKEN")
# Markup/style/template languages are excluded from "most-used languages" because they
# otherwise dominate the ranking by file size and say little about what is being built.
EXCLUDE = {"HTML", "CSS", "SCSS", "Sass", "Less", "Blade", "Dockerfile", "Makefile", "Shell"}
FALLBACK = [BLUE, GREEN, "#F2CC60", "#FF7B72", PURPLE, "#79C0FF"]

QUERY = """
query($login:String!, $after:String) {
  user(login:$login) {
    login
    pullRequests { totalCount }
    contributionsCollection { contributionCalendar { totalContributions weeks { firstDay contributionDays { date contributionCount } } } }
    repositories(ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false, first: 100, after: $after, orderBy:{field:PUSHED_AT, direction:DESC}) {
      totalCount
      pageInfo { hasNextPage endCursor }
      nodes { stargazerCount languages(first: 20, orderBy:{field:SIZE, direction:DESC}) { edges { size node { name color } } } }
    }
  }
}"""


def gql(variables):
    if not TOKEN:
        raise RuntimeError("No GITHUB_TOKEN / PROFILE_TOKEN in the environment")
    body = json.dumps({"query": QUERY, "variables": variables}).encode()
    last = None
    for attempt in range(4):
        try:
            req = urllib.request.Request("https://api.github.com/graphql", data=body, headers={
                "Authorization": "Bearer " + TOKEN, "User-Agent": "profile-readme-builder", "Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=30) as r:
                out = json.load(r)
            if out.get("errors"):
                raise RuntimeError("GraphQL errors: " + json.dumps(out["errors"])[:400])
            if not out.get("data") or not out["data"].get("user"):
                raise RuntimeError("GraphQL returned no user data")
            return out["data"]["user"]
        except (urllib.error.URLError, TimeoutError, RuntimeError) as e:
            last = e
            if isinstance(e, urllib.error.HTTPError) and e.code in (401, 403, 404):
                break  # retrying will not help
            time.sleep(2 ** attempt * 2)
    raise RuntimeError(f"GitHub API request failed: {last}")


def collect():
    after, repos, first = None, [], None
    while True:
        u = gql({"login": USER, "after": after})
        first = first or u
        rs = u["repositories"]
        repos += rs["nodes"]
        if not rs["pageInfo"]["hasNextPage"]:
            break
        after = rs["pageInfo"]["endCursor"]
    cal = first["contributionsCollection"]["contributionCalendar"]
    days = sorted((d["date"], d["contributionCount"]) for w in cal["weeks"] for d in w["contributionDays"])
    weeks = [(w["firstDay"], sum(d["contributionCount"] for d in w["contributionDays"])) for w in cal["weeks"]]
    langs = {}
    for r in repos:
        for e in r["languages"]["edges"]:
            n = e["node"]["name"]
            if n in EXCLUDE:
                continue
            c = langs.setdefault(n, [0, e["node"]["color"]])
            c[0] += e["size"]
    return {"login": first["login"], "repos": first["repositories"]["totalCount"], "stars": sum(r["stargazerCount"] for r in repos),
            "prs": first["pullRequests"]["totalCount"], "total": cal["totalContributions"], "days": days, "weeks": weeks,
            "langs": {k: v for k, v in langs.items()}, "repo_nodes": len(repos)}


def streaks(days):
    cur = best = run = 0
    for _, c in days:
        run = run + 1 if c > 0 else 0
        best = max(best, run)
    seq = days[:]
    if seq and seq[-1][1] == 0:  # today may not have activity yet; do not break the streak
        seq = seq[:-1]
    for _, c in reversed(seq):
        if c > 0: cur += 1
        else: break
    return cur, best


def validate(d):
    problems = []
    if len(d["days"]) < 300: problems.append("contribution calendar is incomplete")
    if d["repo_nodes"] != d["repos"]: problems.append("repository pagination mismatch")
    if sum(c for _, c in d["days"]) != d["total"]: problems.append("calendar total does not match the day counts")
    if problems:
        raise RuntimeError("Validation failed: " + "; ".join(problems))


# ------------------------------------------------------------------ rendering
def fmt(n): return f"{n:,}"


def metrics(d):
    cur, best = streaks(d["days"])
    return [(fmt(d["total"]), "Contributions", "last 12 months"), (fmt(d["repos"]), "Public repositories", ""), (fmt(d["stars"]), "Stars earned", ""),
            (fmt(d["prs"]), "Pull requests", ""), (fmt(cur), "Current streak", "days"), (fmt(best), "Longest streak", "days, last 12 months")]


def top_langs(d):
    tot = sum(v[0] for v in d["langs"].values()) or 1
    return [(k, v[0] * 100 / tot, v[1]) for k, v in sorted(d["langs"].items(), key=lambda kv: -kv[1][0])[:6]], tot


def stats_svg(d, mobile=False):
    M, langs = metrics(d), top_langs(d)[0]
    W = 400 if mobile else 840
    now = dt.datetime.now(dt.timezone.utc).strftime("%d %b %Y")
    css = (".bar{transform-box:fill-box;transform-origin:left;animation:gr 1.1s cubic-bezier(.2,.8,.2,1) both}@keyframes gr{from{transform:scaleX(0)}}" + TWINKLE_CSS)
    b = []
    if mobile:
        for i, (v, lab, sub) in enumerate(M):
            x, y = 24 + (i % 2) * 188, 64 + (i // 2) * 84
            b.append(f'<text x="{x}" y="{y}" font-size="34" font-weight="800" fill="{TEXT}">{v}</text><text x="{x}" y="{y+22}" font-size="13.5" font-weight="600" fill="{BLUE}">{lab}</text>'
                     + (f'<text x="{x}" y="{y+39}" font-size="12" fill="{MUTED}">{sub}</text>' if sub else ""))
        ly = 64 + 3 * 84 + 6
        b.append(f'<line x1="24" x2="{W-24}" y1="{ly-24}" y2="{ly-24}" stroke="{BORDER}"/>')
    else:
        for i, (v, lab, sub) in enumerate(M):
            x, y = 40 + (i % 3) * 156, 88 + (i // 3) * 100
            b.append(f'<text x="{x}" y="{y}" font-size="38" font-weight="800" fill="{TEXT}">{v}</text><text x="{x}" y="{y+24}" font-size="13.5" font-weight="600" fill="{BLUE}">{lab}</text>'
                     + (f'<text x="{x}" y="{y+41}" font-size="12" fill="{MUTED}">{sub}</text>' if sub else ""))
        b.append(f'<line x1="500" x2="500" y1="36" y2="236" stroke="{BORDER}"/>')
    lx, bx, bw = (24, 124, 190) if mobile else (528, 640, 108)
    right = W - 24 if mobile else 800
    top = ly if mobile else 56
    b.append(f'<text x="{lx}" y="{top}" font-size="15" font-weight="700" fill="{TEXT}">Most-used languages</text>')
    for i, (name, pct, col) in enumerate(langs):
        y = top + 32 + i * 30
        c = col or FALLBACK[i % 6]
        w = max(4, bw * pct / langs[0][1])
        b.append(f'<text x="{lx}" y="{y+4}" font-size="13.5" fill="#C9D1D9">{E(name)}</text><rect x="{bx}" y="{y-5}" width="{bw}" height="9" rx="4.5" fill="{BG}"/>'
                 f'<rect class="bar" style="animation-delay:{.2+i*.1:.1f}s" x="{bx}" y="{y-5}" width="{w:.0f}" height="9" rx="4.5" fill="{c}"/>'
                 f'<text x="{right}" y="{y+4}" text-anchor="end" font-size="13" fill="{MUTED}">{pct:.1f}%</text>')
    note = wrap("Languages by code size, public repositories only; markup, styles and templates excluded.", 52 if mobile else 100)
    ny = top + 32 + 6 * 30 + 6 if mobile else 268
    H = ny + 22 * len(note) + 24 - (6 if mobile else 8)
    for i, l in enumerate(note):
        b.append(f'<text x="{24 if mobile else 40}" y="{ny+i*17}" font-size="12" fill="{MUTED}">{l}</text>')
    b.append(f'<circle class="tw" cx="{W-24-135}" cy="{H-20}" r="3.5" fill="{GREEN}"/><text x="{W-24}" y="{H-16}" text-anchor="end" font-size="12" fill="{MUTED}">Updated {now}</text>' if not mobile else
             f'<circle class="tw" cx="26" cy="{ny+17*len(note)+8}" r="3.5" fill="{GREEN}"/><text x="38" y="{ny+17*len(note)+12}" font-size="12" fill="{MUTED}">Updated {now} (UTC)</text>')
    if mobile: H += 14
    body = card(W, H) + f'<rect x="24" y="0" width="56" height="2" fill="{BLUE}"/>' + "".join(b)
    desc = "GitHub statistics for " + d["login"] + ": " + "; ".join(f"{v} {l.lower()}" for v, l, _ in M) + ". Top languages: " + ", ".join(f"{n} {p:.1f}%" for n, p, _ in langs) + "."
    return svg(W, H, body, "GitHub statistics", desc, css)


def activity_svg(d, mobile=False):
    wk = d["weeks"]
    W, H = (400, 210) if mobile else (840, 230)
    px0, px1 = 28, W - 28
    base, amp = H - 62, (62 if mobile else 100)
    mx = max(c for _, c in wk) or 1
    p75 = sorted(c for _, c in wk)[int(len(wk) * .75)]
    pts = [(px0 + (px1 - px0) * i / (len(wk) - 1), base - amp * (c / mx) ** .8, c, day) for i, (day, c) in enumerate(wk)]
    css = TWINKLE_CSS + ".ln{stroke-dasharray:1;animation:dr 3.2s ease-out both}@keyframes dr{from{stroke-dashoffset:1}}"
    defs = f'<linearGradient id="ln" x1="0" x2="1"><stop offset="0" stop-color="{BLUE}"/><stop offset="1" stop-color="{PURPLE}"/></linearGradient><clipPath id="c"><rect width="{W}" height="{H}" rx="{R}"/></clipPath>'
    b = [f'<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="{BG}"/>' + stars(W, H, 40, 3, keep=lambda x, y: y < base - amp - 4 or x < 0) + '</g>', f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="{R}" fill="none" stroke="{BORDER}"/>',
         f'<text x="24" y="34" font-size="15" font-weight="700" fill="{TEXT}">Weekly activity</text><text x="{24 if mobile else 150}" y="{52 if mobile else 34}" font-size="12.5" fill="{MUTED}">One star per week, last 12 months. Higher and brighter means busier.</text>' if not mobile else
         f'<text x="24" y="34" font-size="15" font-weight="700" fill="{TEXT}">Weekly activity</text><text x="24" y="53" font-size="12.5" fill="{MUTED}">One star per week, last 12 months.</text>',
         f'<line x1="{px0}" x2="{px1}" y1="{base+14}" y2="{base+14}" stroke="{BORDER}" stroke-dasharray="2 5"/>',
         f'<polyline class="ln" pathLength="1" points="{" ".join(f"{x:.1f},{y:.1f}" for x,y,_,_ in pts)}" fill="none" stroke="url(#ln)" stroke-width="1.2" stroke-opacity=".7" stroke-linejoin="round"/>']
    best = max(pts, key=lambda p: p[2])
    for i, (x, y, c, day) in enumerate(pts):
        if c == 0:
            b.append(f'<circle cx="{x:.1f}" cy="{base+14}" r="1.3" fill="{MUTED}" opacity=".6"/>'); continue
        r = 1.8 + 3.2 * (c / mx) ** .6 if not mobile else 1.5 + 2.4 * (c / mx) ** .6
        hot = c >= p75
        b.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r*2.4:.1f}" fill="{BLUE}" opacity="{.05+.12*c/mx:.2f}"/>'
                 f'<circle {'class="tw" ' if hot else ""}style="animation-delay:-{(i*.37)%5:.1f}s" cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{"#fff" if hot else "#8CC2FF"}"/>')
    bx, by = best[0], best[1]
    b.append(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="11" fill="none" stroke="{PURPLE}" stroke-opacity=".8"/>')
    tx = min(max(bx, 110), W - 110)
    b.append(f'<text x="{tx:.0f}" y="{by-18:.0f}" text-anchor="middle" font-size="12.5" font-weight="600" fill="#C9D1D9">Busiest week: {fmt(best[2])}</text>')
    last_m, last_x = None, -99
    for x, y, c, day in pts:
        m = day[5:7]
        if m != last_m and x - last_x > (36 if mobile else 40):
            name = dt.date.fromisoformat(day).strftime("%b")
            b.append(f'<text x="{x:.0f}" y="{H-22}" text-anchor="middle" font-size="12" fill="{MUTED}">{name}</text>')
            last_x = x
        last_m = m
    desc = f"Weekly contributions over the last 12 months, {fmt(d['total'])} in total. Busiest week had {fmt(best[2])}."
    return svg(W, H, "".join(b), "Weekly activity constellation", desc, css, defs)


def build(d, out):
    files = {"stats.svg": stats_svg(d), "stats-mobile.svg": stats_svg(d, True), "activity.svg": activity_svg(d), "activity-mobile.svg": activity_svg(d, True)}
    for n, s_ in files.items():
        ET.fromstring(s_)  # must be well-formed XML, or it would not load as an image
    os.makedirs(out, exist_ok=True)
    tmp = {}
    for n, s in files.items():
        p = os.path.join(out, n + ".tmp"); open(p, "w", encoding="utf-8").write(s); tmp[n] = p
    for n, p in tmp.items():  # only reached when all four rendered
        os.replace(p, os.path.join(out, n))
    print("wrote", ", ".join(files), "to", out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="dist")
    ap.add_argument("--fixture", help="LAYOUT TESTING ONLY: render from a JSON file instead of the API")
    a = ap.parse_args()
    try:
        if a.fixture:
            if os.environ.get("GITHUB_ACTIONS"):
                raise RuntimeError("--fixture is forbidden in GitHub Actions: statistics must come from the API")
            data = json.load(open(a.fixture)); data["days"] = [tuple(x) for x in data["days"]]; data["weeks"] = [tuple(x) for x in data["weeks"]]
            data["langs"] = {k: list(v) for k, v in data["langs"].items()}
        else:
            data = collect()
        validate(data)
        build(data, a.out)
    except Exception as e:
        print("stats build failed, keeping the previous files:", e, file=sys.stderr)
        sys.exit(1)
