"""Paleta e helpers compartilhados pelos geradores de SVG do perfil.

Conceito do perfil: um editor de fluxos (nós ligados por fios), como o da plataforma de RPA
que construí, e a ponte entre o código e o mundo físico (ESP32, impressão 3D, servidor caseiro).
"""
from html import escape

BG = "#0b0f19"
PANEL = "#111827"
PANEL2 = "#162033"
BORDER = "#25304a"
TEXT = "#e5e9f2"
MUTED = "#8a94ab"

CYAN = "#61dafb"      # React / front
VIOLET = "#c4a7ff"    # back
AMBER = "#ffb454"     # filamento / hardware
GREEN = "#7ee787"     # terminal / ferramentas
PINK = "#f472b6"
ORANGE = "#fb923c"

SANS = "'Segoe UI',Inter,system-ui,-apple-system,Roboto,'Helvetica Neue',Arial,sans-serif"
MONO = "'SF Mono','JetBrains Mono',Menlo,Consolas,'Liberation Mono',monospace"


def esc(s):
    return escape(str(s), quote=True)


def svg(w, h, body, title="", defs=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">\n'
        f"<title>{esc(title)}</title>\n<defs>{defs}</defs>\n{body}\n</svg>\n"
    )


def text(x, y, s, size=14, fill=TEXT, font=SANS, weight=400, anchor="start", extra=""):
    return (
        f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
        f'fill="{fill}" text-anchor="{anchor}" {extra}>{esc(s)}</text>'
    )


def mix(hex_a, hex_b, t):
    """Mistura duas cores #rrggbb; t=0 devolve a, t=1 devolve b."""
    a = [int(hex_a[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(hex_b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


def wrap(s, n):
    """Quebra em linhas de até n caracteres, sem cortar palavras."""
    lines, cur = [], ""
    for word in s.split():
        if cur and len(cur) + 1 + len(word) > n:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    if cur:
        lines.append(cur)
    return lines


def chip(x, y, label, color=CYAN, size=11):
    """Etiqueta arredondada; devolve (svg, largura)."""
    w = int(len(label) * size * 0.62) + 18
    body = (
        f'<rect x="{x}" y="{y}" width="{w}" height="22" rx="11" fill="{color}" fill-opacity=".10" '
        f'stroke="{color}" stroke-opacity=".40"/>'
        + text(x + w / 2, y + 15, label, size, color, MONO, 600, "middle")
    )
    return body, w


def chips(x, y, labels, color=CYAN, gap=6, size=11):
    out = []
    for lab in labels:
        b, w = chip(x, y, lab, color, size)
        out.append(b)
        x += w + gap
    return "".join(out)


def dot_grid_defs():
    return (
        f'<pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse">'
        f'<circle cx="1.5" cy="1.5" r="1" fill="{BORDER}" fill-opacity=".55"/></pattern>'
    )
