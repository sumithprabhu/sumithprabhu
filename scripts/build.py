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


def metro(t):
    h, mid = 292, 164
    parts = [head(t, W, "stack / metro map", "every line ends in production")]
    for i, (name, stops) in enumerate(METRO):
        y, c = 80 + i * 42, CAT[i]
        parts.append(f'<path d="M62,{mid} C112,{mid} 112,{y} 162,{y} L678,{y} C728,{y} 728,{mid} 778,{mid}" fill="none" stroke="{c}" stroke-width="4" stroke-linecap="round"/>')
        parts.append(f'<rect x="150" y="{y - 10}" width="76" height="20" rx="10" fill="{t["bg"]}" stroke="{c}" stroke-width="1.5"/><text x="188" y="{y + 4}" font-size="11" font-weight="600" fill="{t["fg"]}" text-anchor="middle">{name}</text>')
        for j, s in enumerate(stops):
            x = 290 + j * (370 / (len(stops) - 1))
            parts.append(f'<circle cx="{x:.0f}" cy="{y}" r="5" fill="{t["bg"]}" stroke="{c}" stroke-width="2.5"/><text x="{x:.0f}" y="{y - 11}" font-size="11" fill="{t["fg"]}" text-anchor="middle">{s}</text>')
    for x, lab in ((62, "idea"), (778, "prod")):
        parts.append(f'<circle cx="{x}" cy="{mid}" r="24" fill="{t["bg"]}" stroke="{t["fg"]}" stroke-width="2.5"/><text x="{x}" y="{mid + 4}" font-size="12" font-weight="600" fill="{t["fg"]}" text-anchor="middle">{lab}</text>')
    return svg(t, W, h, "\n".join(parts), "stack as a metro map")


def hero(t):
    h = 210
    p = []
    for gx in range(40, W, 28):
        for gy in range(28, h - 10, 28):
            p.append(f'<circle cx="{gx}" cy="{gy}" r="0.9" fill="{t["border"]}"/>')
    p.append(f'<text x="40" y="84" font-family="{SANS}" font-size="40" font-weight="700" fill="{t["fg"]}">Sumith Prabhu</text>')
    p.append(f'<text x="42" y="116" font-family="{SANS}" font-size="17" fill="{t["dim"]}">Full stack engineer. I build things that scale and stay up.</text>')
    line = "$ now shipping: RAG, LangGraph agents, MCP servers"
    p.append(f'<text x="42" y="162" font-size="13" fill="{ACCENT}">{line}</text>')
    p.append(f'<rect x="{42 + len(line) * 7.85 + 4:.0f}" y="150" width="8" height="15" fill="{ACCENT}"><animate attributeName="opacity" values="1;1;0;0" dur="1.1s" repeatCount="indefinite"/></rect>')
    nodes = {"ui": (560, 105), "api": (640, 105), "db": (720, 50), "ai": (720, 105), "web3": (720, 160), "prod": (800, 105)}
    for a, b in (("ui", "api"), ("api", "db"), ("api", "ai"), ("api", "web3"), ("db", "prod"), ("ai", "prod"), ("web3", "prod")):
        p.append(f'<line x1="{nodes[a][0]}" y1="{nodes[a][1]}" x2="{nodes[b][0]}" y2="{nodes[b][1]}" stroke="{t["border"]}" stroke-width="1.5"/>')
    for k, route in enumerate(("db", "ai", "web3")):
        pts = [nodes["ui"], nodes["api"], nodes[route], nodes["prod"]]
        d = "M" + " L".join(f"{x},{y}" for x, y in pts)
        p.append(f'<circle r="3.5" fill="{CAT[k * 2]}"><animateMotion dur="3.6s" begin="{k * 1.2}s" repeatCount="indefinite" path="{d}"/></circle>')
    for name, (x, y) in nodes.items():
        edge = ACCENT if name == "prod" else t["border"]
        p.append(f'<circle cx="{x}" cy="{y}" r="19" fill="{t["block"]}" stroke="{edge}" stroke-width="1.5"/><text x="{x}" y="{y + 4}" font-size="10.5" fill="{t["fg"]}" text-anchor="middle">{name}</text>')
    return svg(t, W, h, "\n".join(p), "Sumith Prabhu, full stack engineer")


def boarding(t):
    h = 200
    p = [f'<path d="M0.5,10.5 a10,10 0 0 1 10,-10 h{W - 21} a10,10 0 0 1 10,10 v27 h-{W - 1} z" fill="{ACCENT}"/>',
         f'<text x="24" y="25" font-size="12" font-weight="700" fill="#ffffff" letter-spacing="2">BOARDING PASS</text>',
         f'<text x="{W - 24}" y="25" font-size="12" fill="#ffffff" text-anchor="end" letter-spacing="1">FLIGHT SP 2026</text>',
         f'<line x1="630" y1="38" x2="630" y2="{h}" stroke="{t["border"]}" stroke-dasharray="4 5"/>']

    def field(x, y, k, v, size=15):
        return (f'<text x="{x}" y="{y}" font-size="9.5" fill="{t["dim"]}" letter-spacing="1">{k}</text>'
                f'<text x="{x}" y="{y + size + 5}" font-size="{size}" font-weight="600" fill="{t["fg"]}">{v}</text>')
    p.append(field(24, 62, "PASSENGER", "SUMITH PRABHU"))
    p.append(field(250, 62, "CLASS", "FULL STACK"))
    p.append(field(430, 62, "BASE", "PUNE, IN"))
    p.append(field(24, 118, "FROM", "IDEA", 34))
    p.append(field(250, 118, "TO", "PROD", 34))
    p.append(f'<path d="M138,146 h84 m-10,-6 l10,6 l-10,6" fill="none" stroke="{ACCENT}" stroke-width="2"/>')
    p.append(field(430, 118, "CARRY ON", "React · Node · LangGraph", 12))
    p.append(field(430, 156, "FLYING SINCE", "2021", 12))
    p.append(field(654, 62, "SEAT", "localhost:3000", 13))
    x = 654
    for i in range(46):
        wd = 1 + hashlib.md5(f"b{i}".encode()).digest()[0] % 3
        if i % 2 == 0:
            p.append(f'<rect x="{x}" y="112" width="{wd}" height="58" fill="{t["fg"]}"/>')
        x += wd + 1
        if x > W - 26:
            break
    p.append(f'<text x="654" y="186" font-size="9" fill="{t["dim"]}" letter-spacing="1">NO LAYOVERS IN STAGING</text>')
    return svg(t, W, h, "\n".join(p), "boarding pass: from idea to prod")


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


def rhythm(t, weeks):
    w, h, base = 410, 190, 150
    names = ["sun", "mon", "tue", "wed", "thu", "fri", "sat"]
    tot, cnt = [0] * 7, [0] * 7
    for wk in weeks:
        for d, c in wk:
            i = (dt.date.fromisoformat(d).weekday() + 1) % 7
            tot[i] += c
            cnt[i] += 1
    avg = [tot[i] / cnt[i] if cnt[i] else 0 for i in range(7)]
    order = [1, 2, 3, 4, 5, 6, 0]
    top = max(avg) or 1
    p = [head(t, w, "weekly rhythm", "avg per day")]
    for k, i in enumerate(order):
        bh = 92 * avg[i] / top
        x = 32 + k * 51
        hot = avg[i] == top
        p.append(f'<rect x="{x}" y="{base - bh:.1f}" width="36" height="{bh:.1f}" rx="4" fill="{ACCENT if hot else t["off"]}"/>')
        p.append(f'<text x="{x + 18}" y="{base - bh - 6:.1f}" font-size="10" fill="{t["fg"] if hot else t["dim"]}" text-anchor="middle">{avg[i]:.1f}</text>')
        p.append(f'<text x="{x + 18}" y="{base + 17}" font-size="11" fill="{t["fg"] if hot else t["dim"]}" text-anchor="middle">{names[i]}</text>')
    return svg(t, w, h, "\n".join(p), "contributions by weekday")


def languages(t, repos, year):
    w, h = 410, 190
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
    p = [head(t, w, "languages", f"public repos, {year}")]
    p.append(f'<clipPath id="bar"><rect x="24" y="54" width="{w - 48}" height="14" rx="7"/></clipPath><g clip-path="url(#bar)">')
    x = 24.0
    for i, (lang, b) in enumerate(rows):
        bw = (w - 48) * b / allb
        p.append(f'<rect x="{x:.1f}" y="54" width="{bw + 0.5:.1f}" height="14" fill="{colors[i]}"/>')
        x += bw
    p.append("</g>")
    for i, (lang, b) in enumerate(rows):
        cx, cy = 24 + (i % 2) * 186, 100 + (i // 2) * 28
        p.append(f'<circle cx="{cx + 5}" cy="{cy - 4}" r="5" fill="{colors[i]}"/><text x="{cx + 18}" y="{cy}" font-size="12" fill="{t["fg"]}">{lang}</text><text x="{cx + 166}" y="{cy}" font-size="12" fill="{t["dim"]}" text-anchor="end">{100 * b / allb:.1f}%</text>')
    return svg(t, w, h, "\n".join(p), "language mix")


LINKS = [("web", "sumith.fun"), ("x", "@SumithPrabhu_"), ("linkedin", "sumith-prabhu"), ("telegram", "sumithprabhu")]


def link_button(t, key, text):
    kw = len(key) * 7.3 + 20
    w = int(kw + len(text) * 7.3 + 24)
    body = (f'<path d="M10.5,0.5 h{kw - 10:.1f} v33 h-{kw - 10:.1f} a10,10 0 0 1 -10,-10 v-13 a10,10 0 0 1 10,-10 z" fill="{ACCENT}"/>'
            f'<text x="{kw / 2 + 1:.1f}" y="22" font-size="12" font-weight="700" fill="#ffffff" text-anchor="middle">{key}</text>'
            f'<text x="{kw + 11:.1f}" y="22" font-size="12" fill="{t["fg"]}">{text}</text>')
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
            "stack": stack(t), "metro": metro(t), "hero": hero(t), "boarding": boarding(t),
            "tiles": tiles(t, total, weeks, year, new_repos),
            "rhythm": rhythm(t, weeks), "languages": languages(t, repos, year),
        }
        for key, text in LINKS:
            out[f"link-{key}"] = link_button(t, key, text)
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
