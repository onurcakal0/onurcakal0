#!/usr/bin/env python3
"""GitHub profil README'si ve SVG görsellerini profile.json'dan üretir.

Kullanım:  python3 generate.py            (photo.jpg/png varsa ASCII portre yapar)
"""
import json, os, html
from urllib.parse import quote
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(ROOT, "profile.json"), encoding="utf-8"))
A = os.path.join(ROOT, "assets")
os.makedirs(A, exist_ok=True)

MONO = "'JetBrains Mono','SF Mono',Consolas,Menlo,'DejaVu Sans Mono',monospace"
SANS = "'Segoe UI','Inter',-apple-system,'Helvetica Neue',Arial,sans-serif"
GREEN, LGREEN, MUTED, FG, FG2, BORDER, BG, BG2 = "#3fb950", "#7ee787", "#8b949e", "#e6edf3", "#c9d1d9", "#30363d", "#0d1117", "#161b22"
e = lambda s: html.escape(str(s), quote=True)


YELLOW, RED = "#ffd60a", "#ff3b30"          # vurgu: yarısı sarı, yarısı kırmızı
LYELLOW, LRED = "#ffe680", "#ff7a6b"         # açık ton (yazılar)


def accent(svg):
    """Yeşil vurguları soldan sağa sarı -> kırmızı yumuşak geçişli gradyana çevirir."""
    import re
    w = re.search(r'<svg[^>]*\bwidth="([\d.]+)"', svg).group(1)
    stops = lambda a, b: (f'<stop offset="0" stop-color="{a}"/><stop offset="0.35" stop-color="{a}"/>'
                          f'<stop offset="0.65" stop-color="{b}"/><stop offset="1" stop-color="{b}"/>')
    defs = (f'<defs><linearGradient id="acc" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{w}" y2="0">{stops(YELLOW, RED)}</linearGradient>'
            f'<linearGradient id="acc2" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{w}" y2="0">{stops(LYELLOW, LRED)}</linearGradient></defs>')
    svg = re.sub(r'(<svg[^>]*>)', r'\1\n  ' + defs, svg, count=1)
    svg = svg.replace(f'stop-color="{GREEN}"', 'stop-color="#ffb703"')
    for attr in ("fill", "stroke"):
        svg = svg.replace(f'{attr}="{GREEN}"', f'{attr}="url(#acc)"').replace(f'{attr}="{LGREEN}"', f'{attr}="url(#acc2)"')
    # dış çerçeve
    svg = re.sub(r'(<rect x="0\.5" y="0\.5"[^>]*?)stroke="#30363d"', r'\1stroke="url(#acc)" stroke-opacity="0.9"', svg)
    return svg.replace('fill="#0f2a19"', 'fill="#2a1a0c"')


def save(name, svg):
    open(os.path.join(A, name), "w", encoding="utf-8").write(accent(svg))


def window(w, h, title, body):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{e(title)}">
  <title>{e(title)}</title>
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="12" fill="{BG}" stroke="{BORDER}"/>
  <path d="M12.5 0.5 H{w-12.5} a12 12 0 0 1 12 12 V38.5 H0.5 V12.5 a12 12 0 0 1 12 -12 Z" fill="{BG2}"/>
  <line x1="0.5" y1="38.5" x2="{w-0.5}" y2="38.5" stroke="{BORDER}"/>
  <circle cx="22" cy="19.5" r="6" fill="#ff5f57"/>
  <circle cx="42" cy="19.5" r="6" fill="#febc2e"/>
  <circle cx="62" cy="19.5" r="6" fill="#28c840"/>
  <text x="{w/2}" y="24" text-anchor="middle" fill="{MUTED}" font-family="{MONO}" font-size="12">{e(title)}</text>
{body}
</svg>
'''


# ---------------------------------------------------------------- banner
def banner():
    motto = P["motto"]
    cw = 8.4
    tw = round(len(motto) * cw, 1)
    x0 = round(450 - tw / 2, 1)
    n = len(motto)
    widths = ";".join(f"{i*cw:.1f}" for i in range(n + 1))
    xs = ";".join(f"{x0+i*cw:.1f}" for i in range(n + 1))
    dur = round(0.045 * n, 2)
    sep = f'<tspan fill="{BORDER}">  /  </tspan>'
    tag = sep.join(f"<tspan>{e(t)}</tspan>" for t in P["tagline"])
    save("banner.svg", f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="230" viewBox="0 0 900 230" role="img" aria-label="{e(P["name"])}">
  <title>{e(P["name"])}</title>
  <defs>
    <pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" fill="none" stroke="{FG}" stroke-opacity="0.045"/></pattern>
    <radialGradient id="glow" cx="50%" cy="0%" r="75%"><stop offset="0" stop-color="{GREEN}" stop-opacity="0.22"/><stop offset="1" stop-color="{GREEN}" stop-opacity="0"/></radialGradient>
    <linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG}" stop-opacity="0"/><stop offset="1" stop-color="{BG}" stop-opacity="0.9"/></linearGradient>
    <clipPath id="frame"><rect width="900" height="230" rx="14"/></clipPath>
    <clipPath id="type"><rect x="{x0}" y="160" width="0" height="30"><animate attributeName="width" dur="{dur}s" begin="0.6s" fill="freeze" calcMode="discrete" values="{widths}"/></rect></clipPath>
  </defs>
  <g clip-path="url(#frame)">
    <rect width="900" height="230" fill="{BG}"/><rect width="900" height="230" fill="url(#grid)"/>
    <rect width="900" height="230" fill="url(#glow)"/><rect width="900" height="230" fill="url(#fade)"/>
  </g>
  <rect x="0.5" y="0.5" width="899" height="229" rx="14" fill="none" stroke="{BORDER}"/>
  <text x="450" y="58" text-anchor="middle" fill="{GREEN}" font-family="{MONO}" font-size="14"><tspan fill="{MUTED}">~$</tspan> whoami</text>
  <text x="450" y="112" text-anchor="middle" fill="{FG}" font-family="{SANS}" font-size="46" font-weight="700" letter-spacing="-0.5">{e(P["name"])}</text>
  <text x="450" y="146" text-anchor="middle" fill="{FG2}" font-family="{MONO}" font-size="15" letter-spacing="0.5">{tag}</text>
  <g font-family="{MONO}" font-size="14">
    <text x="{x0}" y="182" fill="{LGREEN}" clip-path="url(#type)" textLength="{tw}" lengthAdjust="spacingAndGlyphs">{e(motto)}</text>
    <rect x="{x0}" y="169" width="8" height="17" fill="{LGREEN}">
      <animate attributeName="x" dur="{dur}s" begin="0.6s" fill="freeze" calcMode="discrete" values="{xs}"/>
      <animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1s" repeatCount="indefinite"/>
    </rect>
  </g>
</svg>
''')


# ---------------------------------------------------------------- ascii portrait
RAMP = " .,:;-=+*!coaO#%@"   # koyu -> açık
COLS, ROWS = 78, 49


def source_image():
    for f in ("photo.jpg", "photo.jpeg", "photo.png"):
        p = os.path.join(ROOT, f)
        if os.path.exists(p):
            im = ImageOps.exif_transpose(Image.open(p)).convert("L")
            w, h = im.size
            target = COLS / (ROWS * 2)          # karakterler ~2x uzun
            if w / h > target:
                nw = int(h * target); im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
            else:
                nh = int(w / target); im = im.crop((0, 0, w, nh))
            im = ImageOps.autocontrast(im, cutoff=1)
            return im.resize((COLS, ROWS), Image.LANCZOS)
    # Fotoğraf yoksa: baş harflerden ASCII logo
    initials = "".join(w[0] for w in P["name"].split()[:2]).upper()
    big = Image.new("L", (COLS * 10, ROWS * 20), 0)
    d = ImageDraw.Draw(big)
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 560)
    bb = d.textbbox((0, 0), initials, font=font)
    d.text(((big.width - (bb[2] - bb[0])) / 2 - bb[0], (big.height - (bb[3] - bb[1])) / 2 - bb[1]), initials, fill=255, font=font)
    # hafif gradyan doku
    grad = Image.linear_gradient("L").rotate(-35, expand=False).resize(big.size)
    big = Image.composite(grad.point(lambda v: 120 + v // 2), Image.new("L", big.size, 0), big)
    return big.resize((COLS, ROWS), Image.LANCZOS)


def ascii_lines():
    cache = os.path.join(A, "portrait.json")
    has_photo = any(os.path.exists(os.path.join(ROOT, f)) for f in ("photo.jpg", "photo.jpeg", "photo.png"))
    if not has_photo and os.path.exists(cache):
        return json.load(open(cache, encoding="utf-8"))   # fotoğraf repoda yok: kayıtlı portreyi kullan
    out = _ascii_from_image()
    if has_photo:
        json.dump(out, open(cache, "w", encoding="utf-8"))
    return out


def _ascii_from_image():
    im = source_image()
    px = im.load()
    shades = ["#484f58", "#6e7681", "#a3acb6", "#e6edf3"]
    out = []
    for y in range(ROWS):
        segs, cur, buf = [], None, ""
        for x in range(COLS):
            v = px[x, y]
            ch = RAMP[min(len(RAMP) - 1, v * len(RAMP) // 256)]
            col = shades[min(3, v * 4 // 256)]
            if col != cur and buf:
                segs.append((cur, buf)); buf = ""
            cur = col; buf += ch
        segs.append((cur, buf))
        out.append(segs)
    return out


def terminal():
    lines = ascii_lines()
    fs, lh, y0 = 7.4, 8.4, 64.0
    width = round(COLS * fs * 0.6, 1)
    art = []
    for i, segs in enumerate(lines):
        t = "".join(f'<tspan fill="{c}">{e(s)}</tspan>' for c, s in segs)
        art.append(f'    <text x="28" y="{y0+i*lh:.1f}" textLength="{width}" lengthAdjust="spacingAndGlyphs" xml:space="preserve">{t}</text>')
    h = 491
    X = 418.3
    rows, t, y = [], 0.40, 106

    def item(inner):
        nonlocal t
        rows.append(f'    <g opacity="0"><animate attributeName="opacity" from="0" to="1" dur="0.4s" begin="{t:.2f}s" fill="freeze"/>{inner}</g>')
        t += 0.12

    item(f'<text x="{X}" y="{y}" font-size="15" font-weight="700"><tspan fill="{GREEN}">{e(P["username"])}</tspan><tspan fill="{MUTED}">@</tspan><tspan fill="{GREEN}">github</tspan></text>')
    item(f'<text x="{X}" y="{y+14}" fill="{BORDER}" font-size="13">{"─"*24}</text>')
    y = 144
    for k, v in P["info"][:8]:
        if v == "{projects}":
            v = ", ".join(p["title"].replace(".com", "") for p in P["projects"][:3])
        item(f'<text x="{X}" y="{y}" font-size="13.5"><tspan fill="{GREEN}" font-weight="700">{e(k)}</tspan><tspan fill="{MUTED}">: </tspan><tspan fill="{FG2}">{e(v)}</tspan></text>')
        y += 24
    y += 6
    for i, c in enumerate(["#484f58", "#ff7b72", GREEN, "#d29922", "#58a6ff", "#bc8cff", "#39c5cf", FG]):
        item(f'<rect x="{X+i*26:.1f}" y="{y}" width="24" height="14" fill="{c}"/>')
    prompt = P["host"] + ":~$"
    item(f'<text x="{X}" y="{y+50}" font-size="13.5"><tspan fill="{GREEN}">{e(prompt)}</tspan></text>')
    item(f'<rect x="{X+len(prompt)*8.1+8:.1f}" y="{y+38}" width="8" height="15" fill="{FG2}"><animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1s" repeatCount="indefinite"/></rect>')
    body = f'''  <clipPath id="reveal"><rect x="0" y="55.6" width="900" height="0"><animate attributeName="height" from="0" to="{ROWS*lh+4}" dur="1.6s" begin="0.2s" fill="freeze"/></rect></clipPath>
  <g clip-path="url(#reveal)" font-family="{MONO}" font-size="{fs}">
{chr(10).join(art)}
  </g>
  <g font-family="{MONO}">
{chr(10).join(rows)}
  </g>'''
    save("terminal.svg", window(900, h, P["host"] + ": ~", body))


# ---------------------------------------------------------------- stack
def pill_w(s):
    return round(len(s) * 7.6 + 24, 1)


def stack():
    out, y = [], 70
    for label, items in P["stack"]:
        out.append(f'  <text x="28" y="{y+19}" fill="{MUTED}" font-family="{MONO}" font-size="13">{e(label)}</text>')
        x = 148.0
        for s in items:
            w = pill_w(s)
            out.append(f'  <rect x="{x:.1f}" y="{y}" width="{w}" height="28" rx="14" fill="{BG2}" stroke="{BORDER}"/><text x="{x+w/2:.1f}" y="{y+18.5}" text-anchor="middle" fill="{FG2}" font-family="{MONO}" font-size="12.5">{e(s)}</text>')
            x += w + 10
        y += 44
    out.append(f'  <line x1="28" y1="{y-10}" x2="872" y2="{y-10}" stroke="{BORDER}" stroke-dasharray="3 5"/>')
    y += 18
    out.append(f'  <text x="28" y="{y+19}" fill="{GREEN}" font-family="{MONO}" font-size="13">Exploring</text>')
    x = 148.0
    for s in P["exploring"]:
        w = pill_w(s)
        out.append(f'  <rect x="{x:.1f}" y="{y}" width="{w}" height="28" rx="14" fill="#0f2a19" stroke="{GREEN}"/><text x="{x+w/2:.1f}" y="{y+18.5}" text-anchor="middle" fill="{LGREEN}" font-family="{MONO}" font-size="12.5">{e(s)}</text>')
        x += w + 10
    save("stack.svg", window(900, y + 58, "~/stack  —  cat skills.txt", "\n".join(out)))


# ---------------------------------------------------------------- project cards
def wrap(text, n=50, maxl=3):
    lines, cur = [], ""
    for w in text.split():
        if len(cur) + len(w) + 1 > n and cur:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur)
    if len(lines) > maxl:
        lines = lines[:maxl]
        lines[-1] = lines[-1][: n - 1].rstrip(" ,.;:") + "…"
    return lines


def clip(s, n):
    return s if len(s) <= n else s[: n - 1].rstrip(" ·,") + "…"


KIND = {"LIVE": (GREEN, "● LIVE"), "FEATURED": ("#ffd60a", "★ FEATURED"), "BUILDING": ("#ff6b4a", "▍IN DEVELOPMENT")}


def project(i, p):
    col, label = KIND.get(p.get("kind", ""), (GREEN, "▍" + p.get("kind", "PROJECT")))
    sub = p.get("subtitle", "")
    y = 92 if sub else 72
    desc = "".join(f'<tspan x="24" dy="{0 if j == 0 else 20}">{e(l)}</tspan>' for j, l in enumerate(wrap(p["desc"])))
    tags, x = [], 24.0
    for t in p["tags"]:
        w = round(len(t) * 6.9 + 18, 1)
        if x + w > 416:
            break
        tags.append(f'<rect x="{x:.1f}" y="194" width="{w}" height="24" rx="6" fill="{BG2}" stroke="{BORDER}"/><text x="{x+w/2:.1f}" y="210.5" text-anchor="middle" fill="{FG2}" font-family="{MONO}" font-size="11.5">{e(t)}</text>')
        x += w + 8
    subtitle = f'<text x="24" y="88" fill="{LGREEN}" font-family="{MONO}" font-size="11.5">{e(clip(sub, 56))}</text>' if sub else ""
    save(f"project-{i+1}.svg", f'''<svg xmlns="http://www.w3.org/2000/svg" width="440" height="240" viewBox="0 0 440 240" role="img" aria-label="{e(p["title"])}">
  <title>{e(p["title"])}</title>
  <defs><linearGradient id="edge" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{col}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></linearGradient></defs>
  <rect x="0.5" y="0.5" width="439" height="239" rx="12" fill="{BG}" stroke="{BORDER}"/>
  <rect x="1" y="1" width="264" height="2" fill="url(#edge)"/>
  <text x="24" y="38" fill="{col}" font-family="{MONO}" font-size="11.5" letter-spacing="1.5">{e(label)}</text>
  <text x="416" y="38" text-anchor="end" fill="{BORDER}" font-family="{MONO}" font-size="11.5">{i+1:02d}</text>
  <text x="24" y="66" fill="{FG}" font-family="{SANS}" font-size="19" font-weight="600">{e(p["title"])}</text>
  {subtitle}
  <text x="24" y="{y + 26}" fill="{MUTED}" font-family="{SANS}" font-size="14">{desc}</text>
  {"".join(tags)}
</svg>
''')


# ---------------------------------------------------------------- README
BADGE_COLORS = ["ffd60a", "ff9f1c", "ff3b30"]


def badge(label, msg, i=0):
    c = BADGE_COLORS[min(i, len(BADGE_COLORS) - 1)]
    return f'<img src="https://img.shields.io/badge/{quote(label)}-{quote(msg.replace(" ", "_").replace("-", "--"))}-{c}?style=flat-square&labelColor=161b22" alt="{e(label)}">'


def readme():
    u = P["username"]
    stack_alt = " · ".join(f'{l}: {", ".join(i)}' for l, i in P["stack"])
    cards = [f'<a href="{p.get("url") or "https://github.com/" + u}"><img src="./assets/project-{i+1}.svg" alt="{e(p["title"])}" width="49%"></a>'
             for i, p in enumerate(P["projects"])]
    projects = "\n</p>\n<p>\n".join("\n".join("  " + c for c in cards[k:k + 2]) for k in range(0, len(cards), 2))
    contact = [f'<a href="https://github.com/{u}"><img src="https://img.shields.io/badge/GitHub-161b22?style=for-the-badge&logo=github&logoColor=white" alt="GitHub"></a>']
    if P.get("website"):
        contact.append(f'<a href="{P["website"]}"><img src="https://img.shields.io/badge/Website-161b22?style=for-the-badge&logo=googlechrome&logoColor=white" alt="Website"></a>')
    if P.get("linkedin"):
        contact.append(f'<a href="https://www.linkedin.com/in/{P["linkedin"]}"><img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white" alt="LinkedIn"></a>')
    if P.get("email"):
        contact.append(f'<a href="mailto:{P["email"]}"><img src="https://img.shields.io/badge/Email-161b22?style=for-the-badge&logo=gmail&logoColor=white" alt="Email"></a>')
    badges = "\n".join(badge(l, m, i) for i, (l, m) in enumerate(P.get("badges", [])))
    gh_badge = f'<a href="https://github.com/{u}"><img src="https://img.shields.io/badge/GitHub-{u.replace("-", "--")}-0d1117?style=flat-square&logo=github&logoColor=white&labelColor=161b22" alt="GitHub"></a>'
    md = f'''<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/header-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/header-light.svg">
  <img alt="ONUR" src="./assets/header-dark.svg" width="100%">
</picture>

</div>

<div align="center">

<img src="./assets/banner.svg" alt="{e(P["name"])} — {e(" · ".join(P["tagline"]))}" width="100%">

<br>

{gh_badge}
{badges}

</div>

<br>

<img src="./assets/terminal.svg" alt="Terminal profile: ASCII portrait and system information" width="100%">

## Contributions

<img src="https://raw.githubusercontent.com/{u}/{u}/output/snake.svg" alt="Snake eating my GitHub contributions" width="100%">

## About

{P["about"]}

{chr(10).join("-  " + b for b in P["bullets"])}

## Tech Stack

<img src="./assets/stack.svg" alt="{e(stack_alt)}" width="100%">

## Projects

<sub>Synced automatically from <a href="{P.get("website", "https://github.com/" + u)}">{P.get("website", "").replace("https://", "")}</a></sub>

<p>
{projects}
</p>

## Get in Touch

{P["contact_text"]}

{chr(10).join(contact)}
'''
    open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8").write(md)


if __name__ == "__main__":
    for f in os.listdir(A):
        if f.startswith("project-") and f.endswith(".svg"):
            os.remove(os.path.join(A, f))
    banner(); terminal(); stack()
    for i, p in enumerate(P["projects"]):
        project(i, p)
    readme()
    print("README.md ve assets/ üretildi.")
