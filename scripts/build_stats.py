#!/usr/bin/env python3
"""Fetch public GitHub data and render stats.svg (self-contained, animated).
Runs daily in .github/workflows/profile.yml. Needs no secrets beyond the default GITHUB_TOKEN."""
import os, sys, json, html, datetime, urllib.request

USER = os.environ.get("GH_USER") or os.environ.get("GITHUB_REPOSITORY_OWNER") or "MDahirAbdi"
TOKEN = os.environ.get("GITHUB_TOKEN")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "stats.svg")
MONO = "'JetBrains Mono','SFMono-Regular',Consolas,'Liberation Mono',monospace"
SANS = "Inter,'Segoe UI',Helvetica,Arial,sans-serif"
COLORS = {"JavaScript": "#F1E05A", "TypeScript": "#3178C6", "PHP": "#8892BF", "Blade": "#F7523F", "CSS": "#A371F7",
          "HTML": "#E34C26", "Swift": "#F05138", "Kotlin": "#B57CFF", "Vue": "#41B883", "Python": "#3572A5",
          "Dart": "#00B4AB", "Java": "#B07219", "Shell": "#89E051", "SCSS": "#C6538C", "Dockerfile": "#384D54"}
FALLBACK = ["#58A6FF", "#7EE787", "#F2CC60", "#FF7B72", "#D2A8FF", "#79C0FF"]
E = lambda s: html.escape(str(s), quote=False)


def api(path):
    url = path if path.startswith("http") else "https://api.github.com" + path
    h = {"Accept": "application/vnd.github+json", "User-Agent": "profile-readme-builder"}
    if TOKEN:
        h["Authorization"] = "Bearer " + TOKEN
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=25) as r:
        return json.load(r)


def collect():
    user = api(f"/users/{USER}")
    repos = []
    for page in (1, 2, 3):
        chunk = api(f"/users/{USER}/repos?per_page=100&type=owner&sort=pushed&page={page}")
        repos += chunk
        if len(chunk) < 100:
            break
    own = [r for r in repos if not r["fork"]]
    stars = sum(r["stargazers_count"] for r in own)
    langs = {}
    for r in own[:40]:
        try:
            for k, v in api(r["languages_url"]).items():
                langs[k] = langs.get(k, 0) + v
        except Exception as e:  # one broken repo must not kill the run
            print("skip", r["name"], e, file=sys.stderr)
    created = datetime.datetime.strptime(user["created_at"], "%Y-%m-%dT%H:%M:%SZ")
    years = (datetime.datetime.utcnow() - created).days / 365.25
    return dict(repos=user["public_repos"], stars=stars, followers=user["followers"], years=years, langs=langs)


def render(d, note=None):
    W, H = 800, 262
    total = sum(d["langs"].values()) or 1
    top = sorted(d["langs"].items(), key=lambda kv: -kv[1])[:6]
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Live GitHub statistics: {d["repos"]} public repositories, {d["stars"]} stars, {d["followers"]} followers.">',
         f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14" fill="#0D1117" stroke="#253449"/>',
         f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14" fill="none" stroke="#58A6FF" stroke-width="1.6" stroke-linecap="round" pathLength="100" stroke-dasharray="10 90"><animate attributeName="stroke-dashoffset" from="100" to="0" dur="12s" repeatCount="indefinite"/></rect>']
    yrs = d["years"]
    items = [(d["repos"], "PUBLIC REPOS"), (d["stars"], "STARS EARNED"), (d["followers"], "FOLLOWERS"),
             ("–" if yrs is None else (f"{yrs:.0f}" if yrs >= 2 else f"{yrs:.1f}"), "YEARS ON GITHUB")]
    for i, (val, lab) in enumerate(items):
        x = 32 + (i % 2) * 170
        y = 78 + (i // 2) * 84
        o.append(f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" dur=".8s" begin="{.2+i*.15:.2f}s" fill="freeze"/>'
                 f'<animateTransform attributeName="transform" type="translate" from="0 10" to="0 0" dur=".8s" begin="{.2+i*.15:.2f}s" fill="freeze"/>'
                 f'<text x="{x}" y="{y}" font-family="{SANS}" font-size="42" font-weight="800" fill="#E6EDF3">{E(val)}</text>'
                 f'<text x="{x}" y="{y+20}" font-family="{MONO}" font-size="10.5" letter-spacing="2" fill="#58A6FF">{lab}</text></g>')
    o.append(f'<text x="400" y="42" font-family="{MONO}" font-size="11" letter-spacing="2.5" fill="#8B949E">TOP LANGUAGES · BY CODE SIZE</text>')
    if not top:
        o.append(f'<text x="400" y="90" font-family="{SANS}" font-size="14" fill="#8B949E">No language data yet. Push some code!</text>')
    for i, (name, n) in enumerate(top):
        y = 74 + i * 27
        pct = n * 100 / total
        col = COLORS.get(name, FALLBACK[i % len(FALLBACK)])
        w = max(3, 200 * pct / 100 * (100 / max(p * 100 / total for _, p in top)))  # scale so the leader fills the track
        o.append(f'<text x="400" y="{y+4}" font-family="{MONO}" font-size="13" fill="#E6EDF3">{E(name)}</text>'
                 f'<rect x="510" y="{y-6}" width="200" height="10" rx="5" fill="#161B22"/>'
                 f'<rect x="510" y="{y-6}" width="0" height="10" rx="5" fill="{col}"><animate attributeName="width" from="0" to="{w:.1f}" dur="1.1s" begin="{.4+i*.12:.2f}s" fill="freeze"/></rect>'
                 f'<text x="768" y="{y+4}" text-anchor="end" font-family="{MONO}" font-size="12" fill="#8B949E">{pct:.1f}%</text>')
    now = datetime.datetime.utcnow().strftime("%d %b %Y")
    o.append(f'<circle cx="34" cy="{H-22}" r="3.5" fill="#27C93F"><animate attributeName="opacity" values="1;.3;1" dur="2.4s" repeatCount="indefinite"/></circle>'
             f'<text x="46" y="{H-18}" font-family="{MONO}" font-size="10.5" letter-spacing="1.5" fill="#8B949E">{note or 'LIVE DATA · REFRESHED ' + now.upper() + ' UTC BY GITHUB ACTIONS'}</text></svg>')
    return "\n".join(o)


if __name__ == "__main__":
    try:
        svg = render(collect())
    except Exception as e:
        print("stats build failed:", e, file=sys.stderr)
        sys.exit(1)
    open(OUT, "w", encoding="utf-8").write(svg)
    print("wrote", os.path.normpath(OUT))
