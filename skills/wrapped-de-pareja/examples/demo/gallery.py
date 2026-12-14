#!/usr/bin/env python3
"""Test fixture: take a drafted content.json and append one story of EVERY block type and
photo layout (using the demo photos), so screenshot.py can check them all.

  python3 gallery.py work/content.json work/content_gallery.json
"""
import json
import sys

c = json.load(open(sys.argv[1], encoding="utf-8"))
P = lambda i, pos="50% 35%", tag="": {"id": i, "pos": pos, "tag": tag}  # noqa: E731
extra = [
    {"type": "photos", "month": "Mayo", "title": "Grid3", "text": "Layout grid3 (1 + 2).", "layout": "grid3", "photos": [P(3, tag="Uno"), P(4), P(5, tag="Tres")], "bg": "lem"},
    {"type": "photos", "month": "Junio", "title": "Postcards", "text": "Layout postcards + sellos.", "layout": "postcards", "photos": [P(15, tag="A"), P(16, tag="B"), P(17)],
     "stamps": [{"text": "LISBOA · ABRIL · 2026 ·", "mid": "LIS"}, {"text": "VIENA · NOVIEMBRE ·", "mid": "VIE"}], "bg": "tan"},
    {"type": "photos", "month": "Julio", "title": "Trail", "text": "Layout trail (ruta).", "layout": "trail", "photos": [P(7), P(8), P(9, tag="Meta")], "sticker": "arrow", "bg": "cob"},
    {"type": "photos", "month": "Agosto", "title": "Mosaic", "text": "Layout mosaic (2 + 1 + redondo).", "layout": "mosaic", "photos": [P(10, tag="Izq"), P(11, tag="Der"), P(12, tag="Abajo"), P(13)], "bg": "pink"},
    {"type": "photos", "month": "Agosto", "title": "Fiestas\ndel pueblo", "text": "Layout full (foto a sangre + polaroids).", "layout": "full", "photos": [P(10, "50% 40%"), {"id": 11, "cap": "la verbena"}, {"id": 12, "cap": "después"}], "bg": "ink"},
    {"type": "photos", "month": "Septiembre", "title": "Band", "text": "Layout band (marquesina).", "layout": "band", "band": "Concierto inventado · Zaragoza", "photos": [P(12), {"id": 13, "cap": "primera fila"}], "bg": "ink"},
    {"type": "photos", "month": "Enero", "title": "Hero", "text": "Layout hero con montañas y nieve.", "layout": "hero", "deco": "snow", "note": "primer día de nieve", "photos": [P(0)], "bg": "cob"},
    {"type": "photos", "month": "Abril", "title": "Quad", "text": "Layout quad.", "layout": "quad", "deco": "hearts", "photos": [P(3, tag="Uno"), P(4, tag="Dos"), P(5), P(6, tag="Cuatro")], "sticker": "flower", "bg": "milk"},
    {"type": "photos", "month": "Marzo", "title": "Polaroids", "text": "Layout polaroids.", "layout": "polaroids", "photos": [{"id": 2, "cap": "uno"}, {"id": 3, "cap": "dos"}, {"id": 4, "cap": "tres"}], "sticker": "heart", "bg": "pink"},
    {"type": "words", "kicker": "Nuestras palabras", "heading": "Lo que más\nnos decimos", "words": [["amor", 40], ["casa", 31], ["cena", 22], ["mañana", 20], ["peli", 18], ["pizza", 15], ["finde", 12], ["frío", 9], ["pan", 7], ["metro", 6]], "note": "Sin contar «que», «de» y compañía.", "bg": "lem"},
    {"type": "tv", "kicker": "La serie del año", "heading": "Una serie\ninventada", "note": "La que más vimos. Y aún quedan temporadas.", "bg": "pink"},
    {"type": "fact", "kicker": "Dato manual", "value": 12, "heading": "domingos de\nchurros", "sticker": "y ni uno\nsin chocolate", "text": "Dato escrito por la pareja, se muestra tal cual.", "bg": "tan"},
    {"type": "ticket", "pill": "Octubre", "heading": "Teníamos entradas.", "venue": "Teatro imaginario", "artist": "Obra\nInventada", "date_line": "Sábado 10 de octubre · 20:00", "meta": "2 entradas",
     "stamp": {"text": "NO ASISTIDO", "sub": "motivo: huelga de trenes", "kind": "missed"}, "after_heading": "Nos quedamos en el andén.", "after_text": "El tren no salió. La obra, sí.", "bg": "cob"},
    {"type": "receipt", "kicker": "Rutas de tapas de 2026", "value": 7, "heading": "rutas y en todas repetimos croquetas", "title": "Cuenta de tapas",
     "lines": [{"label": "Bares", "value": 23}, {"label": "Con croquetas", "value": "7 de 7"}, {"label": "Gasto medio", "value": "31,20 €"}], "total": {"label": "Total", "value": "≈ 218,40 €"}, "footer": "«la última y nos vamos» ×7", "bg": "pink"},
    {"type": "text", "kicker": "Texto libre", "heading": "Un bloque\n*comodín*", "text": "Para cualquier dato que no encaje en otro bloque.", "photo": P(19), "bg": "milk"},
    {"type": "countdown", "kicker": "Y lo que viene", "heading": "Próximo destino", "word": "París", "pill": "+ Versalles", "date": "2027-06-12", "text": "para el 12 de junio de 2027.", "icon": "eiffel", "bg": "cob"},
]
fin = c["stories"].pop()
c["stories"] += extra + [fin]
json.dump(c, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(c["stories"]), "stories")
