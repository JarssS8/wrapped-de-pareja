#!/usr/bin/env python3
"""Build the couple Wrapped: content.json (+ photos) -> standalone folder (index.html + img/).

  python3 build.py work/content.json --out out/ [--photos work/photos.json] [--fonts google|local]
         [--draft] [--allow-unapproved]

* Refuses to build a deliverable while the draft still has "_todo" markers (photos not yet
  chosen by looking, copy not yet written) or unapproved chat lines; --draft builds anyway
  for your own screenshots. Prints a warning for anything that looks like a phone number,
  IBAN, e-mail or URL in on-screen text.

* Every story is a block of assets/template/blocks.js (see references/content-schema.md).
* Photos: {"id": 12, "pos": "50% 30%"} resolves through photos.json and is exported to
  out/img/12.jpg (<=1280 px for full-bleed/hero/final/intro-first, else <=1040 px, q78).
  {"src": "img/x.jpg"} is taken relative to content.json. HEIC/other formats are converted.
* Map stories get their coastline baked as inline SVG from assets/geo/countries-50m.json;
  visited countries are found by point-in-polygon on the place coordinates.
* The output only loads Google Fonts (or local fonts with --fonts local) and its own img/.
  It works from file://, any static host, a phone, and as a claude.ai artifact.
"""
import argparse
import colorsys  # noqa: F401  (handy when deriving custom palettes)
import json
import math
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TPL = os.path.join(ROOT, "assets", "template")
sys.path.insert(0, HERE)
import langpacks as LP  # noqa: E402

PRESETS = {
    # "como el nuestro" / "original": the original visual system (flat colour fields)
    "nuestro": {"tan": "#ff6a13", "cob": "#2438ff", "pink": "#ff9bcb", "lem": "#f2ee3b", "ink": "#1b0e07", "milk": "#fff6ee", "red": "#e5301c", "sky": "#8fd3ff"},
}
FONTS = {"display": "Archivo", "serif": "Fraunces", "hand": "Caveat"}
GOOGLE = "https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,400..900&family=Caveat:wght@600;700&family=Fraunces:ital,opsz,wght@1,9..144,500..900&display=swap"
# fg/ac roles of each colour field (keep in sync with wrapped.css .t-*)
FIELDS = {"tan": ("ink", "milk"), "cob": ("pink", "lem"), "pink": ("cob", "lem"), "lem": ("ink", "tan"), "ink": ("tan", "lem"), "milk": ("ink", "tan")}
COUNTRY_ES = {"Spain": "España", "Portugal": "Portugal", "France": "Francia", "Italy": "Italia", "Germany": "Alemania", "United Kingdom": "Reino Unido",
              "Ireland": "Irlanda", "Andorra": "Andorra", "Czechia": "Chequia", "Austria": "Austria", "Switzerland": "Suiza", "Belgium": "Bélgica",
              "Netherlands": "Países Bajos", "Denmark": "Dinamarca", "Norway": "Noruega", "Sweden": "Suecia", "Finland": "Finlandia", "Iceland": "Islandia",
              "Poland": "Polonia", "Hungary": "Hungría", "Greece": "Grecia", "Croatia": "Croacia", "Slovenia": "Eslovenia", "Romania": "Rumanía",
              "Bulgaria": "Bulgaria", "Turkey": "Turquía", "Morocco": "Marruecos", "Malta": "Malta", "Luxembourg": "Luxemburgo", "Monaco": "Mónaco",
              "Slovakia": "Eslovaquia", "Estonia": "Estonia", "Latvia": "Letonia", "Lithuania": "Lituania", "Mexico": "México", "United States of America": "Estados Unidos",
              "Canada": "Canadá", "Japan": "Japón", "Thailand": "Tailandia", "Egypt": "Egipto", "Tunisia": "Túnez", "Argentina": "Argentina", "Brazil": "Brasil",
              "Colombia": "Colombia", "Peru": "Perú", "Chile": "Chile", "Cuba": "Cuba", "Dominican Rep.": "República Dominicana", "Indonesia": "Indonesia",
              "Vietnam": "Vietnam", "China": "China", "India": "India", "Australia": "Australia", "New Zealand": "Nueva Zelanda", "Cyprus": "Chipre",
              "Albania": "Albania", "Montenegro": "Montenegro", "Bosnia and Herz.": "Bosnia", "Serbia": "Serbia", "San Marino": "San Marino", "Vatican": "Vaticano"}


# ---------------------------------------------------------------- colours
def hex2rgb(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def lum(h):
    def ch(c):
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(c) for c in hex2rgb(h))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


# ---------------------------------------------------------------- topojson + map
def load_topo(path):
    T = json.load(open(path))
    sx, sy = T["transform"]["scale"]
    tx, ty = T["transform"]["translate"]
    arcs = []
    for arc in T["arcs"]:
        x = y = 0
        pts = []
        for dx, dy in arc:
            x += dx
            y += dy
            pts.append((x * sx + tx, y * sy + ty))
        arcs.append(pts)

    def ring(idx):
        out = []
        for i in idx:
            a = arcs[i] if i >= 0 else arcs[~i][::-1]
            out.extend(a if not out else a[1:])
        return out

    countries = []
    for g in T["objects"]["countries"]["geometries"]:
        name = (g.get("properties") or {}).get("name", "?")
        if g["type"] == "Polygon":
            polys = [[ring(r) for r in g["arcs"]]]
        elif g["type"] == "MultiPolygon":
            polys = [[ring(r) for r in p] for p in g["arcs"]]
        else:
            continue
        countries.append((name, polys))
    return countries


def pip(x, y, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-12) + xi:
            inside = not inside
        j = i
    return inside


def country_of(lon, lat, countries):
    for name, polys in countries:
        for p in polys:
            if p and pip(lon, lat, p[0]) and not any(pip(lon, lat, h) for h in p[1:]):
                return name
    # nearest fallback (islands / coast precision)
    best, bd = None, 1e9
    for name, polys in countries:
        for p in polys:
            for (x, y) in p[0][::7]:
                d = (x - lon) ** 2 + (y - lat) ** 2
                if d < bd:
                    best, bd = name, d
    return best if bd < 0.5 else None


def bake_map(story, lang, geo):
    places = [p for p in story.get("places", []) if p.get("lat") is not None and p.get("lon") is not None]
    if len(places) < 2:
        print("WARNING: map story needs >=2 places with lat/lon; skipped", file=sys.stderr)
        return None
    countries = load_topo(geo)
    lats = [p["lat"] for p in places]
    lons = [p["lon"] for p in places]
    la0, la1, lo0, lo1 = min(lats), max(lats), min(lons), max(lons)
    dla = max(1.0, 0.16 * (la1 - la0))
    dlo = max(1.4, 0.16 * (lo1 - lo0))
    la0, la1, lo0, lo1 = la0 - dla, la1 + dla * 1.25, lo0 - dlo, lo1 + dlo
    C = math.cos(math.radians((la0 + la1) / 2))
    target = story.get("aspect", 0.84)
    w_u, h_u = (lo1 - lo0) * C, (la1 - la0)
    if w_u / h_u < target:
        extra = (h_u * target - w_u) / C / 2
        lo0, lo1 = lo0 - extra, lo1 + extra
    else:
        extra = (w_u / target - h_u) / 2
        la0, la1 = la0 - extra, la1 + extra
    W = 347.0
    K = W / ((lo1 - lo0) * C)
    H = (la1 - la0) * K

    def px(lo, la):
        return ((lo - lo0) * C * K, (la1 - la) * K)

    m = 30
    pnames = []
    for p in places:
        c = p.get("country") or country_of(p["lon"], p["lat"], countries)
        p["_c"] = c
        if c and c not in pnames:
            pnames.append(c)
    vis_set = set(pnames)

    def ring_d(r):
        pts, inside = [], False
        for lo, la in r:
            x, y = px(lo, la)
            if -5 < x < W + 5 and -5 < y < H + 5:
                inside = True
            pts.append((max(-m, min(W + m, x)), max(-m, min(H + m, y))))
        if not inside:
            return ""
        o = [pts[0]]
        for q in pts[1:]:
            if math.hypot(q[0] - o[-1][0], q[1] - o[-1][1]) >= 0.6:
                o.append(q)
        if len(o) < 4:
            return ""
        a = sum(o[i][0] * o[(i + 1) % len(o)][1] - o[(i + 1) % len(o)][0] * o[i][1] for i in range(len(o)))
        if abs(a) / 2 < 1.2:
            return ""
        d, lx, ly = "M", 0, 0
        for i, (x, y) in enumerate(o):
            x, y = round(x, 1), round(y, 1)
            if i == 0:
                d += f"{x:g} {y:g}"
            else:
                dx, dy = round(x - lx, 1), round(y - ly, 1)
                d += ("l" if i == 1 else ("" if dx < 0 else " ")) + f"{dx:g}" + ("" if dy < 0 else " ") + f"{dy:g}"
            lx, ly = x, y
        return d + "z"

    vis, rest = [], []
    for name, polys in countries:
        d = "".join(ring_d(p[0]) for p in polys if p)
        if d:
            (vis if name in vis_set else rest).append(d)
    # labels: greedy, avoid overlaps
    pts = [px(p["lon"], p["lat"]) for p in places]
    boxes = [(x - 4, y - 4, x + 4, y + 4) for x, y in pts]
    out_places = []
    for i, p in enumerate(places):
        x, y = pts[i]
        lab = None
        if p.get("label", True):
            wtxt = len(p["name"]) * 5.4
            cands = {"right": (x + 7, y + 3, "start", x + 6, y - 6, x + 7 + wtxt, y + 5), "left": (x - 7, y + 3, "end", x - 7 - wtxt, y - 6, x - 6, y + 5),
                     "above": (x, y - 8, "middle", x - wtxt / 2, y - 17, x + wtxt / 2, y - 6), "below": (x, y + 14, "middle", x - wtxt / 2, y + 5, x + wtxt / 2, y + 16)}
            order = [p["label_pos"]] if p.get("label_pos") in cands else ["right", "left", "above", "below"]
            for k in order:
                tx, ty, anc, bx0, by0, bx1, by1 = cands[k]
                if bx0 < 2 or bx1 > W - 2 or by0 < 2 or by1 > H - 2:
                    continue
                if any(not (bx1 < b[0] or bx0 > b[2] or by1 < b[1] or by0 > b[3]) for j, b in enumerate(boxes) if j != i):
                    if not p.get("label_pos"):
                        continue
                lab = [round(tx, 1), round(ty, 1), anc]
                boxes.append((bx0, by0, bx1, by1))
                break
        out_places.append({"name": p["name"], "x": round(x, 1), "y": round(y, 1), "c": pnames.index(p["_c"]) if p["_c"] in pnames else -1, "lab": lab})
    names = story.get("country_names", {})
    disp = [names.get(c) or (COUNTRY_ES.get(c, c) if lang == "es" else c) for c in pnames]
    return {"W": round(W, 1), "H": round(H, 1), "vis": "".join(vis), "rest": "".join(rest), "places": out_places, "countries": disp}


# ---------------------------------------------------------------- photos
def walk_photos(obj):
    """Yield (container, key) for every photo reference in the stories."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "photo":
                yield obj, k, None
            elif k == "photos" and isinstance(v, list):
                for i in range(len(v)):
                    yield v, i, obj.get("layout")
            else:
                yield from walk_photos(v)
    elif isinstance(obj, list):
        for x in obj:
            yield from walk_photos(x)


def resolve_photos(content, base, out, photos_json):
    from PIL import Image, ImageOps  # noqa
    cat = {r["id"]: r for r in json.load(open(photos_json, encoding="utf-8"))} if photos_json else {}
    os.makedirs(os.path.join(out, "img"), exist_ok=True)
    big_types = {"final", "intro"}
    done = {}
    for si, st in enumerate(content["stories"]):
        for cont, key, layout in walk_photos(st):
            p = cont[key]
            if p is None:
                continue
            if isinstance(p, (int, str)) and not (isinstance(p, str) and not p.isdigit()):
                p = {"id": int(p)}
            elif isinstance(p, str):
                p = {"src": p}
            big = st.get("type") in big_types or layout in ("full", "hero", "band") or st.get("type") == "text"
            if "id" in p and "src" not in p:
                pid = int(p["id"])
                if pid not in cat:
                    raise SystemExit(f"story {si}: photo id {pid} not in photos.json")
                name = f"img/{pid:02d}.jpg"
                if name not in done or (big and not done[name]):
                    src = cat[pid]["path"]
                    im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
                    im.thumbnail((1280, 1280) if big else (1040, 1040), Image.LANCZOS)
                    im.save(os.path.join(out, name), "JPEG", quality=78, optimize=True, progressive=True)
                    done[name] = big
                p["src"] = name
            elif "src" in p:
                s = p["src"]
                ext = os.path.splitext(s)[1].lower()
                srcp = s if os.path.isabs(s) else os.path.join(base, s)
                if ext in (".jpg", ".jpeg", ".png", ".webp"):
                    dst = os.path.join(out, "img", os.path.basename(s))
                    if os.path.exists(srcp) and os.path.abspath(srcp) != os.path.abspath(dst):
                        shutil.copy2(srcp, dst)
                    p["src"] = "img/" + os.path.basename(s)
                else:  # HEIC & co -> JPEG (artifacts only accept JPEG/PNG/WebP)
                    try:
                        import pillow_heif  # type: ignore
                        pillow_heif.register_heif_opener()
                    except Exception:
                        pass
                    im = ImageOps.exif_transpose(Image.open(srcp)).convert("RGB")
                    im.thumbnail((1280, 1280), Image.LANCZOS)
                    nm = os.path.splitext(os.path.basename(s))[0] + ".jpg"
                    im.save(os.path.join(out, "img", nm), "JPEG", quality=78, optimize=True)
                    p["src"] = "img/" + nm
                if not os.path.exists(os.path.join(out, p["src"])):
                    print(f"WARNING: story {si}: image not found: {s}", file=sys.stderr)
            p.pop("id", None)
            cont[key] = p


# ---------------------------------------------------------------- build
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("content")
    ap.add_argument("--out", default="out")
    ap.add_argument("--photos", help="photos.json from photos.py scan (resolves {\"id\": n})")
    ap.add_argument("--fonts", default="google", choices=["google", "local"], help="local = copy bundled woff2 (offline use)")
    ap.add_argument("--allow-unapproved", action="store_true", help="build even if chat quotes are not approved (drafts only)")
    ap.add_argument("--draft", action="store_true", help="build even if \"_todo\" markers remain (never deliver a draft)")
    a = ap.parse_args()

    content = json.load(open(a.content, encoding="utf-8"))
    base = os.path.dirname(os.path.abspath(a.content))
    out = a.out
    os.makedirs(out, exist_ok=True)
    lang = content.get("lang", "es")
    P = LP.pack(lang)
    ui = dict(P["ui"])
    ui["weekdays_short"] = P["weekdays_short"]
    ui.update(content.get("ui", {}))
    people = content.get("people") or [{"name": "A"}, {"name": "B"}]
    people = [p if isinstance(p, dict) else {"name": p} for p in people]

    # privacy gate: chat lines must be approved one by one
    problems = []
    for i, st in enumerate(content["stories"]):
        if st.get("type") == "chat":
            for m in st.get("messages", []):
                if not m.get("approved"):
                    problems.append(f"story {i} (chat): message not approved by the user: {m.get('text', '')[:30]!r}...")
        for k in ("quote",):
            if isinstance(st.get(k), dict) and not st[k].get("approved"):
                problems.append(f"story {i}: quote not approved")
    if problems and not a.allow_unapproved:
        raise SystemExit("Refusing to build (references/privacy.md):\n  " + "\n  ".join(problems) + "\nAsk the user, set \"approved\": true, or use --allow-unapproved for a private draft.")

    # draft gate: placeholders left by make_content.py must be resolved before delivering
    todos = []
    for i, st in enumerate(content["stories"]):
        for path, v in walk_keys(st):
            if path.split(".")[-1] == "_todo":
                todos.append(f"story {i} ({st.get('type')}) {path}: {v}")
    if todos:
        msg = f"{len(todos)} \"_todo\" marker(s) left (delete each one after doing what it says):\n  " + "\n  ".join(todos[:40])
        if not a.draft:
            raise SystemExit("Refusing to build a deliverable:\n  " + msg + "\nUse --draft to build anyway for your own screenshots.")
        print("DRAFT (do not deliver): " + msg, file=sys.stderr)
    # on-screen personal data check (references/privacy.md)
    pii = re.compile(r"(?:\+?\d[\s.\-]?){9,}|\b[A-Z]{2}\d{2}(?: ?[\dA-Z]{4}){3,}|[\w.+-]+@[\w-]+\.\w+|https?://|www\.")
    for i, st in enumerate(content["stories"]):
        for path, v in walk_keys(st):
            leaf = path.split(".")[-1]
            if isinstance(v, str) and not leaf.startswith("_") and leaf not in ("src", "url", "since", "date") and pii.search(v):
                print(f"WARNING privacy: story {i} ({st.get('type')}) {path} looks like a phone/IBAN/e-mail/URL: {v[:40]!r}. Remove it unless the user asked for it.", file=sys.stderr)
    content["stories"] = [strip_private(st) for st in content["stories"]]

    # theme
    th = content.get("theme") or {}
    pal = dict(PRESETS["nuestro"])
    preset = {"original": "nuestro", "default": "nuestro"}.get(th.get("preset", "nuestro"), th.get("preset", "nuestro"))
    if preset not in PRESETS:
        print(f"WARNING: unknown theme preset {preset!r}; using \"nuestro\". Custom looks go in theme.colors / theme.fonts.", file=sys.stderr)
    pal.update(PRESETS.get(preset, {}))
    pal.update(th.get("colors", {}))
    for f, (fg, ac) in FIELDS.items():
        c1 = contrast(pal[f], pal[fg])
        if c1 < 3:
            print(f"WARNING contrast: field {f} {pal[f]} vs text {fg} {pal[fg]} = {c1:.2f}:1 (< 3:1 for big text). Adjust theme.colors.", file=sys.stderr)
    fonts = dict(FONTS)
    fonts.update(th.get("fonts", {}))
    custom_fonts = {k: v for k, v in fonts.items() if k in FONTS} != FONTS
    # body text stays in a readable face: the display font itself only if it is the default Archivo
    body = fonts.pop("body", None) or (fonts["display"] if fonts["display"] == "Archivo" else "Archivo")
    root = ":root{color-scheme:dark;" + "".join(f"--{k}:{v};" for k, v in pal.items()) + \
        "--e:cubic-bezier(.2,.8,.2,1);--eo:cubic-bezier(.22,1,.36,1);" + \
        f"--fd:'{fonts['display']}';--fs:'{fonts['serif']}';--fh:'{fonts['hand']}';--fb:'{body}'" + "}"
    if a.fonts == "local" and custom_fonts:
        print("WARNING: --fonts local only bundles the default fonts; custom theme.fonts are loaded from Google Fonts.", file=sys.stderr)
    if a.fonts == "local" and not custom_fonts:
        shutil.copytree(os.path.join(ROOT, "assets", "fonts"), os.path.join(out, "fonts"), dirs_exist_ok=True)
        links = ""
        root += ("@font-face{font-family:Archivo;src:url(fonts/archivo-latin-wdth-normal.woff2) format('woff2');font-weight:100 900;font-stretch:62% 125%;font-display:swap}"
                 "@font-face{font-family:Fraunces;font-style:italic;src:url(fonts/fraunces-latin-opsz-italic.woff2) format('woff2');font-weight:100 900;font-display:swap}"
                 "@font-face{font-family:Caveat;src:url(fonts/caveat-latin-wght-normal.woff2) format('woff2');font-weight:400 700;font-display:swap}")
    else:
        hrefs = [GOOGLE]
        if custom_fonts:
            # One request per family and per variant: a family without that weight range or
            # without italics makes Google reject the whole request, so each has a plain fallback.
            for role, f in fonts.items():
                if f == FONTS.get(role):
                    continue
                q = f.replace(" ", "+")
                var = [f"{q}:ital,wght@1,500..900", f"{q}:ital@1"] if role == "serif" else [f"{q}:wght@400..900"]
                hrefs += [f"https://fonts.googleapis.com/css2?family={v}&display=swap" for v in var + [q]]
        links = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
                 + "\n".join(f'<link href="{h}" rel="stylesheet">' for h in hrefs))

    # photos + maps
    resolve_photos(content, base, out, a.photos)
    geo = os.path.join(ROOT, "assets", "geo", "countries-50m.json")
    for st in content["stories"]:
        if st.get("type") == "map":
            st["baked"] = bake_map(st, lang, geo)

    data = {"lang": lang, "year": content.get("year", ""), "people": people, "ui": ui, "fonts": fonts,
            "music": content.get("music", {}), "auto_ms": content.get("auto_ms", 8000), "stories": content["stories"]}
    js = open(os.path.join(TPL, "blocks.js"), encoding="utf-8").read() + "\n" + open(os.path.join(TPL, "engine.js"), encoding="utf-8").read()
    css = open(os.path.join(TPL, "wrapped.css"), encoding="utf-8").read()
    title = content.get("title") or f"{people[0]['name']} & {people[1]['name']} {content.get('year', '')}".strip()
    search = content.get("search") or ({"es": "Resumen del año de una pareja contado en historias a pantalla completa que se pasan tocando: estadísticas de su chat con gráficos animados, premios de broma, un quiz, un mapa de sus viajes y fotos por meses.",
                                        "en": "A couple's year in review told as full-screen tap-through stories: animated chat statistics, joke awards, a quiz, a map of their trips and photos month by month."}.get(lang)
                                       or "A couple's year in review told as full-screen tap-through stories.")
    html = open(os.path.join(TPL, "shell.html"), encoding="utf-8").read()
    rep = {"{{LANG}}": lang, "{{TITLE}}": esc(title), "{{SEARCH}}": esc(search), "{{THEME_COLOR}}": pal["ink"], "{{FONT_LINKS}}": links,
           "{{ROOT_CSS}}": root, "{{CSS}}": css, "{{SYMBOLS}}": open(os.path.join(TPL, "symbols.svg"), encoding="utf-8").read(),
           "{{DATA}}": json.dumps(data, ensure_ascii=False).replace("</", "<\\/"), "{{JS}}": js}
    for k, v in rep.items():
        html = html.replace(k, v)
    dst = os.path.join(out, "index.html")
    open(dst, "w", encoding="utf-8").write(html)
    # out/img must hold only what the stories use (an old build may have left other photos there)
    used_imgs = {os.path.basename(v) for st in content["stories"] for pth, v in walk_keys(st) if pth.split(".")[-1] == "src" and isinstance(v, str)}
    imgdir = os.path.join(out, "img")
    for f in (os.listdir(imgdir) if os.path.isdir(imgdir) else []):
        if f not in used_imgs and os.path.abspath(out) != base:
            os.remove(os.path.join(imgdir, f))
            print(f"removed unused {os.path.join(imgdir, f)}")
    imgs = os.listdir(os.path.join(out, "img")) if os.path.isdir(os.path.join(out, "img")) else []
    bad = [f for f in imgs if not f.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))]
    size = sum(os.path.getsize(os.path.join(out, "img", f)) for f in imgs)
    print(f"wrote {dst} ({len(html) // 1024} KB) + {len(imgs)} images ({size // 1024} KB); {len(content['stories'])} stories: " + ", ".join(s["type"] for s in content["stories"]))
    if bad:
        print(f"WARNING: unsupported image formats for artifacts: {bad}", file=sys.stderr)


def walk_keys(o, path=""):
    """Yield (dotted path, value) for every leaf of a story."""
    if isinstance(o, dict):
        for k, v in o.items():
            yield from walk_keys(v, f"{path}.{k}" if path else k)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from walk_keys(v, f"{path}[{i}]")
    else:
        yield path, o


def strip_private(o):
    """Drop "_notes" (keys starting with "_") so working notes never ship inside the HTML."""
    if isinstance(o, dict):
        return {k: strip_private(v) for k, v in o.items() if not k.startswith("_")}
    if isinstance(o, list):
        return [strip_private(v) for v in o]
    return o


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


if __name__ == "__main__":
    main()
