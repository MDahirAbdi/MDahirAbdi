"""Build a public GitHub profile snapshot with Python 3.10+."""
import datetime as dt
import html
import json
import os
from pathlib import Path
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter

USER = os.getenv("GITHUB_REPOSITORY_OWNER", "MDahirAbdi")
OUT = Path(__file__).resolve().parents[1] / "stats.svg"
QUERY = """
query($login:String!) {
  user(login:$login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


def api(path, body=None):
    headers = {"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"],
               "Accept": "application/vnd.github+json", "User-Agent": "profile-stats"}
    data = None
    if body:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request("https://api.github.com" + path, data, headers)
    with urllib.request.urlopen(req, timeout=25) as response:
        return json.load(response)


def collect():
    result = api("/graphql", {"query": QUERY, "variables": {"login": USER}})
    if result.get("errors"):
        raise RuntimeError("Contribution calendar unavailable")
    calendar = result["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days = [d for w in calendar["weeks"] for d in w["contributionDays"]]
    if len(days) < 365:
        raise ValueError("Incomplete contribution calendar")
    repos = []
    page = 1
    while True:
        batch = api(f"/users/{USER}/repos?type=owner&per_page=100&page={page}&sort=full_name")
        repos.extend(r for r in batch if not r["private"])
        if len(batch) < 100:
            break
        page += 1
    own = [r for r in repos if not r["fork"]]
    languages = Counter()
    for repo in own:
        languages.update(api("/repos/" + repo["full_name"] + "/languages"))
    search = api(f"/search/issues?q=author:{USER}+type:pr+is:public&per_page=1")
    if search["incomplete_results"]:
        raise RuntimeError("Incomplete PR count")
    return (calendar["totalContributions"], days, len(repos),
            sum(r["stargazers_count"] for r in own), search["total_count"], languages)


def render(total, days, repos, stars, prs, languages):
    def label(x, y, value, size=19, color="#c8d9ef", anchor="start"):
        return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
                f'text-anchor="{anchor}">{html.escape(str(value))}</text>')

    counts = [day["contributionCount"] for day in days]
    streak = 0
    for count in reversed(counts if counts[-1] else counts[:-1]):
        if not count:
            break
        streak += 1
    suffix = "+" if streak == len(counts) - int(not counts[-1]) else ""
    top = languages.most_common(5)
    height = 254 + 32 * len(top)
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="560" height="{height}" '
           f'viewBox="0 0 560 {height}" font-family="Arial,sans-serif">',
           '<style>@media(prefers-reduced-motion:no-preference){circle{animation:pulse 2s infinite alternate}'
           '@keyframes pulse{to{opacity:.35}}}</style>',
           f'<rect width="560" height="{height}" rx="15" fill="#0d1729"/>',
           label(20, 32, "GitHub calendar · past year", 20),
           label(540, 32, days[-1]["date"], 19, "#77d6ff", "end")]
    for x, name, value in [(20, "Contributions", total), (168, "Public repos", repos),
                           (307, "Stars", stars), (402, "Public PRs", prs)]:
        svg += [label(x, 76, f"{value:,}", 28, "#ffffff"), label(x, 101, name)]
    svg += [label(20, 142, "Last 30 days"), label(540, 142, f"Streak · {streak}{suffix} days", 19, "#67f1cb", "end")]
    recent = counts[-30:]
    for i, count in enumerate(recent):
        h = 3 + round(45 * count / (max(recent) or 1))
        x = 20 + i * 17.5
        svg.append(f'<rect x="{x}" y="{207-h}" width="11" height="{h}" rx="2" fill="#77d6ff"/>')
    svg.append(f'<circle cx="{x+5.5}" cy="{199-h}" r="4" fill="#67f1cb"/>')
    if top:
        svg.append(label(20, 240, "Top languages by public code size"))
    for i, (name, count) in enumerate(top):
        y = 271 + 32 * i
        fraction = count / sum(languages.values())
        svg += [label(20, y, name if len(name) <= 17 else name[:16] + "…", 17),
                f'<rect x="205" y="{y-13}" width="250" height="12" rx="6" fill="#223451"/>',
                f'<rect x="205" y="{y-13}" width="{250*fraction:.2f}" height="12" rx="6" fill="#bdabff"/>',
                label(540, y, f"{fraction:.1%}", 18, anchor="end")]
    return "\n".join(svg + ["</svg>"])


def refresh():
    svg = render(*collect())
    ET.fromstring(svg)
    temp = OUT.with_suffix(".tmp")
    temp.write_text(svg, encoding="utf-8")
    temp.replace(OUT)


if __name__ == "__main__":
    refresh()
