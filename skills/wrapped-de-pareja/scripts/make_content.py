#!/usr/bin/env python3
"""Draft content.json (the story list) from the analysis files + the intake answers.

  python3 make_content.py --stats work/stats.json --intake work/intake.json \
      [--photos work/photos.json] [--expenses work/expenses.json] --out work/content.json

The draft is a STARTING POINT: copy is generic, photo picks are evenly spaced
placeholders marked "_todo". The agent must then (1) choose photos by looking at
the contact sheets and set object-position per photo, (2) rewrite copy in the
couple's voice (romantic + humour), (3) get every quote approved. The quiz only
uses facts that no earlier story shows (tracked in `_facts_used`).
"""
import argparse
import datetime as dt
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import langpacks as LP  # noqa: E402

T = {
    "es": {
        "and": "y", "kick_count": "Desde aquel primer mensaje han pasado", "kick_count2": "Desde que empezó todo han pasado", "accent_count": "y contando", "sticker_count": "y los que\nnos quedan",
        "first_love": "El primer {label}", "at_dawn": "de la madrugada", "at": "a las",
        "total_k": "En {year} nos mandamos", "total_u": "mensajes", "total_t": "Unos **{avg} al día**, repartidos en **{days} días** distintos.",
        "words_k": "Más de {w} palabras", "words_n": "Una novela entera, pero con más emojis.",
        "vs_k": "¿Quién escribe más?", "vs_close": "{w} gana\npor la mínima", "vs_far": "{w} gana\nde calle", "vs_note": "{d} mensajes de diferencia en todo el año.",
        "tw_k": "Pero ojo", "tw_h": "En palabras gana {w}", "tw_n": "Menos mensajes, más testamentos.",
        "mo_k": "El mes más intenso", "mo_u": "mensajes", "rec_k": "Día récord", "rec_t": "mensajes el {date}. {every}.",
        "mo_note5": "Los cinco días con más mensajes del año cayeron todos en {month}.",
        "st_k": "La racha más larga", "st_h": "días seguidos sin dejar de hablarnos", "st_n": "Cada punto es un día. Ni uno solo en blanco.",
        "wd_k": "Cuándo hablamos", "wd_h": "Los {day}\nno callamos", "wd_stk": "poco chat:\nestamos\njuntos",
        "wd_n": "Los {day} son nuestro día fuerte. El finde el chat baja, y es buena señal.",
        "plural": ["lunes", "martes", "miércoles", "jueves", "viernes", "sábados", "domingos"],
        "cl_k": "A qué hora", "cl_h": "Hora punta:", "cl_acc": "las {h}", "cl_sub": "{n} mensajes", "cl_leg": ["De día", "De madrugada", "El pico"],
        "cl_n": "Cada barra es una hora del día, con todo el año sumado. Entre las 3 y las 5 solo hay **{n} mensajes**: ahí sí dormimos.",
        "ph_k": "La palabra del año", "ph_u": "veces", "ph_n": "Decirlo, lo dice más {w}.",
        "aw_k": "Los premios del año", "aw_h": "Y el premio\nes para…",
        "em_k": "Nuestro emoji del año", "em_u": "veces", "em_acc": "este año",
        "qz_k": "El quiz de la pareja", "qz_sub": "Hay {n} mensajes para repasar.",
        "map_k": "Nuestro mapa de {year}", "map_h": "__{n} sitios,__ {c} {cw}", "country": "país", "countries": "países",
        "next_k": "Y lo que viene", "next_h": "Próximo destino", "next_t": "para el {date}. Ve haciendo la maleta.",
        "fin_h": "Gracias por este {year},", "fin_t": "Por todos los que vienen.",
        "part2": "{m}, parte {k}", "rc_k": "Gastos compartidos de {year}", "rc_h": "gastos apuntados", "rc_title": "Cuenta de la pareja",
        "rc_total": "Total", "rc_big": "el más caro: {d}", "rc_avg": "Gasto medio",
        "chat_k": "Así empezó todo", "home": "Casa",
    },
    "en": {
        "and": "&", "kick_count": "Since that first message it's been", "kick_count2": "Since it all began it's been", "accent_count": "and counting", "sticker_count": "and many\nmore to go",
        "first_love": "The first {label}", "at_dawn": "in the middle of the night", "at": "at",
        "total_k": "In {year} we sent each other", "total_u": "messages", "total_t": "About **{avg} a day**, across **{days} different days**.",
        "words_k": "Over {w} words", "words_n": "A whole novel, just with more emojis.",
        "vs_k": "Who texts more?", "vs_close": "{w} wins\nby a hair", "vs_far": "{w} wins\nby a mile", "vs_note": "{d} messages apart over the whole year.",
        "tw_k": "Plot twist", "tw_h": "In words, {w} wins", "tw_n": "Fewer messages, longer essays.",
        "mo_k": "The busiest month", "mo_u": "messages", "rec_k": "Record day", "rec_t": "messages on {date}. {every}.",
        "mo_note5": "The five busiest days of the year were all in {month}.",
        "st_k": "Longest streak", "st_h": "days in a row without going quiet", "st_n": "Each dot is a day. Not a single blank one.",
        "wd_k": "When we talk", "wd_h": "On {day}\nwe never stop", "wd_stk": "less chat:\nwe're\ntogether",
        "wd_n": "{day} are our big day. Weekends go quiet, and that's a good sign.",
        "plural": ["Mondays", "Tuesdays", "Wednesdays", "Thursdays", "Fridays", "Saturdays", "Sundays"],
        "cl_k": "What time", "cl_h": "Rush hour:", "cl_acc": "{h}", "cl_sub": "{n} messages", "cl_leg": ["Daytime", "Late night", "Peak"],
        "cl_n": "Each bar is an hour of the day, the whole year added up. Between 3 and 5 am there are only **{n} messages**: we do sleep.",
        "ph_k": "Word of the year", "ph_u": "times", "ph_n": "{w} says it more.",
        "aw_k": "The awards", "aw_h": "And the award\ngoes to…",
        "em_k": "Our emoji of the year", "em_u": "times", "em_acc": "this year",
        "qz_k": "The couple quiz", "qz_sub": "There are {n} messages to review.",
        "map_k": "Our {year} map", "map_h": "__{n} places,__ {c} {cw}", "country": "country", "countries": "countries",
        "next_k": "What's next", "next_h": "Next stop", "next_t": "until {date}. Start packing.",
        "fin_h": "Thank you for this {year},", "fin_t": "And for all the years to come.",
        "part2": "{m}, part {k}", "rc_k": "Shared spending in {year}", "rc_h": "expenses logged", "rc_title": "The couple's tab",
        "rc_total": "Total", "rc_big": "the priciest: {d}", "rc_avg": "Average",
        "chat_k": "How it all started", "home": "Home",
    },
}
AWARDS = {
    "es": {"opens": ("sun", "Buenos días de oro", "mañanas abriendo el chat. {l}, {lv}."),
           "reply": ("bolt", "Respuesta relámpago", "de mediana en contestar. {l}, {lv}."),
           "sticker": ("stk", "Récord de stickers", "stickers. {l} se quedó en {lv}."),
           "audio": ("wav", "Récord de audios", "audios. {l} mandó {lv}."),
           "sorry": ("flag", "Más «perdón» del año", "veces pidiendo perdón. {l}, {lv}."),
           "laughs": ("ja", "Más risas escritas", "risas escritas{style}. {l} se queda en {lv}."),
           "image": ("cam", "Paparazzi del año", "fotos enviadas. {l}, {lv}."),
           "night": ("moon", "Búho del año", "mensajes entre las 0 y las 5. {l}, {lv}."),
           "calls": ("phone", "Récord de llamadas", "llamadas. {l}, {lv}.")},
    "en": {"opens": ("sun", "Good-morning gold", "mornings opening the chat. {l}, {lv}."),
           "reply": ("bolt", "Lightning replies", "median reply time. {l}, {lv}."),
           "sticker": ("stk", "Sticker record", "stickers. {l} stopped at {lv}."),
           "audio": ("wav", "Voice-note record", "voice notes. {l} sent {lv}."),
           "sorry": ("flag", "Most “sorry” of the year", "apologies. {l}, {lv}."),
           "laughs": ("ja", "Most written laughs", "written laughs{style}. {l} stays at {lv}."),
           "image": ("cam", "Paparazzo of the year", "photos sent. {l}, {lv}."),
           "night": ("moon", "Night owl", "messages between midnight and 5 am. {l}, {lv}."),
           "calls": ("phone", "Call champion", "calls. {l}, {lv}.")},
}
QUIZ = {
    "es": {"image": "¿Quién manda más fotos?", "sticker": "¿Quién manda más stickers?", "audio": "¿Quién manda más audios?", "sorry": "¿Quién pide más perdón?",
           "opens": "¿Quién da más los buenos días?", "calls": "¿Quién llama más?", "deleted": "¿Quién borra más mensajes?", "night": "¿Quién escribe más de madrugada?",
           "questions": "¿Quién hace más preguntas?", "kisses": "¿Quién manda más besos?", "thanks": "¿Quién da más las gracias?", "hungry": "¿Quién dice más veces «hambre»?",
           "cute": "¿Quién dice más «guapa» o «guapo»?", "good_night": "¿Quién da más las buenas noches?", "miss_you": "¿Quién dice más «te echo de menos»?",
           "starts": "¿Quién empieza más conversaciones?", "double": "¿Quién insiste más con dos mensajes seguidos?", "emojis": "¿Quién usa más emojis?",
           "laughs": "¿Quién escribe más risas?", "reply": "¿Quién contesta más rápido?", "edited": "¿Quién edita más mensajes?", "love_strong": "¿Quién dice más «te amo»?"},
    "en": {"image": "Who sends more photos?", "sticker": "Who sends more stickers?", "audio": "Who sends more voice notes?", "sorry": "Who says sorry more?",
           "opens": "Who says good morning first more often?", "calls": "Who calls more?", "deleted": "Who deletes more messages?", "night": "Who texts more after midnight?",
           "questions": "Who asks more questions?", "kisses": "Who sends more kisses?", "thanks": "Who says thank you more?", "hungry": "Who says “hungry” more?",
           "cute": "Who hands out more compliments?", "good_night": "Who says good night more?", "miss_you": "Who says “I miss you” more?",
           "starts": "Who starts more conversations?", "double": "Who double-texts more?", "emojis": "Who uses more emojis?",
           "laughs": "Who writes more laughs?", "reply": "Who replies faster?", "edited": "Who edits more messages?", "love_strong": "Who says “I love you” more?"},
}


def round_down(x):
    """2 significant digits, rounded down: 187.412 -> 180.000, 4.719 -> 4.700"""
    if x < 100:
        return x
    k = 10 ** (len(str(int(x))) - 2)
    return int(x // k * k)


def every(sec, lang):
    if sec < 120:
        return (f"Uno cada {sec} segundos" if lang == "es" else f"One every {sec} seconds")
    if sec < 5400:
        m = round(sec / 60)
        return (f"Uno cada {m} minutos" if lang == "es" else f"One every {m} minutes")
    h = round(sec / 3600)
    return (f"Uno cada {h} horas" if lang == "es" else f"One every {h} hours")


CAT_ES = {"food & drinks": "Comida y bebida", "food": "Comida", "restaurants": "Restaurantes", "transport": "Transporte", "transportation": "Transporte",
          "accommodation": "Alojamiento", "entertainment": "Ocio", "groceries": "Súper", "gifts": "Regalos", "shopping": "Compras", "other": "Otros",
          "general": "General", "travel": "Viajes", "health": "Salud", "bills": "Facturas", "utilities": "Facturas", "rent": "Alquiler"}


def fmtn(n, lang):
    s = f"{int(round(n)):,}"
    return s.replace(",", LP.pack(lang)["ui"]["thousands"])


def fdate(d, lang, year=True):
    d = dt.date.fromisoformat(d[:10]) if isinstance(d, str) else d
    if lang == "es":
        return f"{d.day} de {LP.ES['months'][d.month - 1]}" + (f" de {d.year}" if year else "")
    return f"{LP.EN['months'][d.month - 1].capitalize()} {d.day}" + (f", {d.year}" if year else "")


def money(v, lang, cur="EUR"):
    sym = {"EUR": "€", "USD": "$", "GBP": "£"}.get(cur, cur)
    s = f"{v:,.2f}"
    if lang == "es":
        s = s.replace(",", "X").replace(".", ",").replace("X", ".")
        return f"{s} {sym}"
    return f"{sym}{s}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stats", required=True)
    ap.add_argument("--intake", required=True)
    ap.add_argument("--photos")
    ap.add_argument("--expenses")
    ap.add_argument("--out", default="content.json")
    a = ap.parse_args()
    S = json.load(open(a.stats, encoding="utf-8"))
    I = json.load(open(a.intake, encoding="utf-8"))
    lang = I.get("lang") or S["meta"]["lang"]
    t = T.get(lang, T["en"])
    L = LP.pack(lang)
    p = S["period"]
    names = I.get("people") or S["people"]
    A, B = names[0], names[1]
    if set(names[:2]) != set(S["people"]):
        sys.exit(f"intake.json people {names} do not match the names in stats.json {S['people']}. "
                 "Re-run analyze_whatsapp.py with --names \"Contact=Short\" so both use the same display names.")
    other = {A: B, B: A}
    year = str(I.get("year") or S["meta"]["period"]["label"][:4])
    n = lambda x: fmtn(x, lang)  # noqa: E731
    used = set()
    stories = []

    def pp(d, k=None):
        """per-person dict -> (winner, wv, loser, lv)"""
        x = d if k is None else {q: d[q][k] for q in (A, B)}
        w = A if (x.get(A) or 0) >= (x.get(B) or 0) else B
        return w, x.get(w) or 0, other[w], x.get(other[w]) or 0

    # ---- photos catalogue
    photos = json.load(open(a.photos, encoding="utf-8")) if a.photos else []
    folders = []
    for r in photos:
        if r.get("error"):
            continue
        if not folders or folders[-1]["folder"] != r["folder"]:
            folders.append({"folder": r["folder"], "place": r["place"], "month": r.get("month"), "ids": []})
        folders[-1]["ids"].append(r["id"])

    def pick(ids, k):
        if len(ids) <= k:
            return ids
        step = len(ids) / k
        return [ids[int(i * step)] for i in range(k)]

    # 1 intro
    intro_ph = [{"id": f["ids"][0], "pos": "50% 35%", "_todo": "pick the 5 best photos of the year by looking (both visible, different moments), set pos"} for f in folders[:5]]
    stories.append({"type": "intro", "title_a": A, "title_b": B, "year": year, "and": t["and"], "photos": intro_ph})
    # 2 chat (only approved lines)
    fm = [m for m in I.get("first_messages", []) if m.get("approved")]
    if fm:
        d0 = S["first_message"]["ts"][:10]
        stories.append({"type": "chat", "kicker": t["chat_k"], "heading": fdate(d0, lang, False) + "\n" + d0[:4], "me": I.get("author", B),
                        "contact": {"name": other.get(I.get("author", B), A), "status": "en línea" if lang == "es" else "online"},
                        "messages": fm[:4], "note": I.get("chat_note", ""), "caption": I.get("chat_caption", "")})
    # 3 counter
    since = (I.get("relationship_start") or {}).get("date") or S["first_message"]["ts"][:10]
    st = {"type": "counter", "kicker": t["kick_count"] if since == S["first_message"]["ts"][:10] else t["kick_count2"], "since": since, "accent": t["accent_count"], "sticker": t["sticker_count"]}
    fl = S.get("firsts", {}).get("love_strong")
    if fl:
        ts = dt.datetime.fromisoformat(fl["ts"])
        when = f"{fdate(ts.date(), lang)},\n{t['at']} {ts.hour}:{ts.minute:02d}" + (f" {t['at_dawn']}" if ts.hour < 6 else "") + "."
        st["card"] = {"kicker": t["first_love"].format(label=fl["label"]), "text": when}
        q = I.get("first_love_quote")
        if q and q.get("approved"):
            st["card"]["bubble"] = q["text"]
            st["card"]["meta"] = f"{fl['who']} · {ts.hour}:{ts.minute:02d}"
        used.add("love_strong")
    stories.append(st)
    # 4 bignum
    wtot = p["words"][A] + p["words"][B]
    stories.append({"type": "bignum", "kicker": t["total_k"].format(year=year), "value": p["total"], "unit": t["total_u"],
                    "text": t["total_t"].format(avg=n(p.get("avg_per_calendar_day", 0)), days=n(p["days_active"])),
                    "split": {"kicker": t["words_k"].format(w=n(round_down(wtot))), "a": {"label": A, "value": p["words"][A]}, "b": {"label": B, "value": p["words"][B]}, "note": t["words_n"]}})
    used.add("words")
    # 5 versus
    w, wv, l, lv = pp(p["per_person"])
    ww = pp(p["words"])[0]
    vs = {"type": "versus", "kicker": t["vs_k"], "heading": (t["vs_close"] if wv - lv < 0.05 * wv else t["vs_far"]).format(w=w),
          "a": {"name": A, "value": p["per_person"][A]}, "b": {"name": B, "value": p["per_person"][B]}, "note": t["vs_note"].format(d=n(wv - lv))}
    if ww != w:
        vs["twist"] = {"kicker": t["tw_k"], "heading": t["tw_h"].format(w=ww), "split": {"a": {"label": A, "value": p["words"][A]}, "b": {"label": B, "value": p["words"][B]}}, "note": t["tw_n"]}
    stories.append(vs)
    used.add("messages")
    # 6 months
    pm = p["per_month"]
    if pm:
        top = max(pm, key=pm.get)
        mi = int(top[5:7])
        bars = [{"label": L["months"][int(k[5:7]) - 1][0].upper(), "value": v} for k, v in pm.items()]
        rec = p.get("record_day")
        mo = {"type": "months", "kicker": t["mo_k"], "heading": L["months"][mi - 1].capitalize(), "value": pm[top], "unit": t["mo_u"], "bars": bars}
        if rec:
            hl = [d for d, _ in p["top_days"][:5] if d[:7] == rec["date"][:7] and d != rec["date"]]
            mo["record"] = {"kicker": t["rec_k"], "date": rec["date"], "value": rec["count"], "highlight": hl,
                            "text": t["rec_t"].format(date=fdate(rec["date"], lang, False), every=every(rec["seconds_per_message"], lang))}
            t5 = p.get("top5_days_month")
            if t5 and t5[1] == 5:
                mo["note"] = t["mo_note5"].format(month=L["months"][int(t5[0][5:7]) - 1])
        stories.append(mo)
    # 7 streak
    sk = p["streak"]
    if sk["days"] >= 7:
        stories.append({"type": "streak", "kicker": t["st_k"], "value": sk["days"], "heading": t["st_h"],
                        "from_label": fdate(sk["start"], lang, False), "to_label": fdate(sk["end"], lang, False), "note": t["st_n"] if sk["days"] <= 120 else ""})
    # 8 weekdays
    wd = p["per_weekday"]
    ti = wd.index(max(wd))
    stories.append({"type": "weekdays", "kicker": t["wd_k"], "heading": t["wd_h"].format(day=t["plural"][ti]),
                    "days": [{"label": L["weekdays_short"][i], "value": v} for i, v in enumerate(wd)],
                    "sticker": t["wd_stk"] if min(wd) in (wd[5], wd[6]) else "", "note": t["wd_n"].format(day=t["plural"][ti] if lang == "es" else t["plural"][ti].capitalize())})
    # 9 clock
    ph = p["per_hour"]
    pk = ph.index(max(ph))
    hl = (f"{pk} h" if lang == "es" else f"{(pk % 12) or 12} {'am' if pk < 12 else 'pm'}")
    stories.append({"type": "clock", "kicker": t["cl_k"], "heading": t["cl_h"], "accent": t["cl_acc"].format(h=hl), "hours": ph,
                    "center": f"{pk:02d}:00", "center_sub": t["cl_sub"].format(n=n(ph[pk])), "legend": t["cl_leg"], "note": t["cl_n"].format(n=n(p["night_3_5_total"]))})
    # 10 phrases
    fr = p["phrases"]
    rows = [k for k in ("love_strong", "love", "miss_you", "my_life", "darling") if k in fr and fr[k][A] + fr[k][B] > 0][:3]
    head = ["pet"] if "pet" in fr and fr["pet"][A] + fr["pet"][B] > 0 else []
    keys = (head + rows)[:4]
    pet_word = None
    if keys:  # the big word is the pet name if they use one, otherwise their most used love phrase
        top = keys[0] if head else max(keys, key=lambda k: fr[k][A] + fr[k][B])
        keys = [top] + [k for k in keys if k != top]
        wl = pp({q: sum(fr[k][q] for k in keys) for q in (A, B)})[0]
        pet_word = fr[top]["label"].strip("«»“”\"")
        stories.append({"type": "phrases", "kicker": t["ph_k"], "word": pet_word, "count": fr[top][A] + fr[top][B], "count_unit": t["ph_u"],
                        "names": [A, B], "rows": [{"label": fr[k]["label"], "a": fr[k][A], "b": fr[k][B]} for k in keys], "note": t["ph_n"].format(w=wl)})
        used.update(keys)
    # 11 awards
    K = p["kinds"]
    cand = {}

    def add(key, d, lower_better=False, fmt=None):
        a_, b_ = d.get(A) or 0, d.get(B) or 0
        if lower_better:
            if not a_ or not b_:
                return
            w_ = A if a_ <= b_ else B
            ratio = max(a_, b_) / max(1, min(a_, b_))
        else:
            if max(a_, b_) < 5:
                return
            w_ = A if a_ >= b_ else B
            ratio = max(a_, b_) / max(1, min(a_, b_))
        l_ = other[w_]
        cand[key] = (ratio, w_, d[w_], l_, d[l_], fmt)

    add("opens", p["opens_the_day"])
    add("reply", p["reply_median_sec"], True, lambda v: f"{v} s")
    add("sticker", {q: K[q].get("sticker", 0) for q in (A, B)})
    add("audio", {q: K[q].get("audio", 0) for q in (A, B)})
    add("sorry", {q: fr.get("sorry", {}).get(q, 0) for q in (A, B)})
    add("laughs", {q: p["laughs"][q]["total"] for q in (A, B)})
    add("image", {q: K[q].get("image", 0) for q in (A, B)})
    add("night", p["night_0_5"])
    add("calls", p["calls"]["count"])
    aw = []
    for key, (ratio, w_, wv_, l_, lv_, fmt) in sorted(cand.items(), key=lambda x: -x[1][0])[:6]:
        icon, title, txt = AWARDS[lang if lang in AWARDS else "en"][key]
        style = ""
        if key == "laughs":
            lw = p["laughs"][w_]
            if lw["main_style"] and (lw["main_style_share"] or 0) >= 0.6:
                style = (", casi todas «" if lang == "es" else ", mostly “") + lw["main_style"] + ("»" if lang == "es" else "”")
        f_ = fmt or n
        aw.append({"icon": icon, "title": title, "winner": w_, "value": f_(wv_), "text": txt.format(l=l_, lv=f_(lv_), style=style), "_fact": key})
        used.add(key)
    if aw:
        stories.append({"type": "awards", "kicker": t["aw_k"], "heading": t["aw_h"], "items": aw})
    # 12 emoji
    te = p["top_emojis_all"]
    if te:
        em = {"type": "emoji", "kicker": t["em_k"], "emoji": te[0][0], "count": te[0][1], "unit": t["em_u"], "accent": t["em_acc"]}
        for nk in I.get("nicknames", []):
            c = p["keywords"].get(nk["word"], {}).get(nk["by"], 0)
            if c and nk["word"].lower() != (pet_word or "").lower():  # not the word the phrases story already showed
                em["card"] = {"value": c, "text": f"«{nk['word']}», {c} veces de {nk['by']} a {nk.get('to', other[nk['by']])}." if lang == "es" else f"“{nk['word']}”, {c} times from {nk['by']}."}
                break
        stories.append(em)
    # 13 quiz: only unseen facts
    facts = {
        "image": {q: K[q].get("image", 0) for q in (A, B)}, "sticker": {q: K[q].get("sticker", 0) for q in (A, B)},
        "audio": {q: K[q].get("audio", 0) for q in (A, B)}, "sorry": {q: fr.get("sorry", {}).get(q, 0) for q in (A, B)},
        "opens": p["opens_the_day"], "calls": p["calls"]["count"], "deleted": {q: K[q].get("deleted", 0) for q in (A, B)},
        "night": p["night_0_5"], "questions": p["questions"], "kisses": {q: fr.get("kisses", {}).get(q, 0) for q in (A, B)},
        "thanks": {q: fr.get("thanks", {}).get(q, 0) for q in (A, B)}, "hungry": {q: fr.get("hungry", {}).get(q, 0) for q in (A, B)},
        "cute": {q: fr.get("cute", {}).get(q, 0) for q in (A, B)}, "good_night": {q: fr.get("good_night", {}).get(q, 0) for q in (A, B)},
        "miss_you": {q: fr.get("miss_you", {}).get(q, 0) for q in (A, B)}, "starts": p["starts_conversations"], "double": p["double_texts"],
        "emojis": p["emojis_total"], "laughs": {q: p["laughs"][q]["total"] for q in (A, B)}, "edited": p["edited"],
        "love_strong": {q: fr.get("love_strong", {}).get(q, 0) for q in (A, B)},
    }
    qs = []
    for key, d in sorted(facts.items(), key=lambda kv: -(max(kv[1].values()) / max(1, min(kv[1].values())))):
        if key in used or key not in QUIZ.get(lang, QUIZ["en"]):
            continue
        a_, b_ = d[A] or 0, d[B] or 0
        if max(a_, b_) < 4 or max(a_, b_) < 1.25 * max(1, min(a_, b_)):
            continue
        w_ = A if a_ > b_ else B
        qs.append({"q": QUIZ.get(lang, QUIZ["en"])[key], "answer": w_, "explain": f"{w_}, {n(d[w_])}. {other[w_]}, {n(d[other[w_]])}.", "_fact": key})
        if len(qs) == 5:
            break
    if len(qs) < 3:
        print(f"NOTE: only {len(qs)} unseen quiz facts with a clear winner; quiz skipped. Write 3+ questions from the user's own facts if you want one.")
    if len(qs) >= 3:
        stories.append({"type": "quiz", "kicker": t["qz_k"], "options": [A, B], "questions": qs,
                        "messages": {"sub_bad": t["qz_sub"].format(n=n(p["total"]))}})
    # 14 map
    trips = I.get("trips", [])
    home = I.get("home")
    pls = ([{"name": home.get("name", t["home"]), "lat": home["lat"], "lon": home["lon"]}] if home and home.get("lat") is not None else []) + \
        [{"name": tr["place"], "lat": tr["lat"], "lon": tr["lon"]} for tr in trips if tr.get("lat") is not None]
    if len(pls) >= 3:
        stories.append({"type": "map", "kicker": t["map_k"].format(year=year), "heading": "", "places": pls, "_note": "heading is filled below"})
    # 15 photo stories
    lays = {1: ["hero"], 2: ["duo", "arches"], 3: ["polaroids", "grid3", "trail", "arches"], 4: ["quad", "mosaic", "postcards"], 5: ["strips"]}
    seen_m = {}
    prev = None
    for f in folders:
        tr = next((x for x in trips if x.get("photos_folder") == f["folder"] or x.get("place", "").lower() == f["place"].lower()), {})
        k = min(5, len(f["ids"]))
        opts = [x for x in lays[k] if x != prev] or lays[k]
        lay = tr.get("layout") or opts[(len(stories)) % len(opts)]
        prev = lay
        want = {"hero": 1, "duo": 2, "arches": 3, "polaroids": 3, "grid3": 3, "trail": 3, "quad": 4, "mosaic": 4, "postcards": 3, "strips": 8}[lay]
        ids = pick(f["ids"], want)
        mname = L["months"][f["month"] - 1].capitalize() if f.get("month") else ""
        seen_m[mname] = seen_m.get(mname, 0) + 1
        pill = mname if seen_m[mname] == 1 else t["part2"].format(m=mname, k=seen_m[mname])
        ps = {"type": "photos", "month": pill, "title": tr.get("title") or f["place"] or mname, "text": tr.get("text", ""), "layout": lay,
              "photos": [{"id": i, "pos": "50% 35%", "tag": "", "_todo": "look at the contact sheet: keep or swap this id, then set pos (focal point)"} for i in ids],
              "_folder": f["folder"], "_ids_in_folder": f["ids"]}
        if not tr.get("text"):
            ps["_todo"] = "no trip info in intake.json for this folder: ask the user what happened here, then write title + text (or drop the story)"
        stories.append(ps)
    # 16 manual facts (shown as given)
    for fct in I.get("facts", []):
        stories.append(fct)
    # 17 expenses
    if a.expenses:
        E = json.load(open(a.expenses, encoding="utf-8"))
        cur = E.get("currency", "EUR")
        lines = [{"label": (CAT_ES.get(c.lower(), c) if lang == "es" else c), "value": money(v, lang, cur)} for c, v in E["by_category"][:3]]
        lines.append({"label": t["rc_avg"], "value": money(E["avg"], lang, cur)})
        rc = {"type": "receipt", "kicker": t["rc_k"].format(year=year), "value": E["count"], "heading": t["rc_h"], "icons": 9, "title": t["rc_title"],
              "lines": lines, "total": {"label": t["rc_total"], "value": money(E["total"], lang, cur)}}
        if E.get("biggest"):
            rc["footer"] = t["rc_big"].format(d=E["biggest"]["desc"][:28])
        stories.append(rc)
    # 18 next trip
    nx = I.get("next_trip")
    if nx and nx.get("date"):
        stories.append({"type": "countdown", "kicker": t["next_k"], "heading": t["next_h"], "word": nx.get("place", ""), "pill": nx.get("extra", ""),
                        "date": nx["date"], "text": t["next_t"].format(date=fdate(nx["date"], lang)), "icon": nx.get("icon", "plane")})
    # 19 final
    de = I.get("dedication", {})
    fin_ph = I.get("final_photo")
    stories.append({"type": "final", "photo": ({"id": fin_ph, "pos": "50% 45%"} if isinstance(fin_ph, int) else fin_ph) or ({"id": folders[-1]["ids"][0], "pos": "50% 45%", "_todo": "pick the best photo of the year"} if folders else None),
                    "heading": de.get("heading") or t["fin_h"].format(year=year), "accent": de.get("accent") or (other.get(I.get("author", B), A) + "."),
                    "text": de.get("text") or t["fin_t"], "signature": de.get("signature") or I.get("author", B)})
    # map heading now that the count is known
    for s_ in stories:
        if s_["type"] == "map":
            places = s_["places"][1:] if home else s_["places"]
            nc = len({tr.get("country") for tr in trips if tr.get("country")}) or "?"
            s_["heading"] = t["map_h"].format(n=len(places), c=nc, cw=t["country"] if nc == 1 else t["countries"])
            s_.pop("_note", None)
    # colour fields: avoid two equal backgrounds in a row
    DEF = {"intro": "tan", "chat": "cob", "counter": "lem", "bignum": "ink", "versus": "pink", "months": "tan", "streak": "cob", "weekdays": "lem", "clock": "ink",
           "phrases": "pink", "awards": "cob", "emoji": "milk", "quiz": "tan", "map": "ink", "ticket": "cob", "receipt": "pink", "ring": "ink", "tv": "lem",
           "countdown": "cob", "words": "lem", "fact": "pink", "text": "milk"}
    cyc = ["cob", "pink", "lem", "tan", "milk", "ink"]
    last = None
    for i, s_ in enumerate(stories):
        if s_["type"] == "final":
            continue
        bg = s_.get("bg") or DEF.get(s_["type"]) or cyc[i % len(cyc)]
        if s_["type"] == "photos" and not s_.get("bg"):
            bg = cyc[i % len(cyc)]
        if bg == last:
            bg = next(c for c in cyc if c != last and (s_["type"] != "photos" or c != "ink"))
        s_["bg"] = bg
        last = bg
    content = {"lang": lang, "year": year, "title": f"{A} {t['and']} {B} {year}", "people": [{"name": A}, {"name": B}],
               "theme": I.get("theme", {"preset": "nuestro"}),
               "music": {"song": I.get("song") or {}, "synth": bool(I.get("synth", False))},
               "_facts_used": sorted(used), "stories": stories}
    json.dump(content, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    todo = sum(1 for s_ in stories for ph in (s_.get("photos") or []) if isinstance(ph, dict) and ph.get("_todo"))
    print(f"wrote {a.out}: {len(stories)} stories ({', '.join(s_['type'] for s_ in stories)})")
    print(f"NEXT: {todo} photo slots carry \"_todo\": open the contact sheets, choose each photo by looking, set \"pos\", delete the marker. "
          "Then rewrite the generic copy in the couple's voice. build.py refuses to make a deliverable while a \"_todo\" is left (--draft to preview).")
    print("Facts already shown before the quiz (do not ask them again): " + ", ".join(sorted(used)))


if __name__ == "__main__":
    main()
