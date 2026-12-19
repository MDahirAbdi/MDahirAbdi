"""Shared design tokens and SVG helpers. No third-party dependencies."""
import html, json, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
ICONS = json.load(open(os.path.join(HERE, "icons.json")))

BG, CARD, BORDER = "#0D1117", "#161B22", "#30363D"
BLUE, PURPLE, GREEN = "#58A6FF", "#A78BFA", "#3FB950"
TEXT, MUTED = "#F0F6FC", "#8B949E"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Inter,Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'JetBrains Mono',Menlo,Consolas,'Liberation Mono',monospace"
R = 14  # one corner radius for every card

E = lambda s: html.escape(str(s), quote=False)

# Every animation is CSS-only, runs once or slowly, and is switched off for
# people who ask for reduced motion. The un-animated state is the finished design.
BASE_CSS = """
text{font-family:%s}
.m{font-family:%s}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
""" % (SANS, MONO)


def svg(w, h, body, title, desc, css="", defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
            f'aria-labelledby="t d"><title id="t">{E(title)}</title><desc id="d">{E(desc)}</desc>'
            f'<defs>{defs}{_symbols()}</defs><style>{BASE_CSS}{css}</style>{body}</svg>')


_USED = set()


def icon(name, x, y, size, color=None):
    """Icons are defined once per file as <symbol> and reused with <use>, keeping files small."""
    if color:  # recolored variants are rare; inline them
        ic = ICONS[name]
        paths = "".join(f'<path d="{d}" fill="{color}"/>' for d, _ in ic["p"])
        return f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="0 0 {ic["vb"]} {ic["vb"]}">{paths}</svg>'
    _USED.add(name)
    return f'<use href="#ic-{name}" x="{x}" y="{y}" width="{size}" height="{size}"/>'


def _symbols():
    out = ""
    for name in sorted(_USED):
        ic = ICONS[name]
        if ic.get("stroke"):
            p = "".join(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round"/>' for d, c in ic["p"])
        else:
            p = "".join(f'<path d="{d}" fill="{c}"/>' for d, c in ic["p"])
        out += f'<symbol id="ic-{name}" viewBox="0 0 {ic["vb"]} {ic["vb"]}">{p}</symbol>'
    _USED.clear()
    return out


def wrap(text, n):
    lines, cur = [], ""
    for w in text.split():
        if cur and len(cur) + 1 + len(w) > n:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    return lines + ([cur] if cur else [])


def tw(text, size, k=0.58):
    """Conservative text-width estimate for layout (checked later in a real browser)."""
    return len(text) * size * k


def stars(w, h, n, seed, css_class="tw", keep=None):
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        x, y = rnd.uniform(6, w - 6), rnd.uniform(6, h - 6)
        if keep and not keep(x, y):
            continue
        r = rnd.choice([.6, .8, 1, 1.3])
        o = rnd.uniform(.25, .8)
        if i % 5 == 0:
            out.append(f'<circle class="{css_class}" style="animation-delay:{rnd.uniform(0, 6):.1f}s" cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#fff" opacity="{o:.2f}"/>')
        else:
            out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#fff" opacity="{o:.2f}"/>')
    return "".join(out)


TWINKLE_CSS = ".tw{animation:tw 5s ease-in-out infinite}@keyframes tw{50%{opacity:.15}}"


def star5(cx, cy, r, fill):
    import math
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * .42
        pts.append(f"{cx + rr * math.cos(a):.1f},{cy + rr * math.sin(a):.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{fill}"/>'


def card(w, h, x=0, y=0, fill=CARD, stroke=BORDER, extra=""):
    return f'<rect x="{x+.5}" y="{y+.5}" width="{w-1}" height="{h-1}" rx="{R}" fill="{fill}" stroke="{stroke}" {extra}/>'


def write(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(content)
