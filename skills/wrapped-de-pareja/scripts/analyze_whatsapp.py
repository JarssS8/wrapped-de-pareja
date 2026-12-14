#!/usr/bin/env python3
"""Analyse a 2-person WhatsApp export (.txt) and write stats.json.

Handles iOS ("[d/m/yy, H:MM:SS] Name: text") and Android ("d/m/yy, H:MM - Name: text")
exports, 12h/24h clocks, 2/4-digit years, multi-line messages, invisible marks
(U+200E, U+202F, NBSP), captions before media markers, edited/deleted markers,
calls and media placeholders in Spanish and English (see langpacks.py).

Usage
  python3 analyze_whatsapp.py chat.txt --out work/stats.json --year 2026 \
      --names "Ana 🌸=Ana" --names "Leo García=Leo" \
      [--from 2025-11-07 --to 2026-12-31] [--lang auto|es|en] [--date-order auto|dmy|mdy] \
      [--exclude 2026-03-01:2026-03-20 ...] [--keyword Lisboa --keyword peque] \
      [--quotes work/quotes_candidates.json] [--gap-days 7] [--list-senders]

Privacy: stats.json holds counts only, except `firsts`/`first_message` which hold
dates + sender. Message texts go ONLY to the quotes candidates file, which every
quote must be approved from by the user before use (references/privacy.md).
"""
import argparse
import collections
import datetime as dt
import json
import os
import re
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import langpacks as LP  # noqa: E402

try:
    import emoji as _emoji  # optional, better emoji detection
except Exception:  # pragma: no cover
    _emoji = None

INVIS = dict.fromkeys(map(ord, "‎‏‪‫‬‭‮﻿"), None)
TIME = r"(\d{1,2})[:.](\d{2})(?:[:.](\d{2}))?(?:[\s  ]?([AaPp])\.?\s?[Mm]\.?)?"
DATE = r"(\d{1,4})[/.\-](\d{1,2})[/.\-](\d{1,4})"
IOS = re.compile(r"^\[" + DATE + r",?\s" + TIME + r"\]\s([^:]{1,80}?):\s?(.*)$")
AND = re.compile(r"^" + DATE + r",?\s" + TIME + r"\s[-–]\s([^:]{1,80}?):\s(.*)$")
AND_SYS = re.compile(r"^" + DATE + r",?\s" + TIME + r"\s[-–]\s(.*)$")
EMOJI_RX = re.compile("[\U0001F1E6-\U0001F1FF]{2}|[\U0001F300-\U0001FAFF☀-➿⭐❤❣♥][️\U0001F3FB-\U0001F3FF‍\U0001F300-\U0001FAFF♀♂❤]*")
URL = re.compile(r"https?://\S+|www\.\S+")
WORD = re.compile(r"[a-záéíóúñüçàèìòùâêîôûäëïöß]+(?:'[a-z]+)?")
SENSITIVE_TEXT = re.compile(r"\d{6,}|(?:\+?\d[\s.\-]?){9,}|[A-Z]{2}\d{2}[ \d]{10,}|@\w+\.\w+|https?://|www\.", re.I)


GROUP_MSG = ("GROUP CHAT? {n} different senders found. This skill is for COUPLES: ask for the export of the 1-to-1 chat\n"
             "between the two people. Only if it really is their private chat (e.g. one of them changed number or\n"
             "contact name, so the same person shows up twice) map every name of the two people with\n"
             "--names \"Old name=Ana\" --names \"New name=Ana\" --names \"Other=Leo\"; unmapped senders are ignored.")


def norm(line):
    return line.translate(INVIS).replace(" ", " ").replace(" ", " ").rstrip("\r\n")


def parse(path, date_order="auto"):
    raw_lines = open(path, encoding="utf-8-sig", errors="replace").read().splitlines()
    rows, cur, fmt = [], None, collections.Counter()
    for raw in raw_lines:
        line = norm(raw)
        m = IOS.match(line)
        kind = "ios"
        if not m:
            m = AND.match(line)
            kind = "android"
        if m:
            g = m.groups()
            fmt[kind] += 1
            cur = {"d": g[:3], "t": g[3:7], "who": g[7].strip(), "text": g[8], "mark": "\u200e" in raw}
            rows.append(cur)
            continue
        ms = AND_SYS.match(line)
        if ms and not line.startswith(" "):
            fmt["android"] += 1
            cur = None  # system line without sender (Android): skip
            continue
        if cur is not None:
            cur["text"] += "\n" + line
    if not rows:
        sys.exit("No messages recognised. Is this a WhatsApp .txt export?")
    # decide date order
    a = [int(r["d"][0]) for r in rows]
    b = [int(r["d"][1]) for r in rows]
    ymd = max(a) > 31
    order = date_order
    if order == "auto":
        if ymd:
            order = "ymd"
        elif max(a) > 12 and max(b) <= 12:
            order = "dmy"
        elif max(b) > 12 and max(a) <= 12:
            order = "mdy"
        else:
            order = "dmy"
    msgs = []
    for r in rows:
        x, y, z = (int(v) for v in r["d"])
        if order == "ymd":
            Y, M, D = x, y, z
        elif order == "mdy":
            M, D, Y = x, y, z
        else:
            D, M, Y = x, y, z
        if Y < 100:
            Y += 2000
        h, mi, s, ap = r["t"]
        h, mi, s = int(h), int(mi), int(s or 0)
        if ap:
            ap = ap.lower()
            if ap == "p" and h < 12:
                h += 12
            if ap == "a" and h == 12:
                h = 0
        try:
            ts = dt.datetime(Y, M, D, h, mi, s)
        except ValueError:
            continue
        if not r["text"].strip():
            continue  # iOS album header ("Name:" with nothing after it), not a message
        msgs.append({"ts": ts, "who": r["who"], "text": r["text"].strip(), "mark": r["mark"]})
    msgs.sort(key=lambda m: m["ts"])
    return msgs, ("ios" if fmt["ios"] >= fmt["android"] else "android"), order


def compile_rules():
    packs = list(LP.PACKS.values())
    rules = {
        "media": LP.all_media_markers(),
        "deleted": [d for p in packs for d in p["deleted"]],
        "edited": [d for p in packs for d in p["edited"]],
        "call": [re.compile(r, re.I) for p in packs for r in p["call"]],
        "video_call": [re.compile(r, re.I) for p in packs for r in p["video_call"]],
        "missed_call": [re.compile(r, re.I) for p in packs for r in p["missed_call"]],
        "location": [re.compile(r, re.I) for p in packs for r in p["location"]],
        "poll": [re.compile(r, re.I) for p in packs for r in p["poll"]],
        "system": [s for p in packs for s in p["system"]],
        "attached": [s for p in packs for s in p["attached"]],
    }
    return rules


EXT = {"image": ("jpg", "jpeg", "png", "webp", "heic"), "video": ("mp4", "mov", "3gp"), "audio": ("opus", "ogg", "m4a", "mp3", "aac"),
       "sticker": ("webp",), "document": ("pdf", "doc", "docx", "xls", "xlsx", "ppt", "pptx", "txt", "zip")}


def classify(m, R):
    t = m["text"]
    tl = t.lower().strip()
    m["edited"] = False
    for e in R["edited"]:
        if tl.endswith(e):
            m["edited"] = True
            t = t[: len(t) - len(e)].rstrip()
            tl = t.lower().strip()
            break
    m["clean"] = t
    m["caption"] = ""
    m["call_sec"] = 0
    if m["mark"] and len(tl) < 140 and any(s in tl for s in R["system"]):
        return "system"
    if any(tl == d or tl == d + "." or (tl.startswith(d) and len(tl) < len(d) + 3) for d in R["deleted"]):
        return "deleted"
    for kind, mk in R["media"]:
        if tl.endswith(mk) or tl == mk:
            m["caption"] = t[: len(t) - len(mk)].strip()
            return kind
    for a in R["attached"]:
        if a in tl:
            ext = tl.split(a)[0].strip().rsplit(".", 1)[-1]
            if "stk" in tl[:6] or tl.startswith("stk-"):
                return "sticker"
            for k, exts in EXT.items():
                if ext in exts:
                    return k
            return "media"
    if len(tl) < 80:
        dur = re.search(r"(\d+)\s*(h|min|s)\b", tl)
        sec = 0
        if dur:
            sec = int(dur.group(1)) * {"h": 3600, "min": 60, "s": 1}[dur.group(2)]
        if any(r.search(tl) for r in R["missed_call"]) and (tl.startswith(("llamada", "videollamada", "missed", "voice", "video call")) or len(tl) < 40):
            return "missed_call"
        if any(r.search(tl) for r in R["video_call"]):
            m["call_sec"] = sec
            return "video_call"
        if any(r.search(tl) for r in R["call"]):
            m["call_sec"] = sec
            return "call"
    if any(r.search(tl) for r in R["location"]):
        return "location"
    if any(r.search(tl) for r in R["poll"]):
        return "poll"
    return "text"


def words(t):
    t = URL.sub(" ", t.lower())
    return WORD.findall(t)


def emojis_in(t):
    if _emoji is not None:
        return [e["emoji"] for e in _emoji.emoji_list(t)]
    return EMOJI_RX.findall(t)


def fmt_date(d):
    return d.isoformat() if d else None


def compute(sub, people, P, keywords, excl=()):
    """Statistics for a list of classified messages of the two people."""
    out = {}
    A, B = people
    texts = [m for m in sub if m["kind"] == "text"]
    out["total"] = len(sub)
    out["per_person"] = {p: sum(1 for m in sub if m["who"] == p) for p in people}
    kinds = sorted({m["kind"] for m in sub})
    out["kinds"] = {p: {k: sum(1 for m in sub if m["who"] == p and m["kind"] == k) for k in kinds} for p in people}
    out["edited"] = {p: sum(1 for m in sub if m["who"] == p and m["edited"]) for p in people}
    out["words"] = {p: sum(len(words(m["clean"])) for m in texts if m["who"] == p) for p in people}
    out["chars"] = {p: sum(len(m["clean"]) for m in texts if m["who"] == p) for p in people}
    out["questions"] = {p: sum(m["clean"].count("?") for m in texts if m["who"] == p) for p in people}
    calls = [m for m in sub if m["kind"] in ("call", "video_call")]
    out["calls"] = {"count": {p: sum(1 for m in calls if m["who"] == p) for p in people},
                    "video": {p: sum(1 for m in calls if m["who"] == p and m["kind"] == "video_call") for p in people},
                    "missed": {p: sum(1 for m in sub if m["who"] == p and m["kind"] == "missed_call") for p in people},
                    "minutes_total": round(sum(m["call_sec"] for m in calls) / 60),
                    "longest_min": round(max([m["call_sec"] for m in calls] or [0]) / 60)}
    days = collections.Counter(m["ts"].date() for m in sub)
    out["days_active"] = len(days)
    if sub:
        span = (sub[-1]["ts"].date() - sub[0]["ts"].date()).days + 1
        out["span_days"] = span
        out["avg_per_active_day"] = round(len(sub) / max(1, len(days)), 1)
        out["avg_per_calendar_day"] = round(len(sub) / max(1, span), 1)
    out["per_month"] = dict(sorted(collections.Counter(m["ts"].strftime("%Y-%m") for m in sub).items()))
    out["per_month_person"] = {p: dict(sorted(collections.Counter(m["ts"].strftime("%Y-%m") for m in sub if m["who"] == p).items())) for p in people}
    out["per_weekday"] = [sum(1 for m in sub if m["ts"].weekday() == i) for i in range(7)]
    out["per_hour"] = [sum(1 for m in sub if m["ts"].hour == h) for h in range(24)]
    out["per_hour_person"] = {p: [sum(1 for m in sub if m["who"] == p and m["ts"].hour == h) for h in range(24)] for p in people}
    top = [(d, c) for d, c in days.most_common(40) if not any(x <= d <= y for x, y in excl)][:10]  # never spotlight a day of an excluded period
    out["top_days"] = [[fmt_date(d), c] for d, c in top]
    if top:
        rd, rc = top[0]
        out["record_day"] = {"date": fmt_date(rd), "count": rc,
                             "per_person": {p: sum(1 for m in sub if m["who"] == p and m["ts"].date() == rd) for p in people},
                             "seconds_per_message": round(86400 / rc) if rc else None}
        months5 = collections.Counter(d.strftime("%Y-%m") for d, _ in top[:5])
        out["top5_days_month"] = months5.most_common(1)[0] if months5 else None
    # streak + longest silence
    ds = sorted(days)
    best, curr, bstart, cstart, bend = (1, 1, ds[0], ds[0], ds[0]) if ds else (0, 0, None, None, None)
    gap_best = (0, None, None)
    for a, b in zip(ds, ds[1:]):
        if (b - a).days == 1:
            curr += 1
            if curr > best:
                best, bstart, bend = curr, cstart, b
        else:
            curr, cstart = 1, b
            if (b - a).days - 1 > gap_best[0]:
                gap_best = ((b - a).days - 1, a, b)
    out["streak"] = {"days": best, "start": fmt_date(bstart), "end": fmt_date(bend)}
    out["longest_silence_days"] = {"days": gap_best[0], "after": fmt_date(gap_best[1]), "until": fmt_date(gap_best[2])}
    # emojis
    ec = {p: collections.Counter() for p in people}
    for m in texts:
        for e in emojis_in(m["clean"]):
            ec[m["who"]][e] += 1
    out["emojis_total"] = {p: sum(ec[p].values()) for p in people}
    out["top_emojis"] = {p: ec[p].most_common(10) for p in people}
    out["top_emojis_all"] = (ec[A] + ec[B]).most_common(15)
    # words, laughs
    laugh_rx = {k: re.compile(r"^(?:" + v + r")$") for k, v in P["laughs"].items()}
    for code, pk in LP.PACKS.items():
        for k, v in pk["laughs"].items():
            laugh_rx.setdefault(k, re.compile(r"^(?:" + v + r")$"))
    wc = {p: collections.Counter() for p in people}
    lc = {p: collections.Counter() for p in people}
    longest = {p: "" for p in people}
    for m in texts:
        for w in words(m["clean"]):
            style = None
            if len(w) >= 3 or w in ("xd", "lol"):
                for k, rx in laugh_rx.items():
                    if rx.match(w) and (len(w) >= 4 or k in ("xd", "lol")):
                        style = k
                        break
            if style:
                lc[m["who"]][style] += 1
                if len(w) > len(longest[m["who"]]):
                    longest[m["who"]] = w
                continue
            if len(w) < 3 or w in P["stop"]:
                continue
            wc[m["who"]][w] += 1
    out["top_words"] = {p: wc[p].most_common(40) for p in people}
    out["top_words_all"] = (wc[A] + wc[B]).most_common(60)
    out["laughs"] = {p: {"total": sum(lc[p].values()), "styles": dict(lc[p].most_common()),
                         "main_style": lc[p].most_common(1)[0][0] if lc[p] else None,
                         "main_style_share": round(lc[p].most_common(1)[0][1] / sum(lc[p].values()), 2) if lc[p] else None,
                         "longest_chars": len(longest[p])} for p in people}
    # phrases
    out["phrases"] = {}
    for key, (label, rx) in P["phrases"].items():
        r = re.compile(rx, re.I)
        out["phrases"][key] = {"label": label, **{p: sum(len(r.findall(m["clean"])) for m in texts if m["who"] == p) for p in people}}
    # keywords (places, inside jokes...) given by the user
    out["keywords"] = {}
    for kw in keywords:
        r = re.compile(r"\b" + re.escape(kw.lower()) + r"\b", re.I)
        out["keywords"][kw] = {p: sum(1 for m in texts if m["who"] == p and r.search(m["clean"])) for p in people}
    # who opens the day (first message at/after 05:00)
    opens = collections.Counter()
    byday = collections.defaultdict(list)
    for m in sub:
        byday[m["ts"].date()].append(m)
    for d, ms in byday.items():
        ms = [x for x in ms if x["ts"].hour >= 5]
        if ms:
            opens[ms[0]["who"]] += 1
    out["opens_the_day"] = {p: opens[p] for p in people}
    # conversation starters (gap > 3 h) and response times
    starts = collections.Counter()
    resp = {p: [] for p in people}
    prev = None
    for m in sub:
        if prev is None or (m["ts"] - prev["ts"]).total_seconds() > 3 * 3600:
            starts[m["who"]] += 1
        elif prev["who"] != m["who"]:
            dlt = (m["ts"] - prev["ts"]).total_seconds()
            if 0 <= dlt < 3 * 3600:
                resp[m["who"]].append(dlt)
        prev = m
    out["starts_conversations"] = {p: starts[p] for p in people}
    out["reply_median_sec"] = {p: round(statistics.median(v)) if v else None for p, v in resp.items()}
    out["reply_mean_min"] = {p: round(sum(v) / len(v) / 60, 1) if v else None for p, v in resp.items()}
    out["night_0_5"] = {p: sum(1 for m in sub if m["who"] == p and m["ts"].hour < 5) for p in people}
    out["night_3_5_total"] = sum(1 for m in sub if 3 <= m["ts"].hour < 5)
    lm = {}
    for p in people:
        mine = [m for m in texts if m["who"] == p]
        if mine:
            x = max(mine, key=lambda m: len(m["clean"]))
            lm[p] = {"chars": len(x["clean"]), "date": fmt_date(x["ts"].date())}
    out["longest_message"] = lm
    out["double_texts"] = {p: 0 for p in people}
    for a, b in zip(sub, sub[1:]):
        if a["who"] == b["who"] and (b["ts"] - a["ts"]).total_seconds() > 1800 and (b["ts"] - a["ts"]).total_seconds() < 6 * 3600:
            out["double_texts"][a["who"]] += 1
    return out


def find_gaps(msgs, gap_days):
    gaps = []
    for a, b in zip(msgs, msgs[1:]):
        d = (b["ts"] - a["ts"]).days
        if d >= gap_days:
            gaps.append({"from": a["ts"].date().isoformat(), "to": b["ts"].date().isoformat(), "days": d})
    return gaps


def candidates(msgs, people, P, excl, limit=80):
    """Candidate quotes (NOT approved). Love/funny/short lines spread across months."""
    rx = [re.compile(v[1], re.I) for k, v in P["phrases"].items() if k in ("love_strong", "love", "miss_you", "my_life", "cute", "darling")]
    pool = collections.defaultdict(list)
    for i, m in enumerate(msgs):
        if m["kind"] != "text" or m["who"] not in people:
            continue
        t = m["clean"]
        if not (12 <= len(t) <= 150) or "\n" in t or SENSITIVE_TEXT.search(t):
            continue
        if any(a <= m["ts"].date() <= b for a, b in excl):
            continue
        reason = None
        if any(r.search(t) for r in rx):
            reason = "love"
        elif re.search(r"(?:ja){3,}|(?:ha){3,}|xd|lol|😂|🤣", t, re.I):
            reason = "funny"
        elif t.endswith("?") and len(t) > 25:
            reason = "question"
        if reason:
            pool[m["ts"].strftime("%Y-%m")].append({"id": i, "ts": m["ts"].isoformat(timespec="minutes"), "who": m["who"], "text": t, "reason": reason, "approved": False})
    out = []
    keys = sorted(pool)
    k = 0
    while len(out) < limit and any(pool.values()):
        key = keys[k % len(keys)]
        if pool[key]:
            lst = pool[key]
            out.append(lst.pop(len(lst) // 2))
        k += 1
        if k > limit * 50:
            break
    return sorted(out, key=lambda x: x["ts"])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("chat")
    ap.add_argument("--out", default="stats.json")
    ap.add_argument("--year", type=int)
    ap.add_argument("--from", dest="dfrom")
    ap.add_argument("--to", dest="dto")
    ap.add_argument("--names", action="append", default=[], help='"Contact name=Short" (substring match ok)')
    ap.add_argument("--lang", default="auto")
    ap.add_argument("--date-order", default="auto", choices=["auto", "dmy", "mdy", "ymd"])
    ap.add_argument("--exclude", action="append", default=[], help="sensitive range YYYY-MM-DD:YYYY-MM-DD (no quotes from it)")
    ap.add_argument("--keyword", action="append", default=[])
    ap.add_argument("--quotes", help="write candidate quotes here (for user approval)")
    ap.add_argument("--first-messages", type=int, default=6, help="how many opening messages go to the quotes file")
    ap.add_argument("--gap-days", type=int, default=7)
    ap.add_argument("--list-senders", action="store_true")
    a = ap.parse_args()

    msgs, fmt, order = parse(a.chat, a.date_order)
    R = compile_rules()
    for m in msgs:
        m["kind"] = classify(m, R)
    senders = collections.Counter(m["who"] for m in msgs if m["kind"] != "system")
    # --names "Contact=Short": exact match first, then substring. Several contacts may map to
    # the same short name (a number change shows one person under two names).
    mapping = {}
    for spec in a.names:
        k, _, v = spec.partition("=")
        k, v = k.strip(), v.strip()
        if not k or not v:
            continue
        hit = [s for s in senders if s == k] or [s for s in senders if k.lower() in s.lower()]
        for s in hit:
            mapping.setdefault(s, v)
    is_group = len(senders) > 2
    if a.list_senders:
        for s, c in senders.most_common():
            print(f"{c:7d}  {s}")
        if is_group:
            print(GROUP_MSG.format(n=len(senders)))
        elif len(senders) == 2:
            print("OK: two senders, a 1-to-1 chat.")
        return
    if len(senders) < 2:
        sys.exit("Only one sender found. This needs the 1-to-1 chat of the couple (both people writing).")
    if is_group:
        if len(set(mapping.values())) != 2:
            sys.exit(GROUP_MSG.format(n=len(senders)) + "\nSenders: " + ", ".join(f"{s!r} ({c})" for s, c in senders.most_common(8)))
        ignored = [s for s in senders if s not in mapping]
        print(f"NOTE: {len(senders)} sender names; using the ones mapped with --names: {mapping}. Ignored: {ignored}", file=sys.stderr)
    else:
        for s in senders:
            if s not in mapping:
                clean = re.sub(r"[^\w\s'-]", "", s).strip() or s
                mapping[s] = clean.split()[0][:14]
        if len(set(mapping.values())) != 2:
            sys.exit(f"The two people need two different display names; got {mapping}. Fix --names.")
    people = list(dict.fromkeys(mapping[s] for s, _ in senders.most_common() if s in mapping))
    raw_people = [s for s, _ in senders.most_common() if s in mapping]
    msgs = [m for m in msgs if m["kind"] != "system" and m["who"] in mapping]
    for m in msgs:
        m["who"] = mapping[m["who"]]
    people = sorted(people, key=lambda p: -sum(1 for m in msgs if m["who"] == p))

    lang = a.lang
    if lang == "auto":
        lang = LP.detect_language([m["clean"] for m in msgs if m["kind"] == "text"])
    P = LP.pack(lang)

    excl = []
    for e in a.exclude:
        x, _, y = e.partition(":")
        excl.append((dt.date.fromisoformat(x), dt.date.fromisoformat(y or x)))

    if a.year:
        f, t = dt.date(a.year, 1, 1), dt.date(a.year, 12, 31)
        label = str(a.year)
    else:
        f = dt.date.fromisoformat(a.dfrom) if a.dfrom else msgs[0]["ts"].date()
        t = dt.date.fromisoformat(a.dto) if a.dto else msgs[-1]["ts"].date()
        label = f"{f.isoformat()}..{t.isoformat()}"
    sub = [m for m in msgs if f <= m["ts"].date() <= t]
    if not sub:
        sys.exit(f"No messages between {f} and {t}. The chat covers {msgs[0]['ts'].date()} .. {msgs[-1]['ts'].date()} "
                 f"(date order read as {order}; try --date-order, --year or --from/--to).")

    def in_excl(m):
        return any(x <= m["ts"].date() <= y for x, y in excl)

    firsts = {}
    for key in ("love_strong", "love", "pet", "miss_you", "my_life"):
        if key not in P["phrases"]:
            continue
        r = re.compile(P["phrases"][key][1], re.I)
        for m in msgs:
            if m["kind"] == "text" and r.search(m["clean"]) and not in_excl(m):
                firsts[key] = {"ts": m["ts"].isoformat(timespec="minutes"), "who": m["who"], "label": P["phrases"][key][0]}
                break

    res = {
        "meta": {"source": os.path.basename(a.chat), "format": fmt, "date_order": order, "lang": lang,
                 "raw_senders": raw_people, "names": mapping, "people": people,
                 "period": {"from": f.isoformat(), "to": t.isoformat(), "label": label},
                 "chat_first": msgs[0]["ts"].isoformat(timespec="minutes"), "chat_last": msgs[-1]["ts"].isoformat(timespec="minutes"),
                 "excluded_ranges": [[x.isoformat(), y.isoformat()] for x, y in excl],
                 "generated": dt.datetime.now().isoformat(timespec="seconds")},
        "people": people,
        "first_message": {"ts": msgs[0]["ts"].isoformat(timespec="minutes"), "who": msgs[0]["who"]},
        "firsts": firsts,
        "gaps": find_gaps(msgs, a.gap_days),
        "period": compute(sub, people, P, a.keyword, excl),
        "alltime": compute(msgs, people, P, a.keyword, excl) if (f > msgs[0]["ts"].date() or t < msgs[-1]["ts"].date()) else "same as period",
    }
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    json.dump(res, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    if a.quotes:
        c = {"_README": "Candidate quotes. NOTHING here may be shown until the user approves it line by line. "
                        "Set approved=true only for lines the user explicitly OKs. Never use lines from sensitive periods.",
             "first_messages": [{"id": i, "ts": m["ts"].isoformat(timespec="minutes"), "who": m["who"],
                                 "text": ("[hidden: sensitive period or personal data]" if in_excl(m) or SENSITIVE_TEXT.search(m["clean"]) else m["clean"]) if m["kind"] == "text" else f"[{m['kind']}]",
                                 "approved": False}
                                for i, m in enumerate(msgs[: a.first_messages])],
             "firsts_text": {k: next(({"ts": m["ts"].isoformat(timespec="minutes"), "who": m["who"], "text": m["clean"][:160], "approved": False}
                                      for m in msgs if m["kind"] == "text" and re.search(P["phrases"][k][1], m["clean"], re.I) and not in_excl(m) and not SENSITIVE_TEXT.search(m["clean"])), None)
                             for k in firsts},
             "candidates": candidates(sub, people, P, excl)}
        json.dump(c, open(a.quotes, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    s = res["period"]
    print(f"format={fmt} order={order} lang={lang} people={people} period={label}")
    print(f"total={s['total']} per_person={s['per_person']} active_days={s['days_active']}")
    pm = s["per_month"]
    if pm:
        top = max(pm, key=pm.get)
        print(f"top_month={top} ({pm[top]})  record_day={s.get('record_day', {}).get('date')} ({s.get('record_day', {}).get('count')})  streak={s['streak']['days']}")
    for x, y in excl:
        if pm and x.strftime("%Y-%m") <= top <= y.strftime("%Y-%m"):
            print(f"CAREFUL: the busiest month ({top}) overlaps the excluded period {x}..{y}: do not celebrate it; drop or reword the 'months' story.")
        sk = s["streak"]
        if sk.get("start") and not (dt.date.fromisoformat(sk["end"]) < x or dt.date.fromisoformat(sk["start"]) > y):
            print(f"CAREFUL: the longest streak ({sk['start']}..{sk['end']}) overlaps the excluded period {x}..{y}: reword or drop the 'streak' story.")
    if res["gaps"]:
        print(f"gaps >= {a.gap_days} days: {len(res['gaps'])} (check for export truncation): " + ", ".join(f"{g['from']}->{g['to']}" for g in res["gaps"][:6]))
    print(f"wrote {a.out}" + (f" and {a.quotes}" if a.quotes else ""))


if __name__ == "__main__":
    main()
