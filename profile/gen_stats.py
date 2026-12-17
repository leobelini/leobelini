"""Gera os cards de atividade com dados reais da conta, via API GraphQL do GitHub.

- stats.svg: números da conta + barra de linguagens
- print.svg: contribuições do último ano como uma peça impressa em 3D, camada por camada

Requer GH_TOKEN (o GITHUB_TOKEN do Actions serve). Com um token pessoal (escopo `read:user`)
as contribuições privadas também entram na contagem, se isso estiver ativo nas configurações do perfil.
Só números agregados são desenhados: nenhum nome de repositório privado aparece.
"""
import json
import os
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

from theme import AMBER, BG, BORDER, CYAN, GREEN, MONO, MUTED, PANEL, SANS, TEXT, dot_grid_defs, mix, svg, text

OUT = Path(__file__).parent
USER = os.environ.get("GH_USER", "leobelini")

# Linguagens que só fazem barulho no gráfico
IGNORED_LANGS = {"Jupyter Notebook", "TeX", "HTML", "CSS", "SCSS", "Dockerfile", "Shell", "Makefile", "Batchfile",
                 "PowerShell", "Astro"}
FALLBACK_COLORS = {"TypeScript": "#3178c6", "JavaScript": "#f1e05a", "Go": "#00ADD8", "C++": "#f34b7d", "C": "#a8b9cc",
                   "Python": "#3572A5", "C#": "#178600"}


def gql(query, variables, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        res = json.load(r)
    if "errors" in res:
        raise RuntimeError(res["errors"])
    return res["data"]


Q_YEAR = """query($login:String!,$from:DateTime!,$to:DateTime!){
  user(login:$login){ createdAt
    contributionsCollection(from:$from,to:$to){
      totalCommitContributions totalPullRequestContributions
      contributionCalendar{ totalContributions weeks{ firstDay contributionDays{ date contributionCount } } }
    } } }"""

Q_REPOS = """query($login:String!,$cursor:String){
  user(login:$login){
    repositories(first:100, after:$cursor, ownerAffiliations:[OWNER], privacy:PUBLIC){
      totalCount
      pageInfo{ hasNextPage endCursor }
      nodes{ name isFork
        languages(first:15, orderBy:{field:SIZE,direction:DESC}){ edges{ size node{ name color } } } } } } }"""


def collect(token):
    now = datetime.now(timezone.utc)
    first = gql(Q_YEAR, {"login": USER, "from": (now - timedelta(days=365)).isoformat(), "to": now.isoformat()}, token)["user"]
    created = datetime.fromisoformat(first["createdAt"].replace("Z", "+00:00"))
    cal = first["contributionsCollection"]["contributionCalendar"]
    weeks = [[(d["date"], d["contributionCount"]) for d in w["contributionDays"]] for w in cal["weeks"]]

    total = commits = prs = 0
    for year in range(created.year, now.year + 1):
        c = gql(Q_YEAR, {"login": USER, "from": f"{year}-01-01T00:00:00Z", "to": f"{year}-12-31T23:59:59Z"}, token)["user"][
            "contributionsCollection"]
        total += c["contributionCalendar"]["totalContributions"]
        commits += c["totalCommitContributions"]
        prs += c["totalPullRequestContributions"]

    # linguagens: média entre os projetos próprios (cada repo pesa igual, um repo enorme não domina)
    shares, colors, repos, cursor = {}, {}, 0, None
    while True:
        r = gql(Q_REPOS, {"login": USER, "cursor": cursor}, token)["user"]["repositories"]
        repos = r["totalCount"]
        for n in r["nodes"]:
            if n["isFork"]:
                continue
            edges = [e for e in n["languages"]["edges"] if e["node"]["name"] not in IGNORED_LANGS]
            tot = sum(e["size"] for e in edges)
            for e in edges:
                name = e["node"]["name"]
                shares[name] = shares.get(name, 0) + e["size"] / tot
                colors[name] = e["node"]["color"] or FALLBACK_COLORS.get(name, "#8b949e")
        if not r["pageInfo"]["hasNextPage"]:
            break
        cursor = r["pageInfo"]["endCursor"]
    s = sum(shares.values()) or 1
    langs = sorted(([k, colors[k], v * 100 / s] for k, v in shares.items() if v * 100 / s >= 2), key=lambda x: -x[2])
    return {"year_total": cal["totalContributions"], "total": total, "commits": commits, "prs": prs,
            "repos": repos, "since": created.year, "langs": langs, "weeks": weeks}


def fmt(n):
    return f"{n:,}".replace(",", ".")


# ------------------------------------------------------------------ stats.svg
def stats_card(d):
    W, H = 900, 188
    tiles = [
        (fmt(d["year_total"]), "contribuições em 12 meses", CYAN),
        (fmt(d["total"]), f"contribuições desde {d['since']}", AMBER),
        (fmt(d["commits"]), "commits", GREEN),
        (fmt(d["repos"]), "repositórios públicos", "#c4a7ff"),
    ]
    tw, gap = 207, 8
    body = [f'<rect width="{W}" height="{H}" rx="16" fill="{BG}"/><rect width="{W}" height="{H}" rx="16" fill="url(#dots)" opacity=".6"/>',
            f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="16" fill="none" stroke="{BORDER}"/>']
    for i, (val, label, c) in enumerate(tiles):
        x = 24 + i * (tw + gap)
        body.append(
            f'<rect x="{x}" y="22" width="{tw}" height="78" rx="12" fill="{PANEL}" stroke="{c}" stroke-opacity=".4"/>'
            f'<rect x="{x}" y="22" width="4" height="78" rx="2" fill="{c}"/>'
            + text(x + 20, 64, val, 30, c, SANS, 800)
            + text(x + 20, 86, label, 11, MUTED, MONO)
        )
    # barra de linguagens
    langs = d["langs"][:6]
    tot = sum(l[2] for l in langs) or 1
    x, bar_w = 24, W - 48
    body.append(text(24, 128, "linguagens (média entre projetos públicos)", 11, MUTED, MONO))
    body.append(f'<clipPath id="lb"><rect x="24" y="136" width="{bar_w}" height="10" rx="5"/></clipPath><g clip-path="url(#lb)">')
    for name, color, pct in langs:
        w = bar_w * pct / tot
        body.append(f'<rect x="{x:.1f}" y="136" width="{w:.1f}" height="10" fill="{color}"/>')
        x += w
    body.append("</g>")
    lx = 24
    for name, color, pct in langs:
        label = f"{name} {pct * 100 / tot:.0f}%"
        body.append(f'<circle cx="{lx+5}" cy="166" r="5" fill="{color}"/>' + text(lx + 16, 170, label, 11.5, TEXT, MONO))
        lx += 16 + len(label) * 7.2 + 14
    save("stats.svg", svg(W, H, "\n".join(body), "Estatísticas do GitHub e linguagens mais usadas", dot_grid_defs()))


# ------------------------------------------------------------------ print.svg
MONTHS = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def print_card(d):
    weeks = d["weeks"]
    sums = [sum(c for _, c in w) for w in weeks]
    n = len(sums)
    W, H = 900, 270
    left, right = 36, 36
    plate_y = 214                       # mesa de impressão
    max_h = 128
    colw = (W - left - right) / n
    top = max(sums) or 1
    heights = [max(2.0, s / top * max_h) if s else 2.0 for s in sums]
    total_t = round(n * 0.045, 2)       # tempo da "impressão"

    col = AMBER
    defs = (
        dot_grid_defs()
        + f'<pattern id="layers" width="10" height="3" patternUnits="userSpaceOnUse">'
          f'<rect width="10" height="3" fill="{col}"/><rect y="2" width="10" height="1" fill="{mix(col, "#000000", .38)}"/></pattern>'
        + f'<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
          f'<stop offset="1" stop-color="#fff" stop-opacity=".22"/></linearGradient>'
        + f'<clipPath id="reveal"><rect x="0" y="0" width="{W}" height="{H}"><animate attributeName="width" from="0" to="{W}" dur="{total_t}s" begin="0s" fill="freeze" calcMode="linear"/></rect></clipPath>'
    )
    body = [
        f'<rect width="{W}" height="{H}" rx="16" fill="{BG}"/><rect width="{W}" height="{H}" rx="16" fill="url(#dots)" opacity=".6"/>',
        f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="16" fill="none" stroke="{BORDER}"/>',
        text(24, 32, f"{fmt(d['year_total'])} contribuições nos últimos 12 meses, impressas camada por camada", 12, MUTED, MONO),
        # mesa
        f'<rect x="{left-10}" y="{plate_y}" width="{W-left-right+20}" height="8" rx="4" fill="{PANEL}" stroke="{BORDER}"/>',
    ]
    bars = []
    for i, h in enumerate(heights):
        x = left + i * colw
        bars.append(f'<rect x="{x+1:.1f}" y="{plate_y-h:.1f}" width="{colw-2:.1f}" height="{h:.1f}" fill="url(#layers)"/>'
                    f'<rect x="{x+1:.1f}" y="{plate_y-h:.1f}" width="{colw-2:.1f}" height="{h:.1f}" fill="url(#fade)"/>')
    body.append('<g clip-path="url(#reveal)">' + "".join(bars) + "</g>")

    # rótulos de mês
    last_m = None
    for i, w in enumerate(weeks):
        m = int(w[0][0][5:7])
        if m != last_m:
            if last_m is not None or i == 0:
                body.append(text(left + i * colw, plate_y + 26, MONTHS[m - 1], 10.5, MUTED, MONO))
            last_m = m

    # bico da impressora seguindo o topo de cada coluna
    xs = [left + (i + 0.5) * colw for i in range(n)]
    ys = [plate_y - h - 10 for h in heights]
    vals = ";".join(f"{x:.1f} {y:.1f}" for x, y in zip(xs, ys)) + f";{W-20} {plate_y-max_h-30}"
    kt = ";".join(f"{i / n:.4f}" for i in range(n)) + ";1"
    body.append(
        f'<g><animateTransform attributeName="transform" type="translate" values="{vals}" keyTimes="{kt}" dur="{total_t}s" begin="0s" fill="freeze" calcMode="linear"/>'
        f'<path d="M-7 -14 H7 L2 0 H-2 Z" fill="{CYAN}"/><rect x="-1.5" y="-2" width="3" height="5" fill="#ff7a59"/>'
        f'<line x1="0" y1="-14" x2="0" y2="-{max_h+60}" stroke="{CYAN}" stroke-opacity=".25"/></g>'
    )
    save("print.svg", svg(W, H, "\n".join(body),
                          f"Contribuições dos últimos 12 meses como uma peça impressa em 3D: {fmt(d['year_total'])} no total, uma coluna por semana",
                          defs))


def save(name, content):
    (OUT / name).write_text(content, encoding="utf-8")
    print("ok", name)


def render(d):
    stats_card(d)
    print_card(d)


if __name__ == "__main__":
    token = os.environ["GH_TOKEN"]
    render(collect(token))
