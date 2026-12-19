"""Hero, link buttons, terminal and footer."""
import math
from svgkit import *

NODES = [("nextjs", "Next.js"), ("typescript", "TypeScript"), ("laravel", "Laravel"), ("nest", "NestJS"),
         ("expo", "Expo"), ("swift", "Swift"), ("kotlin", "Kotlin"), ("react", "React")]
HERO_CSS = TWINKLE_CSS + """
.fl{animation:fl 7s ease-in-out infinite}@keyframes fl{50%{transform:translateY(-3px)}}
.pu{transform-box:fill-box;transform-origin:center;animation:pu 4.5s ease-out infinite}
@keyframes pu{0%{transform:scale(.7);opacity:.7}100%{transform:scale(2.2);opacity:0}}
.fw{stroke-dasharray:2 7;animation:fw 4s linear infinite}@keyframes fw{to{stroke-dashoffset:-18}}
.sh{animation:sh 11s ease-in infinite;opacity:0}@keyframes sh{0%{transform:translate(0,0);opacity:0}4%{opacity:.9}14%{transform:translate(-170px,70px);opacity:0}100%{opacity:0}}
.dot{animation:tw 2.4s ease-in-out infinite}
"""


def hero(mobile=False):
    W, H = (400, 614) if mobile else (840, 340)
    cx, cy, rx, ry = (200, 472, 135, 90) if mobile else (655, 172, 150, 120)
    defs = (f'<radialGradient id="n1" cx="{cx}" cy="{cy}" r="{250 if not mobile else 190}" gradientUnits="userSpaceOnUse">'
            f'<stop offset="0" stop-color="{BLUE}" stop-opacity=".34"/><stop offset=".55" stop-color="#2F4FA8" stop-opacity=".14"/><stop offset="1" stop-color="{BG}" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="n2" cx="{cx+(90 if not mobile else 100)}" cy="{cy-(110 if not mobile else 120)}" r="170" gradientUnits="userSpaceOnUse">'
            f'<stop offset="0" stop-color="{PURPLE}" stop-opacity=".26"/><stop offset="1" stop-color="{BG}" stop-opacity="0"/></radialGradient>'
            f'<linearGradient id="nm" x1="0" x2="1"><stop offset="0" stop-color="{TEXT}"/><stop offset="1" stop-color="#8CC2FF"/></linearGradient>'
            f'<linearGradient id="ul" x1="0" x2="1"><stop offset="0" stop-color="{BLUE}"/><stop offset="1" stop-color="{PURPLE}"/></linearGradient>'
            f'<clipPath id="cp"><rect width="{W}" height="{H}" rx="{R}"/></clipPath>')
    b = [f'<g clip-path="url(#cp)"><rect width="{W}" height="{H}" fill="{BG}"/><rect width="{W}" height="{H}" fill="url(#n1)"/><rect width="{W}" height="{H}" fill="url(#n2)"/>']
    keep = (lambda x, y: not (x < 480 and y < 330)) if not mobile else (lambda x, y: y > 300 or x > 300)
    b.append(stars(W, H, 110 if not mobile else 70, 7, keep=keep))
    b.append(f'<line class="sh" x1="{W-150}" y1="30" x2="{W-120}" y2="42" stroke="#fff" stroke-linecap="round" stroke-width="1.4" opacity="0"/>')
    # constellation geometry
    pts = []
    for i, (ic, lab) in enumerate(NODES):
        a = -math.pi / 2 + i * math.pi / 4
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a), ic, lab))
    ring = " ".join(f"{p[0]:.0f},{p[1]:.0f}" for p in pts + [pts[0]])
    b.append(f'<polyline points="{ring}" fill="none" stroke="{BLUE}" stroke-opacity=".28" stroke-width="1"/>')
    for p in pts:
        b.append(f'<line class="fw" x1="{cx}" y1="{cy}" x2="{p[0]:.0f}" y2="{p[1]:.0f}" stroke="{PURPLE}" stroke-opacity=".5" stroke-width="1"/>')
    # Somali star
    b.append(f'<circle cx="{cx}" cy="{cy}" r="34" fill="{BLUE}" opacity=".16"/><circle class="pu" cx="{cx}" cy="{cy}" r="22" fill="none" stroke="{BLUE}" stroke-width="1.5"/>')
    b.append(f'<circle cx="{cx}" cy="{cy}" r="24" fill="#2D6BD6"/><circle cx="{cx}" cy="{cy}" r="24" fill="none" stroke="#8CC2FF" stroke-opacity=".6"/>' + star5(cx, cy + 1, 15, "#fff"))
    for i, (x, y, ic, lab) in enumerate(pts):
        col = BLUE if i % 2 == 0 else PURPLE
        b.append(f'<g class="fl" style="animation-delay:-{i*0.9:.1f}s"><circle cx="{x:.0f}" cy="{y:.0f}" r="30" fill="{col}" opacity=".1"/>'
                 f'<circle cx="{x:.0f}" cy="{y:.0f}" r="19" fill="{CARD}" stroke="{col}" stroke-opacity=".8"/>'
                 + icon(ic, round(x - 11), round(y - 11), 22) +
                 f'<text x="{x:.0f}" y="{y+37:.0f}" text-anchor="middle" font-size="12.5" font-weight="600" fill="#C9D1D9">{lab}</text></g>')
    # text block
    if mobile:
        x = 28
        b.append(f'<text class="m" x="{x}" y="46" font-size="12" font-weight="600" letter-spacing="2.4" fill="{BLUE}">SOO DHAWOW · WELCOME</text>')
        b.append(f'<text x="{x}" y="102" font-size="46" font-weight="800" fill="url(#nm)">Mohamud</text><text x="{x}" y="152" font-size="46" font-weight="800" fill="url(#nm)">Dahir Abdi</text>')
        b.append(f'<rect x="{x}" y="166" width="56" height="3" rx="1.5" fill="url(#ul)"/>')
        b.append(f'<text x="{x}" y="200" font-size="17" font-weight="600" fill="{TEXT}">Full-Stack &amp; Mobile</text><text x="{x}" y="222" font-size="17" font-weight="600" fill="{TEXT}">Software Engineer</text>')
        for i, t in enumerate(["Building scalable web applications,", "mobile experiences and financial", "technology solutions."]):
            b.append(f'<text x="{x}" y="{250+i*21}" font-size="14" fill="{MUTED}">{t}</text>')
        py = 318
    else:
        x = 44
        b.append(f'<text class="m" x="{x}" y="58" font-size="13" font-weight="600" letter-spacing="3" fill="{BLUE}">SOO DHAWOW · WELCOME</text>')
        b.append(f'<text x="{x}" y="122" font-size="58" font-weight="800" fill="url(#nm)">Mohamud</text><text x="{x}" y="182" font-size="58" font-weight="800" fill="url(#nm)">Dahir Abdi</text>')
        b.append(f'<rect x="{x}" y="198" width="64" height="3" rx="1.5" fill="url(#ul)"/>')
        b.append(f'<text x="{x}" y="232" font-size="19" font-weight="600" fill="{TEXT}">Full-Stack &amp; Mobile Software Engineer</text>')
        b.append(f'<text x="{x}" y="258" font-size="14" fill="{MUTED}">Building scalable web applications, mobile experiences</text><text x="{x}" y="278" font-size="14" fill="{MUTED}">and financial technology solutions.</text>')
        py = 296
    pw = 34 + tw("Open to collaboration", 13, .6) + 16
    b.append(f'<rect x="{x}" y="{py}" width="{pw:.0f}" height="30" rx="15" fill="{GREEN}" fill-opacity=".1" stroke="{GREEN}" stroke-opacity=".55"/>'
             f'<circle class="dot" cx="{x+17}" cy="{py+15}" r="4" fill="{GREEN}"/><text x="{x+30}" y="{py+20}" font-size="13" font-weight="600" fill="#7EE787">Open to collaboration</text></g>')
    b.append(f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="{R}" fill="none" stroke="{BORDER}"/>')
    return svg(W, H, "".join(b), "Mohamud Dahir Abdi, Full-Stack & Mobile Software Engineer",
               "Soo dhawow, welcome. Mohamud Dahir Abdi, a Full-Stack and Mobile Software Engineer building scalable web applications, mobile experiences and financial technology solutions. Open to collaboration. A constellation of technologies surrounds the Somali star.",
               HERO_CSS, defs)


def button(label, ic, w):
    body = (card(w, 42, fill=CARD) + icon(ic, 16, 12, 18) +
            f'<text x="42" y="26" font-size="14" font-weight="600" fill="{TEXT}">{label}</text>')
    return svg(w, 42, body, label, f"Link to {label}")


# ------------------------------------------------------------------ terminal
LINES = [("whoami", "Mohamud Dahir Abdi"), ("role", "Full-Stack & Mobile Software Engineer"),
         ("location", "Mogadishu, Somalia"), ("currently-building", "Fintech platforms, mobile applications and scalable APIs"),
         ("learning", "Native mobile development and system design"), ("status", "Always building. Always learning.")]


def terminal(mobile=False):
    W = 400 if mobile else 840
    fs, cw = (12.5, 7.6) if mobile else (14.5, 8.8)
    wrapn = 46 if mobile else 80
    lh, x0, top = 22, (22 if mobile else 30), 66
    rows = []  # (kind,text)
    for c, o in LINES:
        rows.append(("cmd", c))
        for l in wrap(o, wrapn - 2):
            rows.append(("out", l))
    H = top + (len(rows) - 1) * lh + 28
    b = [card(W, H, fill=BG), f'<path d="M.5 {R+.5}a{R} {R} 0 0 1 {R} -{R}H{W-R-.5}a{R} {R} 0 0 1 {R} {R}V44H.5z" fill="{CARD}"/>',
         f'<line x1="1" x2="{W-1}" y1="44" y2="44" stroke="{BORDER}"/>',
         '<circle cx="24" cy="22" r="6" fill="#FF5F57"/><circle cx="44" cy="22" r="6" fill="#FEBC2E"/><circle cx="64" cy="22" r="6" fill="#28C840"/>',
         f'<text class="m" x="{W/2}" y="26" text-anchor="middle" font-size="12" fill="{MUTED}">mohamud@somalia: ~</text>']
    css, t = ".cv{opacity:0;animation:rv var(--d) steps(var(--n),end) var(--s) both}@keyframes rv{from{opacity:1;transform:scaleX(1)}99%,to{opacity:1;transform:scaleX(0)}}.cur{animation:bl 1.1s steps(1) infinite}@keyframes bl{50%{opacity:0}}", 0.5
    y = top
    for kind, text in rows:
        if kind == "cmd":
            tx = x0 + 2 * cw
            b.append(f'<text class="m" x="{x0}" y="{y}" font-size="{fs}" fill="{GREEN}" font-weight="700">$</text>'
                     f'<text class="m" x="{tx}" y="{y}" font-size="{fs}" fill="{BLUE}" font-weight="600">{E(text)}</text>')
            wid, n, dur = len(text) * cw + 6, len(text), .045 * len(text)
        else:
            tx = x0 + 2 * cw
            b.append(f'<text class="m" x="{tx}" y="{y}" font-size="{fs}" fill="#C9D1D9">{E(text)}</text>')
            wid, n, dur = len(text) * cw + 6, 12, .35
        # cover rectangle that shrinks away from the right: a typewriter reveal that needs no JS
        rx_ = tx - 2
        b.append(f'<rect class="cv" style="--d:{dur:.2f}s;--n:{n};--s:{t:.2f}s;transform-origin:{rx_+wid:.0f}px 0" x="{rx_:.0f}" y="{y-fs-2}" width="{wid:.0f}" height="{fs+8}" fill="{BG}"/>')
        t += dur + (.25 if kind == "cmd" else .35)
        y += lh
    ly = y - lh
    last = rows[-1][1]
    b.append(f'<rect class="cur" x="{x0+2*cw+len(last)*cw+6:.0f}" y="{ly-fs+1}" width="8" height="{fs+2}" fill="{BLUE}"/>')
    return svg(W, H, "".join(b), "Developer terminal", "A terminal showing: whoami, Mohamud Dahir Abdi; role, Full-Stack and Mobile Software Engineer; location, Mogadishu, Somalia; currently building fintech platforms, mobile applications and scalable APIs; learning native mobile development and system design; status, always building, always learning.", css)


# -------------------------------------------------------------------- footer
def footer(mobile=False):
    W, H = (400, 120) if mobile else (840, 130)
    defs = (f'<linearGradient id="w1" x1="0" x2="1"><stop offset="0" stop-color="{BLUE}" stop-opacity="0"/><stop offset=".5" stop-color="{BLUE}" stop-opacity=".55"/><stop offset="1" stop-color="{PURPLE}" stop-opacity="0"/></linearGradient>'
            f'<radialGradient id="fg" cx=".5" cy="1" r=".8"><stop offset="0" stop-color="{BLUE}" stop-opacity=".22"/><stop offset="1" stop-color="{BG}" stop-opacity="0"/></radialGradient>'
            f'<clipPath id="cp"><rect width="{W}" height="{H}" rx="{R}"/></clipPath>')

    def wave(amp, y, ph, per):
        d = f"M{-per*ph} {y}"
        for i in range(int(W / per) + 4):
            x0 = -per * ph + i * per
            d += f"q{per/4:.0f} {-amp} {per/2:.0f} 0t{per/2:.0f} 0"
        return d
    per = 160 if not mobile else 110
    css = (TWINKLE_CSS + f".wv{{animation:wv 14s linear infinite}}.wv2{{animation:wv 22s linear infinite reverse}}@keyframes wv{{to{{transform:translateX(-{per}px)}}}}"
           ".or{transform-origin:%spx %spx;animation:or 30s linear infinite}@keyframes or{to{transform:rotate(360deg)}}" % (W / 2, H * .62))
    b = [f'<g clip-path="url(#cp)"><rect width="{W}" height="{H}" fill="{BG}"/><rect width="{W}" height="{H}" fill="url(#fg)"/>',
         stars(W, H, 60, 21, keep=lambda x, y: y < H * .8),
         f'<g class="or"><ellipse cx="{W/2}" cy="{H*.62}" rx="{W*.36}" ry="{H*.3}" fill="none" stroke="{PURPLE}" stroke-opacity=".28" stroke-dasharray="2 6" transform="rotate(-8 {W/2} {H*.62})"/>'
         f'<circle cx="{W/2+W*.36}" cy="{H*.62}" r="3" fill="{BLUE}"/></g>',
         f'<path class="wv2" d="{wave(10, H-18, 0, per)}" fill="none" stroke="url(#w1)" stroke-width="1.3" opacity=".6"/>',
         f'<path class="wv" d="{wave(14, H-10, 1, per)}" fill="none" stroke="url(#w1)" stroke-width="1.8"/>']
    fs, ls = (12.5, 1.2) if mobile else (15, 4)
    b.append(f'<text class="m" x="{W/2}" y="{H*.46:.0f}" text-anchor="middle" font-size="{fs}" font-weight="600" letter-spacing="{ls}" fill="{TEXT}">STAY CURIOUS · BUILD · IMPROVE · REPEAT</text></g>')
    b.append(f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="{R}" fill="none" stroke="{BORDER}"/>')
    return svg(W, H, "".join(b), "Stay curious, build, improve, repeat", "Footer with the line: stay curious, build, improve, repeat, over drifting space particles, an orbit and glowing waves.", css, defs)
