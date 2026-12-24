#!/usr/bin/env python3
"""Builds the generated parts of the profile README.

- assets/skyline-{dark,light}.svg   contribution calendar as a city skyline
- assets/scope-{dark,light}.svg     contribution calendar as an oscilloscope trace
- assets/stack-{dark,light}.svg     hand-drawn stack map
- README.md                         text between <!-- NOW:START --> and <!-- NOW:END -->

Stdlib only. Needs GITHUB_TOKEN (or GH_TOKEN) in the environment.
Only public repositories and public pull requests are ever written out.
"""
import datetime as dt
import hashlib
import json
import math
import os
import pathlib
import re
import urllib.parse
import urllib.request

USER = os.environ.get("PROFILE_USER", "sumithprabhu")
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ACCENT = "#6C63FF"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
THEMES = {
    "dark": dict(bg="#0d1117", border="#30363d", fg="#e6edf3", dim="#7d8590",
                 block="#161b22", lit="#ffd866", off="#21262d", grid="#21262d"),
    "light": dict(bg="#ffffff", border="#d0d7de", fg="#1f2328", dim="#656d76",
                  block="#eaeef2", lit="#6C63FF", off="#d0d7de", grid="#eaeef2"),
}
W = 840


def api(path, body=None):
    url = path if path.startswith("http") else "https://api.github.com" + path
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None)
    req.add_header("Authorization", "Bearer " + TOKEN)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("User-Agent", "profile-readme-build")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def calendar(year):
    q = """query($u:String!,$f:DateTime!,$t:DateTime!){user(login:$u){
      contributionsCollection(from:$f,to:$t){contributionCalendar{totalContributions
      weeks{contributionDays{date contributionCount}}}}}}"""
    now = dt.datetime.now(dt.timezone.utc)
    v = {"u": USER, "f": f"{year}-01-01T00:00:00Z", "t": now.strftime("%Y-%m-%dT%H:%M:%SZ")}
    cal = api("/graphql", {"query": q, "variables": v})["data"]["user"][
        "contributionsCollection"]["contributionCalendar"]
    weeks = [[(d["date"], d["contributionCount"]) for d in w["contributionDays"]]
             for w in cal["weeks"]]
    return cal["totalContributions"], weeks


def frame(t, h, title, sub, body):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" role="img" aria-label="{title}">
<rect x="0.5" y="0.5" width="{W - 1}" height="{h - 1}" rx="10" fill="{t['bg']}" stroke="{t['border']}"/>
<g font-family="{MONO}">
<text x="24" y="32" font-size="14" font-weight="600" fill="{t['fg']}">{title}</text>
<text x="{W - 24}" y="32" font-size="12" fill="{t['dim']}" text-anchor="end">{sub}</text>
{body}
</g></svg>
"""


def month_labels(weeks, x0, step, y, t):
    out, seen = [], None
    for i, w in enumerate(weeks):
        m = w[0][0][5:7]
        if m != seen:
            seen = m
            name = dt.date(2000, int(m), 1).strftime("%b").lower()
            out.append(f'<text x="{x0 + i * step:.0f}" y="{y}" font-size="10" fill="{t["dim"]}">{name}</text>')
    return "\n".join(out)


def skyline(total, weeks, year, t, dark):
    h, ground, x0 = 250, 205, 30
    step = (W - 2 * x0) / len(weeks)
    bw = step - 3
    sums = [sum(c for _, c in w) for w in weeks]
    top = max(sums) or 1
    parts = []
    if dark:
        for i in range(46):
            d = hashlib.md5(f"s{i}".encode()).digest()
            parts.append(f'<circle cx="{30 + d[0] / 255 * (W - 60):.0f}" cy="{48 + d[1] / 255 * 70:.0f}" r="{0.5 + d[2] / 255:.1f}" fill="{t["dim"]}" opacity="{0.3 + d[3] / 510:.2f}"/>')
    for i, (w, s) in enumerate(zip(weeks, sums)):
        bh = 10 + 135 * math.sqrt(s / top)
        x, y = x0 + i * step, ground - bh
        peak = s == top
        parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="1.5" fill="{ACCENT if peak else t["block"]}" stroke="{t["border"]}" stroke-width="0.5"><title>week of {w[0][0]}: {s}</title></rect>')
        if peak:
            parts.append(f'<line x1="{x + bw / 2:.1f}" y1="{y:.1f}" x2="{x + bw / 2:.1f}" y2="{y - 14:.1f}" stroke="{ACCENT}"/><circle cx="{x + bw / 2:.1f}" cy="{y - 15:.1f}" r="2" fill="#ff5f56"/>')
        rows = int((bh - 6) // 7)
        for r in range(rows):
            for c in range(2):
                bit = hashlib.md5(f"{w[0][0]}{r}{c}".encode()).digest()[0]
                on = bit < 60 + 150 * (s / top) ** 0.5
                fill = ("#ffffff" if peak else t["lit"]) if on else t["off"]
                parts.append(f'<rect x="{x + 2 + c * (bw - 4) / 2:.1f}" y="{y + 5 + r * 7:.1f}" width="{(bw - 7) / 2:.1f}" height="3.5" fill="{fill}" opacity="{0.9 if on else 0.6}"/>')
    parts.append(f'<line x1="20" y1="{ground}" x2="{W - 20}" y2="{ground}" stroke="{t["border"]}"/>')
    parts.append(month_labels(weeks, x0, step, ground + 18, t))
    sub = f"{total:,} contributions · tallest week {top}"
    return frame(t, h, f"{USER} / {year} skyline", sub, "\n".join(parts))


def scope(total, weeks, year, t, dark):
    h, base, x0, amp = 230, 190, 30, 130
    days = [d for w in weeks for d in w]
    top = max(c for _, c in days) or 1
    step = (W - 2 * x0) / max(len(days) - 1, 1)
    parts = []
    for i in range(6):
        y = base - amp * i / 5
        parts.append(f'<line x1="{x0}" y1="{y:.0f}" x2="{W - x0}" y2="{y:.0f}" stroke="{t["grid"]}" stroke-dasharray="2 4"/>')
    for i in range(0, 14):
        x = x0 + (W - 2 * x0) * i / 13
        parts.append(f'<line x1="{x:.0f}" y1="{base - amp}" x2="{x:.0f}" y2="{base}" stroke="{t["grid"]}" stroke-dasharray="2 4"/>')
    pts = " ".join(f"{x0 + i * step:.1f},{base - amp * math.sqrt(c / top):.1f}" for i, (_, c) in enumerate(days))
    if dark:
        parts.append(f'<polyline points="{pts}" fill="none" stroke="{ACCENT}" stroke-width="5" opacity="0.25" stroke-linejoin="round"/>')
    parts.append(f'<polyline points="{pts}" fill="none" stroke="{ACCENT}" stroke-width="1.4" stroke-linejoin="round"/>')
    wstep = (W - 2 * x0) / len(weeks)
    parts.append(month_labels(weeks, x0, wstep, base + 18, t))
    active = sum(1 for _, c in days if c)
    parts.append(f'<text x="{x0}" y="56" font-size="10" fill="{t["dim"]}">CH1 contributions/day · sqrt scale · peak {top}</text>')
    sub = f"{total:,} contributions · {active}/{len(days)} days active"
    return frame(t, h, f"{USER} / {year} signal", sub, "\n".join(parts))


STACK = [
    ("frontend", ["React", "Angular", "Next.js", "TypeScript", "Redux", "NgRx", "RxJS", "Sass"]),
    ("backend", ["Node.js", "NestJS", "Express", "Java", "Spring Boot", "Python", "FastAPI", "Django"]),
    ("data", ["PostgreSQL", "MongoDB", "MySQL", "Cosmos DB", "Redis", "Elasticsearch", "Kafka", "GraphQL"]),
    ("ai", ["RAG", "LangGraph", "LangChain", "MCP servers", "Vector DBs", "Semantic search"]),
    ("infra", ["AWS", "Docker", "Kubernetes", "Linux", "GitHub Actions", "GitLab CI", "Cypress", "Jest"]),
    ("web3", ["Solidity", "Foundry", "Hardhat", "ethers.js", "OpenZeppelin"]),
]


def stack(t):
    cw, ph, x_start, x_max = 7.3, 24, 150, W - 24
    y, parts = 62, []
    for group, items in STACK:
        parts.append(f'<text x="24" y="{y + 16}" font-size="12" fill="{ACCENT}" font-weight="600">{group}/</text>')
        x = x_start
        for it in items:
            pw = len(it) * cw + 20
            if x + pw > x_max:
                x, y = x_start, y + ph + 8
            parts.append(f'<rect x="{x:.1f}" y="{y}" width="{pw:.1f}" height="{ph}" rx="6" fill="{t["block"]}" stroke="{t["border"]}"/><text x="{x + pw / 2:.1f}" y="{y + 16}" font-size="12" fill="{t["fg"]}" text-anchor="middle">{it}</text>')
            x += pw + 8
        parts.append(f'<line x1="24" y1="{y + ph + 9}" x2="{W - 24}" y2="{y + ph + 9}" stroke="{t["grid"]}"/>')
        y += ph + 18
    n = sum(len(i) for _, i in STACK)
    return frame(t, y + 2, "$ tree ~/stack", f"{len(STACK)} directories, {n} files", "\n".join(parts))


def now_block():
    repos = api(f"/users/{USER}/repos?type=owner&sort=pushed&per_page=30")
    repos = [r for r in repos if not r["private"] and not r["fork"] and r["name"] != USER][:5]
    lines = ["| repo | language | last push |", "| --- | --- | --- |"]
    for r in repos:
        lines.append(f"| [{r['name']}]({r['html_url']}) | {r['language'] or 'n/a'} | {r['pushed_at'][:10]} |")
    out = ["**Recently pushed**", "", *lines, ""]
    if repos:
        try:
            c = api(f"/repos/{USER}/{repos[0]['name']}/commits?per_page=1")[0]
            msg = c["commit"]["message"].splitlines()[0][:90].replace("|", "/")
            out += [f"**Last commit** in `{repos[0]['name']}`: [`{msg}`]({c['html_url']})", ""]
        except Exception:
            pass
    q = urllib.parse.quote(f"author:{USER} is:pr is:merged is:public")
    prs = api(f"/search/issues?q={q}&sort=updated&order=desc&per_page=3").get("items", [])
    if prs:
        out.append("**Latest merged PRs**")
        out.append("")
        for p in prs:
            repo = p["repository_url"].split("/repos/")[1]
            out.append(f"- [{p['title'][:80]}]({p['html_url']}) in `{repo}`")
        out.append("")
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    out.append(f"<sub>generated {stamp} by <code>scripts/build.py</code></sub>")
    return "\n".join(out)


def main():
    year = dt.datetime.now(dt.timezone.utc).year
    ASSETS.mkdir(exist_ok=True)
    total, weeks = calendar(year)
    for name, t in THEMES.items():
        dark = name == "dark"
        (ASSETS / f"skyline-{name}.svg").write_text(skyline(total, weeks, year, t, dark))
        (ASSETS / f"scope-{name}.svg").write_text(scope(total, weeks, year, t, dark))
        (ASSETS / f"stack-{name}.svg").write_text(stack(t))
    readme = ROOT / "README.md"
    text = readme.read_text()
    block = f"<!-- NOW:START -->\n{now_block()}\n<!-- NOW:END -->"
    new = re.sub(r"<!-- NOW:START -->.*?<!-- NOW:END -->", lambda _: block, text, flags=re.S)
    if new != text:
        readme.write_text(new)
    print(f"ok: {total} contributions, {len(weeks)} weeks")


if __name__ == "__main__":
    main()
