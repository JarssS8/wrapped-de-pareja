# Intake: questions to ask (one at a time)

Start by telling the user which model you are and the two-pass recommendation (SKILL.md
"Models").

Ask **one question per message** when the user is present, in the user's language, with
a suggested answer or example. Skip anything already answered. If the Wrapped is a
surprise, the user is the author and answers for both. Save answers in `work/intake.json`.

## Order

1. **Chat export.** "¿Me pasas el chat de WhatsApp exportado *sin archivos*?" + steps from
   `data-sources.md` (iPhone / Android). Run `analyze_whatsapp.py --list-senders`. More than
   two senders = a group chat: say this is for couples and ask for the 1-to-1 chat (a
   number change shows one person twice: see `--names` in `--help`).
2. **Who is who.** Show the two contact names found (they often contain emojis) and ask
   for the short display name of each and who is writing ("¿Quién eres tú?").
   -> `people`, `author`, `--names`.
3. **Nicknames.** "¿Os llamáis de alguna forma especial? (p. ej. «peque», «bebé», un mote solo vuestro)" ->
   `nicknames` + `--keyword`.
4. **Period.** "¿Calendario 2026 o desde el primer mensaje?" -> `--year` or `--from/--to`.
5. **Gaps / sensitive periods.** Show detected gaps ("hay un hueco del 3/5 al 20/6: ¿se
   cortó el chat?"). Ask: "¿Hay alguna época que prefieras dejar fuera (una pérdida, una
   mala racha)?" -> `--exclude`, never quote from there. Do not ask why.
6. **How it started.** Date + one or two lines of story ("nos conocimos en..."). ->
   `relationship_start`.
7. **First messages / quotes.** Present candidates from quotes.json **one by one**: "¿Puedo
   usar esta frase? Sí / no / cambiarla". Only approved go in (`"approved": true`).
8. **Photos.** "Una carpeta con subcarpetas `<lugar> <mes>` (p. ej. `lisboa abril`,
   `cumple marzo`). Originales si puedes (de la galería, no reenviados por WhatsApp). 2-8 por
   carpeta." Steps in `data-sources.md`.
9. **Trips list.** For each folder/trip: place, month (and dates if known), one memory.
   Coordinates: from EXIF GPS if present, otherwise look them up yourself (city centre is
   fine). Ask for the home town (start of the map route). -> `trips`, `home`.
10. **Manual facts.** "¿Algún dato que no salga del chat? (conciertos, rutas, series,
    noches de peli, un plan que salió mal...)". Shown as given. -> `facts`
    (ready-made story objects: ring, fact, receipt, ticket, tv, words, text).
11. **Extra files.** "¿Tenéis Tricount, cuenta conjunta, Revolut o Splitwise? Si quieres un
    ticket de gastos, exporta el CSV." -> `expenses.py`. Ask whether money should appear.
12. **Next trip.** Place + date for the live countdown (optional). -> `next_trip`.
13. **Song.** Title, artist, link (Spotify/YouTube/Apple). Offer also the original in-page
    instrumental ("música generada, sin copyright, con botón de silencio"). -> `song`, `synth`.
14. **Dedication.** Final sentence, the word in serif accent (usually the partner's name or
    nickname) and the signature. -> `dedication`.
15. **Style.** "¿El estilo original (colores planos: mandarina, cobalto, chicle, limón;
    números gigantes, stickers, polaroids) o me describes otro (colores, mood, tipografías)?"
    Default = original (`{"preset": "nuestro"}`). A description -> `theme.colors`/`theme.fonts`
    (design.md §7); show the user the first screenshots before finishing.
16. **Surprise?** If yes: no spoilers in names of files/links; remind not to share early.
17. **Output.** HTML folder (always). Artifact link too? (offer it only if you have a
    publishing tool.) Will they watch it on a phone or on the TV?

Before building, read the answers back in five lines and ask "¿Algo que cambiar?".
Minimum to start: chat export + names. Photos are needed for the photo stories; everything
else is optional and its story is simply left out.

## intake.json schema

```json
{
 "lang": "es",                         // es | en | another code added to langpacks.py
 "people": ["Ana", "Leo"],             // display order on the intro
 "author": "Leo",                      // who signs; right-hand bubbles in the chat story
 "year": 2026, "period": "year",
 "relationship_start": {"date": "2025-03-14", "story": "..."},
 "first_messages": [{"who": "Ana", "text": "...", "time": "19:02", "approved": true}],
 "first_love_quote": {"text": "Te amo", "approved": true},      // optional bubble
 "chat_note": "spoiler: ...", "chat_caption": "...",
 "home": {"name": "Casa", "lat": 39.47, "lon": -0.38},
 "trips": [{"place": "Lisboa", "month": 4, "lat": 38.72, "lon": -9.14, "country": "Portugal",
            "photos_folder": "lisboa abril", "title": "Lisboa", "text": "...", "layout": "quad"}],
 "nicknames": [{"word": "peque", "by": "Ana", "to": "Leo"}],
 "facts": [{"type": "ring", "kicker": "...", "value": 64, "heading": "...", "note": "..."}],
 "next_trip": {"place": "Roma", "date": "2027-03-20", "extra": "+ Florencia", "icon": "plane"},
 "song": {"title": "...", "artist": "...", "url": "https://..."}, "synth": true,
 "dedication": {"heading": "Gracias por este 2026,", "accent": "Ana.", "text": "...", "signature": "Leo"},
 "final_photo": 42,
 "theme": {"preset": "nuestro"},
 "surprise": true, "output": ["html", "artifact"]
}
```
`country` uses Natural Earth English names (Spain, United Kingdom, Czechia...); it is only
needed for the map heading count, the map itself detects countries from coordinates.
