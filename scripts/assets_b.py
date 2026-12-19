"""Projects, principles, technology stack and radar."""
import math, itertools
from svgkit import *

# ------------------------------------------------------------------ projects
PROJECTS = [
    ("taran", "Taran App", "A digital financial services application providing convenient currency exchange, payments and financial transaction experiences.", BLUE, "Mobile application"),
    ("wallet", "Yiksi Wallet", "A digital wallet application enabling users to manage digital assets, exchange currencies and access financial services.", PURPLE, "Mobile application"),
    ("erp", "Real Estate SaaS & ERP Systems", "Experience developing real estate management platforms and various enterprise resource planning systems that streamline business operations, automate workflows and improve operational efficiency.", GREEN, "Enterprise software experience"),
]
GLYPH = {  # simple custom marks, deliberately not product logos
    "taran": '<path d="M7 9h12l-3-3M17 15H5l3 3" fill="none" stroke="{c}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
    "wallet": '<path d="M4 8a2 2 0 0 1 2-2h11v3M4 8v9a2 2 0 0 0 2 2h13V9H6a2 2 0 0 1-2-1z" fill="none" stroke="{c}" stroke-width="1.8" stroke-linejoin="round"/><circle cx="15.5" cy="14" r="1.2" fill="{c}"/>',
    "erp": '<path d="M5 20V8l6-3v15M11 20V10l8 3v7M3 20h18M8 10v.01M8 14v.01M15 15v.01M15 18v.01" fill="none" stroke="{c}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
}


def project(key, mobile=False):
    _, name, desc, col, tag = next(p for p in PROJECTS if p[0] == key)
    W = 400 if mobile else 840
    lines = wrap(desc, 44 if mobile else 86)
    tile = 52 if mobile else 68
    ix, iy = (24, 24) if mobile else (28, 28)
    css = (".gl{animation:gl 7s ease-in-out infinite}@keyframes gl{50%{opacity:.35}}"
           ".sw{animation:sw 9s ease-in-out infinite}@keyframes sw{0%,100%{transform:translateX(0)}50%{transform:translateX(" + str(W - 220) + "px)}}")
    t = []
    if mobile:
        tl = wrap(name, 18)
        t.append(f'<text x="{ix+tile+16}" y="{iy+tile/2+5:.0f}" font-size="13" font-weight="600" fill="{col}">{E(tag)}</text>')
        y = iy + tile + 32
        for l in tl:
            t.append(f'<text x="{ix}" y="{y}" font-size="20" font-weight="700" fill="{TEXT}">{E(l)}</text>'); y += 26
        y += 2
        for l in lines:
            t.append(f'<text x="{ix}" y="{y}" font-size="14" fill="#C9D1D9">{E(l)}</text>'); y += 21
        H = y - 21 + 26
    else:
        tx = 124
        t.append(f'<text x="{tx}" y="{iy+14}" font-size="13" font-weight="600" fill="{col}">{E(tag)}</text>')
        t.append(f'<text x="{tx}" y="{iy+42}" font-size="23" font-weight="700" fill="{TEXT}">{E(name)}</text>')
        y = iy + 68
        for l in lines:
            t.append(f'<text x="{tx}" y="{y}" font-size="14.5" fill="#C9D1D9">{E(l)}</text>'); y += 21
        H = max(y - 21 + 28, iy + tile + 28)
    defs = f'<linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="{col}" stop-opacity="0"/><stop offset=".5" stop-color="{col}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></linearGradient><clipPath id="c"><rect width="{W}" height="{H}" rx="{R}"/></clipPath>'
    g = tile * .6
    b = [f'<g clip-path="url(#c)">', card(W, H), f'<rect width="{W}" height="{H}" fill="{col}" opacity=".04"/>',
         f'<rect class="sw" x="100" y="0" width="100" height="2" fill="url(#g)"/></g>',
         f'<rect class="gl" x="{ix}" y="{iy}" width="{tile}" height="{tile}" rx="14" fill="{col}" opacity=".16"/>'
         f'<rect x="{ix+.5}" y="{iy+.5}" width="{tile-1}" height="{tile-1}" rx="14" fill="{BG}" fill-opacity=".6" stroke="{col}" stroke-opacity=".7"/>'
         f'<svg x="{ix+(tile-g)/2:.0f}" y="{iy+(tile-g)/2:.0f}" width="{g:.0f}" height="{g:.0f}" viewBox="0 0 24 24">{GLYPH[key].format(c=col)}</svg>'] + t
    return svg(W, H, "".join(b), name, f"{name}: {desc}", css, defs)


# ---------------------------------------------------------------- principles
PRINCIPLES = [
    ("Build with purpose", "Start with the problem, not the tool. Keep the experience simple so the software earns its place.", BLUE,
     '<circle cx="12" cy="12" r="8" fill="none" stroke="{c}" stroke-width="1.8"/><circle cx="12" cy="12" r="4" fill="none" stroke="{c}" stroke-width="1.8"/><circle cx="12" cy="12" r="1" fill="{c}"/>'),
    ("Ship with care", "Automate the repetitive work, sweat the details, and keep improving after every release.", PURPLE,
     '<path d="M21 3 3 10.5l6.5 2.5L12 19.5 21 3zM9.5 13 21 3" fill="none" stroke="{c}" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"/>'),
    ("Stay curious", "Explore how things work, learn beyond one framework, and turn lessons into better code.", GREEN,
     '<path d="M12 21v-9M12 12c0-4 3-6 7-6 0 4-3 6-7 6zM12 15c0-3-2-5-6-5 0 3 2 5 6 5z" fill="none" stroke="{c}" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"/>'),
]


def principles(mobile=False):
    if mobile:
        W, cw, ch, gap = 400, 400, 152, 12
        H = 3 * ch + 2 * gap
        n = 45
    else:
        W, cw, ch, gap = 840, 264, 178, 24
        H = ch
        n = 29
    b, css = [], ".rp{transform-box:fill-box;transform-origin:center;animation:rp 5s ease-out infinite}@keyframes rp{0%{transform:scale(.8);opacity:.6}100%{transform:scale(1.5);opacity:0}}"
    for i, (t, d, col, g) in enumerate(PRINCIPLES):
        x, y = (0, i * (ch + gap)) if mobile else (i * (cw + gap), 0)
        b.append(card(cw, ch, x, y) + f'<rect x="{x+20}" y="{y}" width="44" height="2" fill="{col}"/>')
        b.append(f'<rect class="rp" style="animation-delay:-{i*1.6}s" x="{x+22}" y="{y+22}" width="40" height="40" rx="10" fill="none" stroke="{col}" stroke-opacity=".5"/>'
                 f'<rect x="{x+22}" y="{y+22}" width="40" height="40" rx="10" fill="{col}" fill-opacity=".12" stroke="{col}" stroke-opacity=".6"/>'
                 f'<svg x="{x+30}" y="{y+30}" width="24" height="24" viewBox="0 0 24 24">{g.format(c=col)}</svg>')
        b.append(f'<text x="{x+76}" y="{y+49}" font-size="18" font-weight="700" fill="{TEXT}">{t}</text>')
        for j, l in enumerate(wrap(d, n)):
            b.append(f'<text x="{x+22}" y="{y+90+j*21}" font-size="14" fill="#C9D1D9">{E(l)}</text>')
    return svg(W, H, "".join(b), "Engineering principles", "Three principles: build with purpose, ship with care, stay curious. " + " ".join(p[1] for p in PRINCIPLES), css)


# --------------------------------------------------------------------- stack
LEARNING = {"swift", "kotlin", "swiftui", "compose"}
GROUPS = [
    ("Languages", [("javascript", "JavaScript"), ("typescript", "TypeScript"), ("php", "PHP"), ("python", "Python"), ("swift", "Swift"), ("kotlin", "Kotlin"), ("html5", "HTML5"), ("css3", "CSS3")]),
    ("Frontend", [("react", "React.js"), ("nextjs", "Next.js"), ("vue", "Vue.js"), ("threejs", "Three.js"), ("framer", "Framer.js"), ("tailwind", "Tailwind CSS")]),
    ("Mobile development", [("react", "React Native"), ("expo", "Expo"), ("swift", "SwiftUI"), ("compose", "Jetpack Compose")]),
    ("Backend", [("node", "Node.js"), ("nest", "NestJS"), ("laravel", "Laravel"), ("rest", "REST APIs")]),
    ("Database & storage", [("mysql", "MySQL"), ("postgres", "PostgreSQL"), ("redis", "Redis"), ("supabase", "Supabase")]),
    ("DevOps & cloud", [("aws", "AWS"), ("docker", "Docker"), ("git", "Git"), ("actions", "GitHub Actions"), ("railway", "Railway"), ("vercel", "Vercel"), ("expo", "EAS"), ("netlify", "Netlify")]),
]
KEY = {"SwiftUI": "swiftui", "Jetpack Compose": "compose", "Swift": "swift", "Kotlin": "kotlin"}


def layout_chips(items, maxw):
    rows, cur, x = [], [], 0
    for ic, lab in items:
        w = 14 + 18 + 8 + tw(lab, 13.5, .6) + 14
        if cur and x + w > maxw:
            rows.append(cur); cur, x = [], 0
        cur.append((ic, lab, x, w)); x += w + 8
    return rows + [cur]


def stack(mobile=False):
    W = 400 if mobile else 840
    cw = 400 if mobile else 408
    gap = 12 if mobile else 24
    pad = 20
    cards = []
    for t, items in GROUPS:
        rows = layout_chips(items, cw - 2 * pad)
        cards.append((t, rows, 66 + len(rows) * 38 + 10))
    pos, y = [], 0
    if mobile:
        for c in cards:
            pos.append((0, y, c)); y += c[2] + gap
    else:
        for i in range(0, 6, 2):
            h = max(cards[i][2], cards[i + 1][2])
            pos += [(0, y, cards[i][:2] + (h,)), (cw + gap, y, cards[i + 1][:2] + (h,))]
            y += h + gap
    H = y - gap + 44
    css = ".ch{animation:ch 6s ease-in-out infinite}@keyframes ch{50%{opacity:.7}}"
    b = []
    for x, y0, (t, rows, h) in pos:
        b.append(card(cw, h, x, y0) + f'<text x="{x+pad}" y="{y0+34}" font-size="16" font-weight="700" fill="{TEXT}">{E(t)}</text>')
        b.append(f'<rect x="{x+pad}" y="{y0+44}" width="28" height="2" rx="1" fill="{BLUE}"/>')
        for r, row in enumerate(rows):
            for ic, lab, cx_, w in row:
                cy_ = y0 + 62 + r * 38
                learn = KEY.get(lab) in LEARNING
                col = PURPLE if learn else BORDER
                dash = ' stroke-dasharray="4 3"' if learn else ""
                b.append(f'<g><title>{E(lab)}{" (learning)" if learn else ""}</title>'
                         f'<rect x="{x+pad+cx_:.0f}" y="{cy_}" width="{w:.0f}" height="30" rx="15" fill="{BG}" fill-opacity=".7" stroke="{col}"{dash}/>'
                         + icon(ic, round(x + pad + cx_ + 12), cy_ + 6, 18) +
                         f'<text x="{x+pad+cx_+38:.0f}" y="{cy_+20}" font-size="13.5" font-weight="500" fill="{TEXT}">{E(lab)}</text></g>')
    ly = H - 24
    b.append(f'<rect x="1" y="{ly-12}" width="28" height="22" rx="11" fill="{BG}" stroke="{BORDER}"/><circle cx="15" cy="{ly-1}" r="3.5" fill="{BLUE}"/>'
             f'<text x="38" y="{ly+4}" font-size="13" fill="{MUTED}">Daily use</text>'
             f'<rect x="{128 if not mobile else 124}" y="{ly-12}" width="28" height="22" rx="11" fill="{BG}" stroke="{PURPLE}" stroke-dasharray="4 3"/><circle cx="{142 if not mobile else 138}" cy="{ly-1}" r="3.5" fill="{PURPLE}"/>'
             f'<text x="{165 if not mobile else 161}" y="{ly+4}" font-size="13" fill="{MUTED}">Currently learning</text>')
    return svg(W, H, "".join(b), "Technology stack", "Technologies by category: " + "; ".join(f"{t}: " + ", ".join(l for _, l in it) for t, it in GROUPS) + ". Swift, Kotlin, SwiftUI and Jetpack Compose are currently being learned.", css)


# --------------------------------------------------------------------- radar
RADAR = [
    ("Building", BLUE, ["React Native", "Expo", "NestJS", "Vue.js", "Laravel"], "Shipping now"),
    ("Improving", GREEN, ["System Design", "Application Security", "API Performance", "CI/CD", "Cloud Infrastructure"], "Sharpening"),
    ("Exploring", PURPLE, ["SwiftUI", "Kotlin", "Jetpack Compose", "Native Mobile Development", "Web3"], "Learning next"),
]


def solve_angles(cx, cy, radii, W, H, fs=13.5, k=.6, avoid=()):
    """Brute-force angle offsets per ring so no two labels (or the legend) collide and all stay in frame."""
    best = None
    step = 12
    for offs in itertools.product(range(0, 72, step), repeat=3):
        boxes, ok, score = [], True, 0
        for ring, (name, col, items, _) in enumerate(RADAR):
            for i, lab in enumerate(items):
                a = math.radians(-90 + offs[ring] + i * 72 + ring * 24)
                x, y = cx + radii[ring] * math.cos(a), cy + radii[ring] * math.sin(a)
                w = len(lab) * fs * k + 8
                right = math.cos(a) >= -0.05
                x0, x1 = (x + 12, x + 12 + w) if right else (x - 12 - w, x - 12)
                bx = (x0, y - fs, x1, y + fs * .6)
                node = (x - 8, y - 8, x + 8, y + 8)
                if bx[0] < 8 or bx[2] > W - 8 or bx[1] < 8 or bx[3] > H - 8:
                    ok = False
                boxes.append(bx); boxes.append(node)
        for r in avoid:
            for b_ in boxes:
                if min(b_[2], r[2]) - max(b_[0], r[0]) > 0 and min(b_[3], r[3]) - max(b_[1], r[1]) > 0:
                    ok = False
        for p, q in itertools.combinations(boxes, 2):
            if p is q: continue
            if min(p[2], q[2]) - max(p[0], q[0]) > -4 and min(p[3], q[3]) - max(p[1], q[1]) > -4:
                ok = False; break
        if ok:
            return offs
    return None


def radar(mobile=False):
    if mobile:
        W, H, cx, cy, radii = 400, 944, 200, 190, (52, 98, 144)
    else:
        W, H, cx, cy, radii = 840, 520, 420, 270, (70, 132, 194)
    avoid = [] if mobile else [(0, 0, 250, 150)]
    css = (f".sw{{transform-origin:{cx}px {cy}px;animation:sw 9s linear infinite}}@keyframes sw{{to{{transform:rotate(360deg)}}}}"
           ".pl{transform-box:fill-box;transform-origin:center;animation:pl 4s ease-out infinite}@keyframes pl{0%{transform:scale(.6);opacity:.9}100%{transform:scale(2.6);opacity:0}}" + TWINKLE_CSS)
    defs = (f'<linearGradient id="sg" gradientUnits="userSpaceOnUse" x1="{cx}" y1="{cy}" x2="{cx+radii[2]}" y2="{cy-radii[2]*.55}"><stop offset="0" stop-color="{GREEN}" stop-opacity=".0"/><stop offset="1" stop-color="{GREEN}" stop-opacity=".42"/></linearGradient>'
            f'<radialGradient id="bg" cx="{cx}" cy="{cy}" r="{radii[2]+60}" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#14233D"/><stop offset="1" stop-color="{BG}"/></radialGradient>'
            f'<clipPath id="c"><rect width="{W}" height="{H}" rx="{R}"/></clipPath>')
    b = [f'<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="url(#bg)"/>', stars(W, H, 60, 5, keep=lambda x, y: math.hypot(x - cx, y - cy) > radii[2] + 20)]
    cols = [BLUE, GREEN, PURPLE]
    for r, col in zip(radii, cols):
        b.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{col}" stroke-opacity=".38" stroke-width="1.2"/>')
    for a in range(0, 360, 45):
        t = math.radians(a)
        b.append(f'<line x1="{cx}" y1="{cy}" x2="{cx+radii[2]*math.cos(t):.0f}" y2="{cy+radii[2]*math.sin(t):.0f}" stroke="{BORDER}" stroke-opacity=".7"/>')
    # sweep: 14 slices that brighten toward the leading edge (clockwise rotation)
    r3 = radii[2]; sl = []
    for k in range(14):
        a_ = math.radians(-70 + k * 5); a2 = math.radians(-70 + (k + 1) * 5)
        sl.append(f'<path d="M{cx} {cy}L{cx+r3*math.cos(a_):.1f} {cy+r3*math.sin(a_):.1f}A{r3} {r3} 0 0 1 {cx+r3*math.cos(a2):.1f} {cy+r3*math.sin(a2):.1f}Z" fill="{GREEN}" fill-opacity="{0.02+0.3*(k/13)**1.6:.3f}"/>')
    b.append('<g class="sw">' + "".join(sl) + f'<line x1="{cx}" y1="{cy}" x2="{cx+r3}" y2="{cy}" stroke="{GREEN}" stroke-width="1.6" stroke-opacity=".9"/></g>')
    b.append(f'<circle cx="{cx}" cy="{cy}" r="16" fill="#2D6BD6"/>' + star5(cx, cy + .5, 10, "#fff"))
    offs = solve_angles(cx, cy, radii, W, H, avoid=avoid) if not mobile else (0, 0, 0)
    assert offs is not None, "no collision-free radar layout"
    n = 0
    for ring, (name, col, items, _) in enumerate(RADAR):
        for i, lab in enumerate(items):
            n += 1
            a = math.radians(-90 + offs[ring] + i * 72 + ring * 24)
            x, y = cx + radii[ring] * math.cos(a), cy + radii[ring] * math.sin(a)
            delay = f"animation-delay:-{(n*0.7)%4:.1f}s"
            if mobile:
                b.append(f'<circle class="pl" style="{delay}" cx="{x:.0f}" cy="{y:.0f}" r="9" fill="none" stroke="{col}"/><circle cx="{x:.0f}" cy="{y:.0f}" r="11" fill="{BG}" stroke="{col}" stroke-width="1.5"/>'
                         f'<text x="{x:.0f}" y="{y+4:.0f}" text-anchor="middle" font-size="11.5" font-weight="700" fill="{TEXT}">{n}</text>')
            else:
                right = math.cos(a) >= -0.05
                b.append(f'<circle class="pl" style="{delay}" cx="{x:.0f}" cy="{y:.0f}" r="5" fill="none" stroke="{col}"/><circle cx="{x:.0f}" cy="{y:.0f}" r="5.5" fill="{col}"/>'
                         f'<text x="{x+(12 if right else -12):.0f}" y="{y+4.5:.0f}" text-anchor="{"start" if right else "end"}" font-size="13.5" font-weight="600" fill="{TEXT}" stroke="{BG}" stroke-width="3" paint-order="stroke">{E(lab)}</text>')
    if mobile:
        y = 380
        for ring, (name, col, items, sub) in enumerate(RADAR):
            b.append(f'<circle cx="26" cy="{y-5}" r="6" fill="{col}"/><text x="42" y="{y}" font-size="16" font-weight="700" fill="{TEXT}">{name}</text><text x="{42+tw(name,16,.62)+10:.0f}" y="{y}" font-size="13" fill="{MUTED}">{sub}</text>')
            for i, lab in enumerate(items):
                k = ring * 5 + i + 1
                yy = y + 30 + i * 28
                b.append(f'<circle cx="34" cy="{yy-4}" r="10" fill="{BG}" stroke="{col}"/><text x="34" y="{yy}" text-anchor="middle" font-size="11" font-weight="700" fill="{TEXT}">{k}</text><text x="56" y="{yy}" font-size="14" fill="#C9D1D9">{E(lab)}</text>')
            y += 30 + 5 * 28 + 28
    else:
        lx, ly = 28, 38
        for ring, (name, col, items, sub) in enumerate(RADAR):
            yy = ly + ring * 28
            b.append(f'<circle cx="{lx+6}" cy="{yy-4}" r="6" fill="{col}"/><text x="{lx+22}" y="{yy}" font-size="14.5" font-weight="700" fill="{TEXT}">{name}</text><text x="{lx+22+tw(name,14.5,.62)+10:.0f}" y="{yy}" font-size="12.5" fill="{MUTED}">{sub}</text>')
        b.append(f'<text class="m" x="28" y="{H-22}" font-size="11.5" fill="{MUTED}">Inner ring = closest to shipping</text>')
    b.append('</g>' + f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="{R}" fill="none" stroke="{BORDER}"/>')
    desc = "Technology radar. " + " ".join(f"{n}: " + ", ".join(i) + "." for n, _, i, _ in RADAR)
    return svg(W, H, "".join(b), "Technology radar", desc, css, defs)


JOBS = {"principles": principles, "stack": stack, "radar": radar}
for _k in ("taran", "wallet", "erp"):
    JOBS[f"project-{_k}"] = (lambda k: (lambda mobile=False: project(k, mobile)))(_k)
