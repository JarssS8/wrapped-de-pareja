#!/usr/bin/env python3
"""Photo tools for the couple Wrapped.

  scan    Catalogue a folder of photos organised in sub-folders "<place> <month>"
          (e.g. "lisboa abril", "vienna november", "2026-08 fiestas pueblo").
          Reads EXIF date/GPS when present, converts HEIC, writes thumbnails and
          NUMBERED CONTACT SHEETS (one per folder + an overview) so the agent can
          LOOK at the photos and choose by id.
  export  Resize chosen ids to <=1280 px (or --max) JPEG q78 into an img/ folder.
  crop    Preview how a photo is cropped in a slot of a given aspect ratio with a
          CSS object-position (draws the visible window), to check faces/heads.

Examples
  python3 photos.py scan ~/Fotos/wrapped --out work/photos.json --thumbs work/thumbs --sheets work/sheets
  python3 photos.py export --photos work/photos.json --ids 3,7,12 --big 3 --out out/img
  python3 photos.py crop --photos work/photos.json --id 7 --ratio 0.62 --pos "50% 20%" --out work/crop_7.jpg

Folder names are the reliable source of place + month: exported/WhatsApp-ed
photos often lose EXIF. Files directly in the root folder get place "" and the
EXIF month (if any).
"""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import langpacks as LP  # noqa: E402

from PIL import Image, ImageDraw, ImageFont, ImageOps  # noqa: E402

try:
    import pillow_heif  # type: ignore

    pillow_heif.register_heif_opener()
    HEIF = True
except Exception:  # pragma: no cover
    HEIF = False

EXTS = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif", ".tif", ".tiff", ".bmp", ".gif"}


def parse_folder(name):
    """'lisboa abril' -> ('Lisboa', 4, None); '2026-08 fiestas pueblo' -> ('Fiestas pueblo', 8, 2026)."""
    n = name.strip()
    year = month = None
    m = re.search(r"\b(20\d{2})[-_. ](\d{1,2})\b", n)
    if m:
        year, month = int(m.group(1)), int(m.group(2))
        n = (n[: m.start()] + " " + n[m.end():]).strip()
    toks = re.split(r"[\s_\-]+", n)
    rest = []
    # full month names first, abbreviations only if no full name found
    full = [i for i, t in enumerate(toks) if any(t.lower() in p["months"] for p in LP.PACKS.values()) or any(t.lower() in p.get("month_aliases", {}) and len(t) > 4 for p in LP.PACKS.values())]
    idx = full[0] if full else None
    if idx is None and month is None:
        for i, t in enumerate(toks):
            if LP.month_from_word(t):
                idx = i
                break
    for i, t in enumerate(toks):
        if i == idx and month is None:
            month = LP.month_from_word(t)
            continue
        if re.fullmatch(r"20\d{2}", t) and year is None:
            year = int(t)
            continue
        rest.append(t)
    place = " ".join(rest).strip()
    return (place[:1].upper() + place[1:]) if place else "", month, year


def dms(v, ref):
    d, m, s = [float(x) for x in v]
    r = d + m / 60 + s / 3600
    return -r if ref in ("S", "W") else r


def read_exif(im):
    date = lat = lon = model = None
    try:
        ex = im.getexif()
        date = ex.get_ifd(0x8769).get(0x9003) or ex.get(0x9003) or ex.get(0x0132)
        g = ex.get_ifd(0x8825)
        if g and 2 in g and 4 in g:
            lat, lon = dms(g[2], g.get(1)), dms(g[4], g.get(3))
        model = ex.get(0x0110)
    except Exception:
        pass
    if isinstance(date, bytes):
        date = date.decode(errors="ignore")
    return (str(date).strip() if date else None), lat, lon, (str(model) if model else None)


def font(size):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/Library/Fonts/Arial Bold.ttf",
              "C:/Windows/Fonts/arialbd.ttf", "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf"]:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def scan(a):
    root = os.path.expanduser(a.root)
    entries = []
    for dirpath, dirs, files in os.walk(root):
        dirs.sort()
        rel = os.path.relpath(dirpath, root)
        folder = "" if rel == "." else rel.split(os.sep)[0]
        for fn in sorted(files):
            if os.path.splitext(fn)[1].lower() in EXTS and not fn.startswith("."):
                entries.append((folder, os.path.join(dirpath, fn)))
    if not entries:
        sys.exit(f"No photos found in {root}")

    def mkey(e):
        place, month, year = parse_folder(e[0]) if e[0] else ("", 99, None)
        return ((year or 0), month or 99, e[0], e[1])

    entries.sort(key=mkey)
    os.makedirs(a.thumbs, exist_ok=True)
    rows = []
    for i, (folder, path) in enumerate(entries):
        place, month, year = parse_folder(folder) if folder else ("", None, None)
        row = {"id": i, "folder": folder, "place": place, "month": month, "year": year, "path": os.path.abspath(path)}
        try:
            im = Image.open(path)
            date, lat, lon, model = read_exif(im)
            im = ImageOps.exif_transpose(im).convert("RGB")
            w, h = im.size
            if not month and date and re.match(r"\d{4}:\d{2}", date):
                row["month"] = int(date[5:7])
                row["month_source"] = "exif"
            elif month:
                row["month_source"] = "folder"
            row.update(date=date, lat=lat, lon=lon, model=model, w=w, h=h,
                       orient="portrait" if h > w * 1.08 else "landscape" if w > h * 1.08 else "square")
            im.thumbnail((480, 480))
            tn = os.path.join(a.thumbs, f"{i:03d}.jpg")
            im.save(tn, quality=82)
            row["thumb"] = os.path.abspath(tn)
        except Exception as ex:  # HEIC without pillow_heif, corrupt files...
            row["error"] = str(ex)
            if path.lower().endswith((".heic", ".heif")) and not HEIF:
                row["error"] += " (pip install pillow-heif to read HEIC)"
        rows.append(row)
    json.dump(rows, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    sheets(rows, a.sheets)
    groups = {}
    for r in rows:
        groups.setdefault(r["folder"], []).append(r)
    print(f"{len(rows)} photos in {len(groups)} folders -> {a.out}")
    for f, rs in groups.items():
        r0 = rs[0]
        gps = sum(1 for r in rs if r.get("lat"))
        ex = sum(1 for r in rs if r.get("date"))
        err = sum(1 for r in rs if r.get("error"))
        print(f"  [{rs[0]['id']:>3}-{rs[-1]['id']:>3}] {f or '(root)'} -> place={r0['place']!r} month={r0.get('month')} | exif date {ex}/{len(rs)} gps {gps}/{len(rs)}" + (f" ERRORS {err}" if err else ""))
    print(f"Contact sheets in {a.sheets}/ - open them and pick photos by the big number.")


def sheets(rows, outdir, cols=4, cell=300):
    os.makedirs(outdir, exist_ok=True)
    groups = {}
    for r in rows:
        groups.setdefault(r["folder"] or "_root", []).append(r)
    f_big, f_small, f_title = font(30), font(15), font(26)

    def make(rs, title, path):
        n = len(rs)
        rws = (n + cols - 1) // cols
        W, H = cols * (cell + 8) + 8, 50 + rws * (cell + 30) + 8
        sh = Image.new("RGB", (W, H), (27, 14, 7))
        d = ImageDraw.Draw(sh)
        d.text((10, 10), title, fill=(255, 246, 238), font=f_title)
        for k, r in enumerate(rs):
            x, y = 8 + (k % cols) * (cell + 8), 50 + (k // cols) * (cell + 30)
            d.rectangle([x, y, x + cell, y + cell], fill=(60, 45, 35))
            if r.get("thumb"):
                t = Image.open(r["thumb"])
                t.thumbnail((cell, cell))
                sh.paste(t, (x + (cell - t.width) // 2, y + (cell - t.height) // 2))
            lab = str(r["id"])
            d.rounded_rectangle([x + 4, y + 4, x + 18 + 19 * len(lab), y + 42], 8, fill=(242, 238, 59))
            d.text((x + 11, y + 7), lab, fill=(27, 14, 7), font=f_big)
            info = f"{(r.get('date') or 'no EXIF')[:10]} · {r.get('orient', '?')}" + (" · GPS" if r.get("lat") else "")
            d.text((x + 2, y + cell + 6), info, fill=(255, 246, 238), font=f_small)
        sh.save(path, quality=86)

    for k, (f, rs) in enumerate(groups.items()):
        safe = re.sub(r"[^\w-]+", "_", f)[:40]
        for part in range(0, len(rs), 24):
            make(rs[part:part + 24], f"{f}  (ids {rs[part]['id']}-{rs[min(len(rs), part + 24) - 1]['id']})", os.path.join(outdir, f"sheet_{k:02d}_{safe}_{part // 24}.jpg"))
    allr = [r for r in rows]
    for part in range(0, len(allr), 48):
        make(allr[part:part + 48], f"Todas / all (ids {allr[part]['id']}-{allr[min(len(allr), part + 48) - 1]['id']})", os.path.join(outdir, f"overview_{part // 48}.jpg"))


def load(photos):
    return {r["id"]: r for r in json.load(open(photos, encoding="utf-8"))}


def export_one(r, dst, mx, q=78):
    im = ImageOps.exif_transpose(Image.open(r["path"])).convert("RGB")
    im.thumbnail((mx, mx), Image.LANCZOS)
    im.save(dst, "JPEG", quality=q, optimize=True, progressive=True)
    return im.size


def img_name(i):
    return f"{int(i):02d}.jpg"


def export(a):
    P = load(a.photos)
    ids = [int(x) for x in re.split(r"[,\s]+", a.ids.strip()) if x]
    big = {int(x) for x in re.split(r"[,\s]+", a.big.strip()) if x} if a.big else set()
    os.makedirs(a.out, exist_ok=True)
    for i in ids:
        if i not in P:
            print(f"  id {i} not in catalogue", file=sys.stderr)
            continue
        size = export_one(P[i], os.path.join(a.out, img_name(i)), a.max if i in big else a.small)
        print(f"  {img_name(i)} {size}")


def crop(a):
    P = load(a.photos)
    r = P[a.id]
    im = ImageOps.exif_transpose(Image.open(r["path"])).convert("RGB")
    im.thumbnail((900, 900))
    W, H = im.size
    px, py = [float(v.strip().rstrip("%")) / 100 for v in a.pos.split()[:2]]
    # object-fit: cover -> visible window with aspect = ratio (w/h)
    if W / H > a.ratio:
        vh, vw = H, H * a.ratio
    else:
        vw, vh = W, W / a.ratio
    x0, y0 = (W - vw) * px, (H - vh) * py
    shade = Image.new("RGBA", im.size, (0, 0, 0, 150))
    d = ImageDraw.Draw(shade)
    d.rectangle([x0, y0, x0 + vw, y0 + vh], fill=(0, 0, 0, 0), outline=(242, 238, 59, 255), width=4)
    out = Image.alpha_composite(im.convert("RGBA"), shade).convert("RGB")
    out.save(a.out, quality=85)
    print(f"wrote {a.out}  (visible window {int(vw)}x{int(vh)} of {W}x{H})")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("scan")
    s.add_argument("root")
    s.add_argument("--out", default="photos.json")
    s.add_argument("--thumbs", default="thumbs")
    s.add_argument("--sheets", default="sheets")
    e = sp.add_parser("export")
    e.add_argument("--photos", required=True)
    e.add_argument("--ids", required=True)
    e.add_argument("--big", default="", help="ids exported at --max (hero/full-bleed photos)")
    e.add_argument("--max", type=int, default=1280)
    e.add_argument("--small", type=int, default=1040)
    e.add_argument("--out", default="img")
    c = sp.add_parser("crop")
    c.add_argument("--photos", required=True)
    c.add_argument("--id", type=int, required=True)
    c.add_argument("--ratio", type=float, required=True, help="slot width/height, e.g. 0.62 for a tall arch")
    c.add_argument("--pos", default="50% 50%")
    c.add_argument("--out", default="crop.jpg")
    a = ap.parse_args()
    {"scan": scan, "export": export, "crop": crop}[a.cmd](a)


if __name__ == "__main__":
    main()
