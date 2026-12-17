"""Gera os SVGs estáticos/animados do perfil (header em forma de fluxo, títulos, projetos, teclado de stack, rodapé).

Uso: python profile/gen_assets.py
"""
import random
from pathlib import Path

from theme import (AMBER, BG, BORDER, CYAN, GREEN, MONO, MUTED, ORANGE, PANEL, PANEL2, PINK, SANS, TEXT, VIOLET,
                   chips, dot_grid_defs, esc, mix, svg, text, wrap)

OUT = Path(__file__).parent


def save(name, content):
    (OUT / name).write_text(content, encoding="utf-8")
    print("ok", name)


# ------------------------------------------------------------------ header: o fluxo da carreira
NODES = [
    # título, período, linha 1, linha 2, cor
    ("ABAP · SAP", "2015 → 2017", "fábrica de software", "vários módulos SAP", ORANGE),
    ("C# MVC + React", "2017 → 2020", "balança USB + RPi", "biometria ao vivo", VIOLET),
    ("Plataforma RPA", "2020 → 2022", "estilo n8n, do zero", "30+ em produção", GREEN),
    ("React + NestJS", "2022 → hoje", "15+ telas do zero", "equipe de até 20", CYAN),
    ("Maker + IA", "agora", "ESP32 e impressão 3D", "servidor caseiro, IA", AMBER),
]


def header():
    W, H = 900, 316
    nw, nh, gap, x0 = 140, 96, 37.5, 30
    pos = []
    for i in range(len(NODES)):
        pos.append((x0 + i * (nw + gap), 168 if i % 2 == 0 else 198))

    body = [
        f'<rect width="{W}" height="{H}" rx="16" fill="{BG}"/>',
        f'<rect width="{W}" height="{H}" rx="16" fill="url(#dots)"/>',
        f'<rect width="{W}" height="{H}" rx="16" fill="url(#glow)"/>',
        f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="16" fill="none" stroke="{BORDER}"/>',
        text(40, 38, "// fluxo: carreira.run()", 12, MUTED, MONO),
        # status: aberto a novas experiências (pílula pulsante no canto)
        f'<rect x="{W-292}" y="18" width="262" height="28" rx="14" fill="{GREEN}" fill-opacity=".10" stroke="{GREEN}" stroke-opacity=".5"/>'
        f'<circle cx="{W-274}" cy="32" r="4.5" fill="{GREEN}"><animate attributeName="opacity" values="1;.25;1" dur="1.6s" repeatCount="indefinite"/></circle>'
        + text(W - 262, 36.5, "aberto a novas experiências", 12, GREEN, MONO, 700),
    ]
    # título com entrada suave
    body.append(
        '<g opacity="0"><animate attributeName="opacity" from="0" to="1" dur=".6s" begin=".1s" fill="freeze"/>'
        '<animateTransform attributeName="transform" type="translate" from="0 10" to="0 0" dur=".6s" begin=".1s" fill="freeze"/>'
        + text(40, 86, "Leonardo Belini", 48, TEXT, SANS, 800)
        + text(42, 114, "Frontend sênior  ·  React + TypeScript  ·  11+ anos de estrada", 15, MUTED, MONO)
        + f'<text x="42" y="140" font-family="{MONO}" font-size="14.5" font-weight="600">'
          f'<tspan fill="{CYAN}">React no navegador.</tspan> '
          f'<tspan fill="{VIOLET}">Firmware no ESP32.</tspan> '
          f'<tspan fill="{AMBER}">Filamento na mesa.</tspan></text>'
        + "</g>"
    )

    # fios (atrás dos nós)
    for i in range(len(NODES) - 1):
        (xa, ya), (xb, yb) = pos[i], pos[i + 1]
        sx, sy, ex, ey = xa + nw, ya + nh / 2, xb, yb + nh / 2
        c = NODES[i][4]
        d = f"M{sx} {sy} C{sx+20} {sy} {ex-20} {ey} {ex} {ey}"
        body.append(
            f'<path d="{d}" fill="none" stroke="{c}" stroke-opacity=".55" stroke-width="2" stroke-dasharray="4 4">'
            f'<animate attributeName="stroke-dashoffset" from="8" to="0" dur=".9s" repeatCount="indefinite"/></path>'
            f'<circle r="3.5" fill="{c}"><animateMotion dur="1.5s" begin="{i*0.4:.1f}s" repeatCount="indefinite" path="{d}"/></circle>'
        )

    # nós
    for i, ((title, period, l1, l2, c), (x, y)) in enumerate(zip(NODES, pos)):
        d = 0.35 + i * 0.18
        body.append(
            f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" dur=".4s" begin="{d:.2f}s" fill="freeze"/>'
            f'<rect x="{x}" y="{y}" width="{nw}" height="{nh}" rx="10" fill="{PANEL}" stroke="{c}" stroke-opacity=".55"/>'
            f'<path d="M{x} {y+10} a10 10 0 0 1 10 -10 h{nw-20} a10 10 0 0 1 10 10 v16 h-{nw} z" fill="{c}" fill-opacity=".14"/>'
            f'<circle cx="{x+14}" cy="{y+13}" r="4" fill="{c}"/>'
            + text(x + 25, y + 17, title, 11.5, c, MONO, 700)
            + text(x + 12, y + 46, period, 11, TEXT, MONO, 600)
            + text(x + 12, y + 64, l1, 11, MUTED)
            + text(x + 12, y + 80, l2, 11, MUTED)
            # portas de entrada e saída
            + f'<circle cx="{x}" cy="{y+nh/2}" r="4" fill="{BG}" stroke="{c}" stroke-width="1.5"/>'
            + f'<circle cx="{x+nw}" cy="{y+nh/2}" r="4" fill="{BG}" stroke="{c}" stroke-width="1.5"/>'
            + "</g>"
        )
    # "você está aqui" no último nó
    lx, ly = pos[-1]
    body.append(
        f'<g><animate attributeName="opacity" values="1;.35;1" dur="1.8s" repeatCount="indefinite"/>'
        + text(lx + nw / 2, ly + nh + 20, "▲ você está aqui", 11, AMBER, MONO, 600, "middle")
        + "</g>"
    )

    defs = (dot_grid_defs()
            + f'<radialGradient id="glow" cx="18%" cy="22%" r="60%"><stop offset="0" stop-color="{CYAN}" stop-opacity=".10"/>'
              f'<stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></radialGradient>')
    save("header.svg", svg(W, H, "\n".join(body),
                           "Leonardo Belini, dev frontend sênior: de ABAP a React, plataforma de RPA, NestJS e projetos maker", defs))


# ------------------------------------------------------------------ títulos de seção (nó + fio)
def title(slug, num, label):
    W, H = 900, 46
    pill_w = 26 + len(label) * 9.2 + 18
    body = (
        f'<rect x="1" y="7" width="{pill_w:.0f}" height="32" rx="9" fill="{PANEL}" stroke="{CYAN}" stroke-opacity=".5"/>'
        f'<circle cx="18" cy="23" r="9" fill="{CYAN}" fill-opacity=".16" stroke="{CYAN}" stroke-opacity=".7"/>'
        + text(18, 27, num, 10.5, CYAN, MONO, 700, "middle")
        + text(36, 28, label, 14, TEXT, MONO, 700)
        + f'<path d="M{pill_w+1:.0f} 23 H{W-6}" stroke="{CYAN}" stroke-opacity=".35" stroke-width="2" stroke-dasharray="4 5">'
          f'<animate attributeName="stroke-dashoffset" from="9" to="0" dur="1s" repeatCount="indefinite"/></path>'
        + f'<circle cx="{W-6}" cy="23" r="4" fill="{BG}" stroke="{CYAN}" stroke-width="1.5"/>'
    )
    save(f"title-{slug}.svg", svg(W, H, body, f"{num} / {label}"))


# ------------------------------------------------------------------ cards de projeto
def project(slug, kicker, name, desc, tags, color, status=None):
    W, H = 440, 184
    lines = wrap(desc, 54)[:4]
    body = [
        f'<defs><clipPath id="c"><rect width="{W}" height="{H}" rx="14"/></clipPath>'
        f'<linearGradient id="t" x1="0" x2="1"><stop offset="0" stop-color="{color}" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="{color}"/></linearGradient></defs>',
        f'<rect width="{W}" height="{H}" rx="14" fill="{PANEL}"/>',
        f'<rect width="{W}" height="{H}" rx="14" fill="url(#dots)" opacity=".5"/>',
        f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14" fill="none" stroke="{BORDER}"/>',
        f'<g clip-path="url(#c)"><rect x="-160" y="0" width="160" height="3" fill="url(#t)">'
        f'<animate attributeName="x" values="-160;{W};{W}" keyTimes="0;.6;1" dur="4.5s" repeatCount="indefinite"/></rect></g>',
        text(24, 34, kicker, 11.5, color, MONO, 600),
        text(24, 64, name, 21, TEXT, SANS, 800),
    ]
    for i, ln in enumerate(lines):
        body.append(text(24, 90 + i * 18, ln, 13, "#b8c0d4"))
    body.append(chips(24, H - 38, tags, color))
    if status:
        sw = len(status) * 6.6 + 30
        body.append(
            f'<rect x="{W-24-sw:.0f}" y="18" width="{sw:.0f}" height="22" rx="11" fill="{AMBER}" fill-opacity=".12" stroke="{AMBER}" stroke-opacity=".45"/>'
            f'<circle cx="{W-24-sw+13:.0f}" cy="29" r="3.5" fill="{AMBER}"><animate attributeName="opacity" values="1;.3;1" dur="1.6s" repeatCount="indefinite"/></circle>'
            + text(W - 24 - sw + 22, 33, status, 10.5, AMBER, MONO, 600)
        )
    else:
        body.append(text(W - 24, 34, "↗", 16, MUTED, MONO, 400, "end"))
    save(f"project-{slug}.svg", svg(W, H, "\n".join(body), f"{name}: {desc}", dot_grid_defs()))


PROJECTS = [
    ("virtual-list", "// front · performance", "virtual-list",
     "Benchmark com 100 mil linhas: 37 ms para pintar e 49 nós no DOM com virtualização, contra 1,6 a 3,8 s e 300 mil nós sem.",
     ["React 19", "TanStack Virtual", "Vitest", "Playwright"], CYAN, None),
    ("command-pad", "// hardware · firmware", "command-pad",
     "Macro pad físico 3×3 com ESP32-C3. Os atalhos são editados numa UI web e o firmware é gravado direto do navegador (Web Serial). Funciona como teclado BLE.",
     ["ESP32-C3", "C++", "BLE HID", "Web Serial"], AMBER, None),
    ("pulse", "// front · SaaS", "pulse",
     "Dashboard SaaS com Next.js, TypeScript e design system próprio, com tempo real e assistente de IA.",
     ["Next.js", "TypeScript", "Design system"], VIOLET, "em construção"),
    ("print-calc", "// maker · ferramenta", "3d-print-calculator",
     "Calcula o custo real de uma impressão 3D: depreciação da impressora, filamento, energia, taxa de falha e margem de lucro.",
     ["React 19", "TanStack", "Tailwind", "shadcn/ui"], GREEN, None),
    ("dlux", "// produto · D-Lux", "d-lux-simulador",
     "Simulador interativo de fotografia macro intraoral que mostra como lente e difusor mudam o resultado. Feito para a minha marca, a D-Lux.",
     ["Astro", "TypeScript", "GitHub Pages"], PINK, None),
    ("openkore", "// go · diversão", "storage-openkore-latam",
     "Programa em Go e React para controlar várias contas de Ragnarok. Nem todo projeto precisa ser sério.",
     ["Go", "React", "TypeScript"], ORANGE, None),
]


# ------------------------------------------------------------------ teclado da stack
def keyboard():
    W = 900
    KW, KH, PX, PY = 58, 50, 66, 62

    # (linha1, linha2, cor) por linha do teclado; linhas deslocadas como num teclado de verdade
    rows = [
        (0, [("React", "", CYAN), ("TypeScript", "", CYAN), ("Next.js", "", CYAN), ("Vite", "", CYAN), ("Zustand", "", CYAN),
             ("TanStack", "Query", CYAN), ("Tailwind", "", CYAN), ("Electron", "", CYAN), ("React", "Native", CYAN), ("JS", "", CYAN)]),
        (16, [("Node.js", "", VIOLET), ("NestJS", "", VIOLET), ("C#", ".NET", VIOLET), ("Go", "", VIOLET), ("Python", "", VIOLET),
              ("MongoDB", "", VIOLET), ("SQL", "Server", VIOLET), ("AWS", "", VIOLET), ("Docker", "", VIOLET)]),
        (32, [("ESP32", "C++", AMBER), ("Raspberry", "Pi", AMBER), ("Orange", "Pi", AMBER), ("Impressão", "3D", AMBER),
              ("Vitest", "", GREEN), ("E2E", "Playwright", GREEN), ("GitHub", "Actions", GREEN), ("Git", "", GREEN)]),
    ]
    x_base = (W - (10 * PX - (PX - KW))) / 2
    rng = random.Random(7)
    body, defs = [], ""
    n_keys = sum(len(r[1]) for r in rows) + 1
    order = list(range(n_keys))
    rng.shuffle(order)
    k = 0

    def key(x, y, w, l1, l2, color, idx, big=False):
        top = mix(PANEL2, color, .16)
        side = mix(BG, color, .10)
        t = (order[idx] + 0.5) / n_keys * 0.9  # momento do ciclo em que a tecla é "digitada"
        a, b, c = round(t, 3), round(t + 0.012, 3), round(t + 0.05, 3)
        legend = text(x + w / 2, y + (20 if l2 else 26), l1, 11 if len(l1) < 9 else 9.5, color, MONO, 700, "middle")
        if l2:
            legend += text(x + w / 2, y + 36, l2, 8.5, MUTED, MONO, 500, "middle")
        return (
            f'<g><animateTransform attributeName="transform" type="translate" dur="15s" repeatCount="indefinite" '
            f'values="0 0;0 0;0 4;0 0;0 0" keyTimes="0;{a};{b};{c};1"/>'
            f'<rect x="{x}" y="{y+5}" width="{w}" height="{KH}" rx="9" fill="{side}" stroke="{color}" stroke-opacity=".25"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{KH}" rx="9" fill="{top}" stroke="{color}" stroke-opacity=".45"/>'
            f'<rect x="{x+4}" y="{y+3}" width="{w-8}" height="{KH-12}" rx="6" fill="none" stroke="{color}" stroke-opacity=".12"/>'
            f"{legend}</g>"
        )

    y = 26
    for off, keys in rows:
        x = x_base + off
        for l1, l2, color in keys:
            body.append(key(round(x, 1), y, KW, l1, l2, color, k))
            x += PX
            k += 1
        y += PY
    # barra de espaço
    sw = 6 * PX - (PX - KW)
    body.append(key(round((W - sw) / 2, 1), y, sw, "clean architecture  ·  TDD  ·  SOLID", "", TEXT, k))
    H = y + KH + 36
    body.append(text(W / 2, H - 12, "cada tecla é digitada de tempos em tempos  ·  azul: front  ·  roxo: back  ·  âmbar: hardware  ·  verde: qualidade e entrega",
                     10.5, MUTED, MONO, 400, "middle"))
    full = (f'<rect width="{W}" height="{H}" rx="16" fill="{BG}"/><rect width="{W}" height="{H}" rx="16" fill="url(#dots)" opacity=".6"/>'
            f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="16" fill="none" stroke="{BORDER}"/>' + "\n".join(body))
    save("stack-keyboard.svg", svg(W, H, full,
                                   "Teclado com a stack: React, TypeScript, Next.js, Vite, Zustand, TanStack Query, Tailwind, Electron, React Native, "
                                   "Node.js, NestJS, C#, Go, Python, MongoDB, SQL Server, AWS, Docker, ESP32, Raspberry Pi, Orange Pi, "
                                   "impressão 3D, Vitest, Playwright, GitHub Actions e Git", dot_grid_defs()))


# ------------------------------------------------------------------ rodapé: fim do fluxo
def footer():
    W, H = 900, 110
    body = (
        f'<rect width="{W}" height="{H}" rx="16" fill="{BG}"/><rect width="{W}" height="{H}" rx="16" fill="url(#dots)" opacity=".6"/>'
        f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="16" fill="none" stroke="{BORDER}"/>'
        f'<path d="M0 55 H{W/2-96}" stroke="{AMBER}" stroke-opacity=".5" stroke-width="2" stroke-dasharray="4 5"><animate attributeName="stroke-dashoffset" from="9" to="0" dur="1s" repeatCount="indefinite"/></path>'
        f'<path d="M{W/2+96} 55 H{W}" stroke="{AMBER}" stroke-opacity=".5" stroke-width="2" stroke-dasharray="4 5"><animate attributeName="stroke-dashoffset" from="9" to="0" dur="1s" repeatCount="indefinite"/></path>'
        f'<rect x="{W/2-92}" y="30" width="184" height="50" rx="12" fill="{PANEL}" stroke="{AMBER}" stroke-opacity=".6"/>'
        f'<circle cx="{W/2-92}" cy="55" r="4" fill="{BG}" stroke="{AMBER}" stroke-width="1.5"/>'
        f'<circle cx="{W/2-68}" cy="55" r="5" fill="{GREEN}"><animate attributeName="opacity" values="1;.3;1" dur="1.8s" repeatCount="indefinite"/></circle>'
        + text(W / 2 - 54, 51, "fim do fluxo", 13, TEXT, MONO, 700)
        + text(W / 2 - 54, 68, "valeu pela visita", 11, MUTED, MONO)
    )
    save("footer.svg", svg(W, H, body, "Fim do fluxo. Valeu pela visita.", dot_grid_defs()))


if __name__ == "__main__":
    header()
    for slug, num, label in [("trajetoria", "01", "trajetória"), ("projetos", "02", "projetos"), ("stack", "03", "stack"),
                              ("atividade", "04", "atividade"), ("contato", "05", "contato")]:
        title(slug, num, label)
    for p in PROJECTS:
        project(*p)
    keyboard()
    footer()
