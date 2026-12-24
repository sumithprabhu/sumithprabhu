#!/usr/bin/env python3
"""Builds the generated parts of the profile README.

Writes SVGs into assets/ (each in a dark and a light variant) and fills the
<!-- NOW:START --> and <!-- NOWC:START --> blocks in README.md.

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
CAT = ["#6C63FF", "#f59e0b", "#10b981", "#ec4899", "#06b6d4"]
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
SANS = "-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif"
THEMES = {
    "dark": dict(bg="#0d1117", border="#30363d", fg="#e6edf3", dim="#7d8590",
                 block="#161b22", lit="#ffd866", off="#21262d", grid="#21262d"),
    "light": dict(bg="#ffffff", border="#d0d7de", fg="#1f2328", dim="#656d76",
                  block="#f6f8fa", lit="#6C63FF", off="#d0d7de", grid="#eaeef2"),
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


def public_repos():
    repos = api(f"/users/{USER}/repos?type=owner&sort=pushed&per_page=100")
    return [r for r in repos if not r["private"] and not r["fork"] and r["name"] != USER]


def svg(t, w, h, body, label, panel=True):
    bg = f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="{t["bg"]}" stroke="{t["border"]}"/>' if panel else ""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{label}">
{bg}
<g font-family="{MONO}">
{body}
</g></svg>
"""


def head(t, w, title, sub=""):
    return (f'<text x="24" y="32" font-size="14" font-weight="600" fill="{t["fg"]}">{title}</text>'
            f'<text x="{w - 24}" y="32" font-size="12" fill="{t["dim"]}" text-anchor="end">{sub}</text>')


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
    parts = [head(t, W, f"{USER} / {year} skyline", f"{total:,} contributions · tallest week {top}")]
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
            parts.append(f'<line x1="{x + bw / 2:.1f}" y1="{y:.1f}" x2="{x + bw / 2:.1f}" y2="{y - 14:.1f}" stroke="{ACCENT}"/><circle cx="{x + bw / 2:.1f}" cy="{y - 15:.1f}" r="2" fill="#ff5f56"><animate attributeName="opacity" values="1;0.2;1" dur="2s" repeatCount="indefinite"/></circle>')
        for r in range(int((bh - 6) // 7)):
            for c in range(2):
                bit = hashlib.md5(f"{w[0][0]}{r}{c}".encode()).digest()[0]
                on = bit < 60 + 150 * (s / top) ** 0.5
                fill = ("#ffffff" if peak else t["lit"]) if on else t["off"]
                parts.append(f'<rect x="{x + 2 + c * (bw - 4) / 2:.1f}" y="{y + 5 + r * 7:.1f}" width="{(bw - 7) / 2:.1f}" height="3.5" fill="{fill}" opacity="{0.9 if on else 0.6}"/>')
    parts.append(f'<line x1="20" y1="{ground}" x2="{W - 20}" y2="{ground}" stroke="{t["border"]}"/>')
    parts.append(month_labels(weeks, x0, step, ground + 18, t))
    return svg(t, W, h, "\n".join(parts), "contribution skyline")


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
    parts.insert(0, head(t, W, "$ tree ~/stack", f"{len(STACK)} directories, {n} files"))
    return svg(t, W, y + 2, "\n".join(parts), "stack map")


METRO = [
    ("frontend", ["React", "Angular", "Next.js", "TypeScript"]),
    ("backend", ["Node.js", "Spring Boot", "FastAPI", "NestJS"]),
    ("data", ["PostgreSQL", "MongoDB", "Redis", "Kafka"]),
    ("ai", ["RAG", "LangGraph", "MCP servers", "Vector DBs"]),
    ("web3", ["Solidity", "Foundry", "Hardhat", "ethers.js"]),
]



def metro(t, hub):
    h, mid = 280, 158
    n = sum(len(x) for _, x in METRO)
    parts = [head(t, W, "stack / metro map", f"{len(METRO)} lines, {n} stations")]
    for i, (name, stops) in enumerate(METRO):
        y, c = 74 + i * 42, CAT[i]
        if hub:
            d, px, x0, x1 = f"M62,{mid} C112,{mid} 112,{y} 162,{y} L796,{y}", 150, 300, 760
        else:
            d, px, x0, x1 = f"M70,{y} L796,{y}", 30, 200, 760
        parts.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="4" stroke-linecap="round"/>')
        parts.append(f'<rect x="792" y="{y - 8}" width="5" height="16" rx="2" fill="{c}"/>')
        parts.append(f'<rect x="{px}" y="{y - 10}" width="76" height="20" rx="10" fill="{t["bg"]}" stroke="{c}" stroke-width="1.5"/><text x="{px + 38}" y="{y + 4}" font-size="11" font-weight="600" fill="{t["fg"]}" text-anchor="middle">{name}</text>')
        for j, s in enumerate(stops):
            x = x0 + j * ((x1 - x0) / (len(stops) - 1))
            parts.append(f'<circle cx="{x:.0f}" cy="{y}" r="5" fill="{t["bg"]}" stroke="{c}" stroke-width="2.5"/><text x="{x:.0f}" y="{y - 11}" font-size="11" fill="{t["fg"]}" text-anchor="middle">{s}</text>')
    if hub:
        parts.append(f'<circle cx="62" cy="{mid}" r="26" fill="{t["bg"]}" stroke="{t["fg"]}" stroke-width="2.5"/><text x="62" y="{mid + 4}" font-size="11" font-weight="600" fill="{t["fg"]}" text-anchor="middle">sumith</text>')
    return svg(t, W, h, "\n".join(parts), "stack as a metro map")



HERO = {
    "a": ("Full stack engineer. I build things that scale and stay up.",
          ["$ now shipping: RAG, LangGraph agents, MCP servers",
           "$ stack: React, Angular, Node.js, Java, Python",
           "$ ask me about: scalable architecture, clean APIs"]),
    "b": ("I take products from first commit to production.",
          ["> frontend, backend and the AI layer in between",
           "> currently building agents with LangGraph and MCP",
           "> based in Pune, shipping everywhere"]),
}


def hero(t, variant):
    h = 210
    tagline, lines = HERO[variant]
    p = []
    for gx in range(40, W, 28):
        for gy in range(28, h - 10, 28):
            p.append(f'<circle cx="{gx}" cy="{gy}" r="0.9" fill="{t["border"]}"/>')
    p.append(f'<text x="40" y="84" font-family="{SANS}" font-size="40" font-weight="700" fill="{t["fg"]}">Sumith Prabhu</text>')
    p.append(f'<text x="42" y="116" font-family="{SANS}" font-size="17" fill="{t["dim"]}">{tagline}</text>')
    dur = 3.5 * len(lines)
    for i, line in enumerate(lines):
        on = 1 / len(lines)
        p.append(f'<g opacity="{1 if i == 0 else 0}"><animate attributeName="opacity" values="1;1;0;0" keyTimes="0;{on - 0.03:.3f};{on:.3f};1" dur="{dur}s" begin="{i * 3.5}s" repeatCount="indefinite"/>'
                 f'<text x="42" y="162" font-size="13" fill="{ACCENT}">{line}</text>'
                 f'<rect x="{42 + len(line) * 7.85 + 4:.0f}" y="150" width="8" height="15" fill="{ACCENT}"><animate attributeName="opacity" values="1;1;0;0" dur="1.1s" repeatCount="indefinite"/></rect></g>')
    nodes = {"ui": (560, 105), "api": (640, 105), "db": (720, 50), "ai": (720, 105), "queue": (720, 160), "prod": (800, 105)}
    for a, b in (("ui", "api"), ("api", "db"), ("api", "ai"), ("api", "queue"), ("db", "prod"), ("ai", "prod"), ("queue", "prod")):
        p.append(f'<line x1="{nodes[a][0]}" y1="{nodes[a][1]}" x2="{nodes[b][0]}" y2="{nodes[b][1]}" stroke="{t["border"]}" stroke-width="1.5"/>')
    for k, route in enumerate(("db", "ai", "queue")):
        pts = [nodes["ui"], nodes["api"], nodes[route], nodes["prod"]]
        d = "M" + " L".join(f"{x},{y}" for x, y in pts)
        p.append(f'<circle r="3.5" fill="{CAT[k * 2]}"><animateMotion dur="3.6s" begin="{k * 1.2}s" repeatCount="indefinite" path="{d}"/></circle>')
    for name, (x, y) in nodes.items():
        edge = ACCENT if name == "prod" else t["border"]
        p.append(f'<circle cx="{x}" cy="{y}" r="19" fill="{t["block"]}" stroke="{edge}" stroke-width="1.5"/><text x="{x}" y="{y + 4}" font-size="10.5" fill="{t["fg"]}" text-anchor="middle">{name}</text>')
    return svg(t, W, h, "\n".join(p), "Sumith Prabhu, full stack engineer")




def streak(days):
    best = cur = 0
    for _, c in days:
        cur = cur + 1 if c else 0
        best = max(best, cur)
    return best


def tiles(t, total, weeks, year, new_repos):
    days = [d for w in weeks for d in w]
    active = sum(1 for _, c in days if c)
    data = [(f"{total:,}", f"contributions in {year}"), (f"{active}/{len(days)}", "days with a commit"),
            (f"{streak(days)} days", "longest streak"), (str(new_repos), f"new public repos, {year}")]
    p, tw = [], (W - 3 * 12) / 4
    for i, (big, small) in enumerate(data):
        x = i * (tw + 12)
        p.append(f'<rect x="{x + 0.5:.1f}" y="0.5" width="{tw - 1:.1f}" height="87" rx="10" fill="{t["bg"]}" stroke="{t["border"]}"/>')
        p.append(f'<rect x="{x + 18:.1f}" y="20" width="3" height="26" rx="1.5" fill="{CAT[i]}"/>')
        p.append(f'<text x="{x + 30:.1f}" y="43" font-family="{SANS}" font-size="26" font-weight="700" fill="{t["fg"]}">{big}</text>')
        p.append(f'<text x="{x + 18:.1f}" y="68" font-size="11" fill="{t["dim"]}">{small}</text>')
    return svg(t, W, 88, "\n".join(p), "year in numbers", panel=False)





def languages(t, repos, year):
    w, h = W, 112
    totals = {}
    for r in repos:
        if r["pushed_at"][:4] != str(year):
            continue
        try:
            for lang, b in api(f"/repos/{USER}/{r['name']}/languages").items():
                totals[lang] = totals.get(lang, 0) + b
        except Exception:
            pass
    ranked = sorted(totals.items(), key=lambda kv: -kv[1])
    top, rest = ranked[:5], sum(b for _, b in ranked[5:])
    rows = top + ([("other", rest)] if rest else [])
    allb = sum(b for _, b in rows) or 1
    colors = CAT + [t["dim"]]
    p = [head(t, w, "languages", f"public repos pushed in {year}")]
    p.append(f'<clipPath id="bar"><rect x="24" y="52" width="{w - 48}" height="14" rx="7"/></clipPath><g clip-path="url(#bar)">')
    x = 24.0
    for i, (lang, b) in enumerate(rows):
        bw = (w - 48) * b / allb
        p.append(f'<rect x="{x:.1f}" y="52" width="{bw + 0.5:.1f}" height="14" fill="{colors[i]}"/>')
        x += bw
    p.append("</g>")
    cell = (w - 48) / len(rows)
    for i, (lang, b) in enumerate(rows):
        cx = 24 + i * cell
        p.append(f'<circle cx="{cx + 5:.1f}" cy="87" r="5" fill="{colors[i]}"/><text x="{cx + 16:.1f}" y="91" font-size="11.5" fill="{t["fg"]}">{lang[:10]} <tspan fill="{t["dim"]}">{100 * b / allb:.0f}%</tspan></text>')
    return svg(t, w, h, "\n".join(p), "language mix")


LINKS = [("web", "sumith.fun"), ("x", "@SumithPrabhu_"), ("linkedin", "sumith-prabhu"), ("telegram", "sumithprabhu")]


GHOST = {"web": "sumith.fun", "x": "x / twitter"}


def link_button(t, key, text):
    kw = len(key) * 7.3 + 20
    w = int(kw + len(text) * 7.3 + 24)
    body = (f'<path d="M10.5,0.5 h{kw - 10:.1f} v33 h-{kw - 10:.1f} a10,10 0 0 1 -10,-10 v-13 a10,10 0 0 1 10,-10 z" fill="{ACCENT}"/>'
            f'<text x="{kw / 2 + 1:.1f}" y="22" font-size="12" font-weight="700" fill="#ffffff" text-anchor="middle">{key}</text>'
            f'<text x="{kw + 11:.1f}" y="22" font-size="12" fill="{t["fg"]}">{text}</text>')
    return svg(t, w, 34, body, f"{key}: {text}")


def ghost_button(t, key, text):
    w = int(len(text) * 7.3 + 46)
    body = (f'<text x="15" y="22" font-size="12" fill="{t["fg"]}">{text}</text>'
            f'<path d="M{w - 24},22 l9,-9 m-7,0 h7 v7" fill="none" stroke="{ACCENT}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>')
    return svg(t, w, 34, body, f"{key}: {text}")


def now_block(repos, compact):
    out = []
    if not compact:
        out += ["**Recently pushed**", "", "| repo | language | last push |", "| --- | --- | --- |"]
        for r in repos[:5]:
            out.append(f"| [{r['name']}]({r['html_url']}) | {r['language'] or 'n/a'} | {r['pushed_at'][:10]} |")
        out.append("")
    if repos:
        try:
            c = api(f"/repos/{USER}/{repos[0]['name']}/commits?per_page=1")[0]
            msg = c["commit"]["message"].splitlines()[0][:90].replace("|", "/")
            out += [f"**Last commit** in [{repos[0]['name']}]({repos[0]['html_url']}): [`{msg}`]({c['html_url']})", ""]
        except Exception:
            pass
    q = urllib.parse.quote(f"author:{USER} is:pr is:merged is:public")
    prs = api(f"/search/issues?q={q}&sort=updated&order=desc&per_page=3").get("items", [])
    if prs:
        out += ["**Latest merged PRs**", ""]
        for pr in prs:
            repo = pr["repository_url"].split("/repos/")[1]
            out.append(f"- [{pr['title'][:80]}]({pr['html_url']}) in `{repo}`")
        out.append("")
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    out.append(f"<sub>refreshed {stamp} by a GitHub Action</sub>")
    return "\n".join(out)


def fill(text, tag, block):
    pat = rf"<!-- {tag}:START -->.*?<!-- {tag}:END -->"
    return re.sub(pat, lambda _: f"<!-- {tag}:START -->\n{block}\n<!-- {tag}:END -->", text, flags=re.S)


def main():
    year = dt.datetime.now(dt.timezone.utc).year
    ASSETS.mkdir(exist_ok=True)
    total, weeks = calendar(year)
    repos = public_repos()
    new_repos = sum(1 for r in repos if r["created_at"][:4] == str(year))
    for name, t in THEMES.items():
        out = {
            "skyline": skyline(total, weeks, year, t, name == "dark"),
            "stack": stack(t), "metro-hub": metro(t, True), "metro-plain": metro(t, False),
            "hero-a": hero(t, "a"), "hero-b": hero(t, "b"),
            "tiles": tiles(t, total, weeks, year, new_repos),
            "languages": languages(t, repos, year),
        }
        for key, text in LINKS:
            out[f"link-{key}"] = link_button(t, key, text)
            out[f"ghost-{key}"] = ghost_button(t, key, GHOST.get(key, key))
        for k, v in out.items():
            (ASSETS / f"{k}-{name}.svg").write_text(v)
    readme = ROOT / "README.md"
    text = readme.read_text()
    new = fill(fill(text, "NOW", now_block(repos, False)), "NOWC", now_block(repos, True))
    if new != text:
        readme.write_text(new)
    print(f"ok: {total} contributions, {len(weeks)} weeks, {len(repos)} public repos")


if __name__ == "__main__":
    main()
