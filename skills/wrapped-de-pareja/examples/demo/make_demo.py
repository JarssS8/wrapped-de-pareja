#!/usr/bin/env python3
"""Generate a 100% synthetic demo couple ("Ana y Leo"): WhatsApp exports (iOS + Android
format of the same chat), placeholder photos drawn with PIL (no real people), a
Tricount-style CSV and a Revolut-style CSV.

  python3 make_demo.py --out /tmp/wrapped-demo
"""
import argparse
import datetime as dt
import os
import random

from PIL import Image, ImageDraw, ImageFont

R = random.Random(7)
A, B = "Ana 🌸", "Leo ✨"
LOVE = ["te quiero mucho", "te amo", "Te amo amor", "buenos días amor ☀️", "buenas noches guapa", "buenas noches guapo 😴", "te echo de menos",
        "amor ya estoy en casa", "mi vida qué tal el día?", "te quiero decir una cosa luego", "besos 😘", "eres lo mejor ❤️", "qué guapa estabas hoy", "peque, ¿cenamos fuera?", "peque baja la basura porfa"]
FUN = ["jajajaja", "JAJAJAJA no puedo", "HAHAHAHA", "jeje", "jejeje vale", "xd", "jajaja qué dices", "me meo HAHAHA", "jsjsjs"]
DAY = ["vale", "ok", "voy saliendo", "llego en 10", "qué comemos hoy?", "tengo hambre", "compro pan?", "sí porfa", "ahora te llamo", "perdón no lo vi",
       "lo siento, se me pasó", "gracias amor", "mira esto", "qué plan para el finde?", "vamos al cine?", "me apetece pizza", "ya", "jo", "estoy reventada",
       "salgo del curro", "has visto el partido?", "esta noche peli?", "me encanta 🧡", "🧡", "😂", "🥺", "quedamos a las 8?", "dónde estás?", "en el metro",
       "qué frío hace", "llevo paraguas", "vale vale", "mañana madrugo", "¿has reservado?", "sí, para dos", "ya tengo las entradas 🎟️"]
MEDIA = ["imagen omitida", "sticker omitido", "audio omitido", "Video omitido", "GIF omitido"]


def chat(out):
    start = dt.datetime(2025, 3, 14, 19, 2, 11)
    first = [(A, "Hola! soy Ana, la del concierto 🙈"), (B, "Hola Ana! Claro que me acuerdo, la de la camiseta amarilla"),
             (A, "jajaja esa misma"), (B, "Pues ya tienes mi número. Úsalo bien"), (A, "me parece justo"), (B, "¿Repetimos el sábado?")]
    msgs = []
    t = start
    for who, txt in first:
        msgs.append((t, who, txt))
        t += dt.timedelta(minutes=R.randint(1, 4), seconds=R.randint(0, 59))
    day = dt.date(2025, 3, 15)
    end = dt.date(2026, 12, 10)
    while day <= end:
        heavy = 3.2 if (day.year == 2026 and day.month == 2) else 1.0
        if day.year == 2025:
            heavy *= 0.5
        if R.random() < 0.08 and not (day.year == 2026 and day.month == 2):
            day += dt.timedelta(days=1)
            continue
        n = int(R.randint(0, 7) * heavy * (0.5 if day.weekday() >= 5 else 1.1))
        hours = sorted(R.choice([8, 9, 10, 11, 12, 12, 13, 14, 16, 18, 20, 21, 22, 23, 0]) for _ in range(n))
        for h in hours:
            ts = dt.datetime.combine(day, dt.time(h, R.randint(0, 59), R.randint(0, 59)))
            who = A if R.random() < 0.52 else B
            r = R.random()
            if r < 0.10:
                txt = R.choice(LOVE)
            elif r < 0.18:
                txt = R.choice(FUN)
            elif r < 0.30:
                txt = "\u200e" + R.choice(MEDIA if who == A else MEDIA[:1] + MEDIA[2:3] * 2)
            elif r < 0.31:
                txt = "\u200eLlamada. " + str(R.randint(1, 40)) + " min"
            elif r < 0.312:
                txt = "\u200eSe eliminó este mensaje."
            elif r < 0.32:
                txt = R.choice(DAY) + " \u200e<Se editó este mensaje.>"
            elif r < 0.33:
                txt = "Mira qué foto \u200eimagen omitida"
            elif r < 0.335:
                txt = "Lista de la compra:\n- leche\n- huevos\n- chocolate 🍫"
            else:
                txt = R.choice(DAY)
            msgs.append((ts, who, txt))
        day += dt.timedelta(days=1)
    msgs.sort(key=lambda m: m[0])
    ios = [f"[{start.day}/{start.month}/{start.strftime('%y')}, {start.hour}:{start.minute:02d}:{start.second:02d}] {B}: \u200eLos mensajes y las llamadas están cifrados de extremo a extremo. Solo las personas en este chat pueden leerlos, escucharlos o compartirlos."]
    android = [f"{start.day}/{start.month}/{start.strftime('%y')}, {start.hour}:{start.minute:02d} - Los mensajes y las llamadas están cifrados de extremo a extremo. Nadie fuera de este chat, ni siquiera WhatsApp, puede leerlos ni escucharlos."]
    amap = {"imagen omitida": "<Multimedia omitido>", "sticker omitido": "<Multimedia omitido>", "audio omitido": "<Multimedia omitido>", "Video omitido": "<Multimedia omitido>", "GIF omitido": "<Multimedia omitido>"}
    for ts, who, txt in msgs:
        d = f"{ts.day}/{ts.month}/{ts.strftime('%y')}"
        pre = "\u200e" if txt.startswith("\u200e") else ""
        ios.append(f"{pre}[{d}, {ts.hour}:{ts.minute:02d}:{ts.second:02d}] {who}: {txt}")
        at = txt.replace("\u200e", "")
        at = amap.get(at, at).replace(" <Se editó este mensaje.>", " <Se editó este mensaje.>")
        if at.startswith("Llamada."):
            continue  # Android exports do not list calls
        android.append(f"{d}, {ts.hour}:{ts.minute:02d} - {who}: {at}")
    open(os.path.join(out, "chat_ios.txt"), "w", encoding="utf-8").write("\n".join(ios) + "\n")
    open(os.path.join(out, "chat_android.txt"), "w", encoding="utf-8").write("\n".join(android) + "\n")
    return len(ios)


PAL = [(255, 106, 19), (36, 56, 255), (255, 155, 203), (242, 238, 59), (27, 14, 7), (255, 246, 238), (143, 211, 255)]
FOLDERS = {"nieve enero": (2, "snow"), "cumple marzo": (1, "party"), "lisboa abril": (4, "city"), "playa julio": (3, "sea"),
           "fiestas agosto": (2, "party"), "conciertos septiembre": (2, "city"), "viena noviembre": (6, "city")}


def font(sz):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/Library/Fonts/Arial Bold.ttf", "C:/Windows/Fonts/arialbd.ttf"]:
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


def picture(path, label, theme, k, portrait, date=None):
    W, H = (1200, 1600) if portrait else (1600, 1200)
    sky = PAL[(k + len(label)) % 4]
    im = Image.new("RGB", (W, H), sky)
    d = ImageDraw.Draw(im)
    for i in range(0, H, 8):  # soft vertical gradient
        a = i / H
        c = tuple(int(sky[j] * (1 - a * 0.35) + 255 * a * 0.12) for j in range(3))
        d.line([(0, i), (W, i)], fill=c, width=8)
    d.ellipse([W * 0.68, H * 0.08, W * 0.9, H * 0.08 + W * 0.22], fill=PAL[3] if sky != PAL[3] else PAL[0])
    ground = PAL[5] if theme == "snow" else PAL[1] if theme == "sea" else PAL[4]
    if theme in ("snow", "city"):
        pts = [(0, H * .72)] + [(W * x / 8, H * (.55 + .12 * ((x * 37 + k) % 3) / 2)) for x in range(1, 8)] + [(W, H * .7), (W, H), (0, H)]
        d.polygon(pts, fill=ground)
    else:
        d.rectangle([0, H * .7, W, H], fill=ground)
        for r in range(5):
            y = H * .74 + r * 40
            d.arc([-40, y - 30, W + 40, y + 30], 0, 180, fill=PAL[5], width=6)
    # two abstract "figures" (circles + rounded bodies) - NOT people
    for j, col in enumerate([PAL[2], PAL[0] if sky != PAL[0] else PAL[1]]):
        cx = W * (0.42 + j * 0.16)
        top = H * 0.38
        d.ellipse([cx - 70, top - 70, cx + 70, top + 70], fill=col)
        d.rounded_rectangle([cx - 110, top + 90, cx + 110, H * 0.78], 60, fill=col)
    d.rounded_rectangle([40, 40, 40 + 30 * len(label) + 40, 120], 30, fill=PAL[4])
    d.text((70, 52), label.upper(), fill=PAL[5], font=font(48))
    ex = Image.Exif()
    if date:
        ex[0x0132] = date
    im.save(path, quality=88, exif=ex.tobytes() if date else b"")


def photos(out):
    root = os.path.join(out, "fotos")
    k = 0
    for f, (n, theme) in FOLDERS.items():
        os.makedirs(os.path.join(root, f), exist_ok=True)
        for i in range(n):
            portrait = (k % 3) != 1
            date = f"2026:{['01','03','04','07','08','09','11'][list(FOLDERS).index(f)]}:{10 + i:02d} 12:00:00" if k % 2 == 0 else None
            picture(os.path.join(root, f, f"IMG_{1000 + k}.jpg"), f"{f.split()[0]} {i + 1}", theme, k, portrait, date)
            k += 1
    return k


def money(out):
    rows = ["Title,Amount,Currency,Exchange rate,Amount in tricount currency (EUR),Date & time,Paid by,Category"]
    items = [("Cena en Alfama", 64.5, "2026-04-11", "Ana", "Food & drinks"), ("Tranvía 28", 12, "2026-04-11", "Leo", "Transport"),
             ("Hotel Lisboa", 286, "2026-04-10", "Leo", "Accommodation"), ("Pastéis de nata", 9.6, "2026-04-12", "Ana", "Food & drinks"),
             ("Vuelos Viena", 318.4, "2026-10-12", "Ana", "Transport"), ("Apartamento Viena", 402, "2026-11-06", "Leo", "Accommodation"),
             ("Schnitzel y strudel", 23.8, "2026-11-07", "Ana", "Food & drinks"), ("Entradas concierto", 96, "2026-09-03", "Leo", "Entertainment"),
             ("Súper semana", 71.35, "2026-02-08", "Ana", "Groceries"), ("Cine y palomitas", 26, "2026-02-14", "Leo", "Entertainment"),
             ("Regalo cumple", 150, "2026-03-21", "Ana", "Gifts"), ("Gasolina playa", 58.2, "2026-07-18", "Leo", "Transport")]
    for t, a, d, p, c in items:
        rows.append(f"{t},{a},EUR,1,{a},{d} 13:20,{p},{c}")
    open(os.path.join(out, "tricount.csv"), "w", encoding="utf-8").write("\n".join(rows) + "\n")
    rv = ["Type,Product,Started Date,Completed Date,Description,Amount,Fee,Currency,State,Balance",
          "CARD_PAYMENT,Current,2026-03-07 20:11:02,2026-03-08 09:00:00,Pizzeria Da Gino,-38.50,0.00,EUR,COMPLETED,400.00",
          "CARD_PAYMENT,Current,2026-07-19 14:02:00,2026-07-20 09:00:00,Chiringuito El Sol,-44.00,0.00,EUR,COMPLETED,356.00",
          "TOPUP,Current,2026-07-01 10:00:00,2026-07-01 10:00:00,Top-up by *1234,200.00,0.00,EUR,COMPLETED,556.00",
          "CARD_PAYMENT,Current,2026-11-08 19:30:00,2026-11-09 09:00:00,Cafe Zentral,-31.20,0.00,EUR,COMPLETED,324.80"]
    open(os.path.join(out, "revolut.csv"), "w", encoding="utf-8").write("\n".join(rv) + "\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="/tmp/wrapped-demo")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    print("chat lines:", chat(a.out))
    print("photos:", photos(a.out))
    money(a.out)
    print("wrote", a.out)
