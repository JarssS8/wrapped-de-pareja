# Handoff: pass 1 (content) → pass 2 (design)

Wrapped de pareja for **Marta y Hugo 2026**. Hugo is the author and it's a **surprise**. Skill: `skills/wrapped-de-pareja/`, used unmodified.
Pass 1 was done by Claude (Opus-class). SKILL.md recommends Fable with the taste skill for pass 2; if it isn't available, use the fallback model with `references/design.md`.

## What I did
1. **Intake.** Answers come from `input/respuestas_usuario.md` and are saved in `intake.json`. Gaps and assumptions are listed below.
2. **Chat.** `--list-senders` returned 2 senders (`Hugo 🐻`, `Marta ✨`), so it's a 1-to-1 chat. I ran
   `analyze_whatsapp.py --year 2026 --names "Hugo 🐻=Hugo" --names "Marta ✨=Marta" --keyword Osito --keyword Martita`.
   - No gaps were found, there were no `CAREFUL` lines and nothing was excluded. I grepped for grief/illness words and found nothing.
   - The keywords "Osito" and "Martita" appear **0 times** in the chat, so no nickname counts are shown. "Martita" is only used in the copy: the dedication and the countdown.
   - The data looks synthetic, so most per-person stats are close to 50/50. Hourly activity is zero from 1 to 7 h, at 15 h and at 19 h, and the chat records no calls.
3. **Quotes.** Only the 3 opening messages are approved (21:14, 21:16, 21:17), as the user asked. Nothing else from `quotes.json` is used. The first «te amo» bubble is not shown; only its date and time appear on the counter card.
4. **Photos.** `photos.py scan` found 13 photos in 11 folders, none with EXIF data. I looked at the overview sheet (all 13 ids) and at the venecia, sanabria and sierra-nevada sheets. The other sheets each hold one photo, the same as in the overview. Every photo shows a couple, so I picked all 13 and set `pos` for each. I checked the Capadocia (id 3, ratio 0.8) and kayak (id 7, ratio 0.62) crops with `photos.py crop`; see `crops_check.jpg`.
5. **Expenses.** `expenses.py tricount.csv --year 2026`: 14 expenses, 2.143,80 €. No `--trip` ranges were given because trip dates are unknown. The user handed over the Tricount, so I read that as wanting money shown.
6. **Draft + manual edit** of `content.json`: 31 stories, no `_todo` left.
   - The copy is rewritten in the couple's voice. The chat note/caption, the trip texts, the awards, the streak, clock, phrases and months notes, and the emoji card are all built from stats.json, the Tricount, the photos or the user's answers.
   - **Awards** are cut to 3 (opens 184/160, night 1.274/1.213, laughs 1.438/1.382). The rest were near ties.
   - **Words** story added (top words from stats; "mercadillo" 992).
   - **Quiz** is hand-written, because make_content found 0 unseen facts with a clear winner. It has 4 questions, none of which an earlier story shows:
     - who starts more conversations: Marta, 196 vs 173 (stats)
     - who apologises more: Hugo, 486 vs 482 (stats)
     - who paid the balloon: Marta (Tricount)
     - who paid the camper: Hugo (Tricount)
   - **Map**: "11 escapadas, 5 países" (Spain, Turkey, Italy, Portugal, France). The route starts in Madrid and I removed Madrid's duplicate point; see the assumptions below.
   - **Manual facts** are shown as typed: "12 / cafés de domingo en el mismo bar" and "4 / plantas adoptadas y 3 siguen vivas".
   - **Countdown**: Japón, 2027-04-15. **Final**: photo id 1, "Gracias por este año, *Martita.* Por todos los que vienen." signed Hugo.
   - **Song**: "Hasta la raíz" by Natalia Lafourcade. I found no direct track link, so it's a Spotify *search* URL; the user said that was acceptable. synth is on.
   - **Theme**: `nuestro`. Backgrounds alternate with no repeats. The only `ink` photo story is a full-bleed one (Asturias).
7. **Build.** `build.py content.json --out out --photos photos.json` ran without `--draft` and without `--allow-unapproved`. It finished with no warnings: index.html (210 KB) and 13 images.

## Files (all in )
- `intake.json`: the intake answers. `_assumed` / `_layout_final` are working notes.
- `stats.json`, `quotes.json` (candidate quotes; only ids 0-2 are approved), `photos.json`, `thumbs/`, `sheets/`, `expenses.json`
- `content.json`: the finished content, used as build input.
- `out/index.html` + `out/img/00-12.jpg`: the Wrapped, built once.
- `crop_3.jpg`, `crop_7.jpg`, `crops_check.jpg`: crop previews.

## For pass 2 (design): things to look at
- **Photo layouts:**
  - full: Jan id0, Mar id2, May id4, Sep id10
  - hero: Feb id1 (hearts), Apr id3, Aug id9, Oct id11 (leaves), Dec id12
  - duo: Jun ids 5+6
  - arches: Jul ids 7+8 (2 photos, with waves)
- **Crops to check:**
  - The Sierra Nevada silhouettes are tiny.
  - id2 has its people low in the frame, near the bottom scrim and text.
  - id12 has faces near the top. I gave it hero rather than full because the full-bleed title would sit over the faces.
- Map labels are left at their defaults with 12 points, and Capadocia widens the extent a lot. Check that it stays readable.
- Several stories reuse the same photos: intro uses 1, 5, 10, 12 and 9, and the final uses id 1 again.
- The clock story will show odd empty hours (15 h and 19 h) because of the data.
- I took no screenshots and did no `screenshot.py` loop; that's pass 2.

## Unclear or broken in the skill
- **Bug:** `make_content.py` raises `KeyError: 'full'` when a trip in intake.json has `"layout": "full"`, even though design.md lists `full` as a layout. Its `want` dict has no `full` or `band`. Workaround: I used `hero` in intake and changed the stories to `full` in content.json.
- SKILL step 6 says to keep the order "…awards/emoji, quiz…", but make_content skips the quiz when there are fewer than 3 unseen facts. The skill doesn't say whether to write one by hand or leave it out. I wrote one.
- The order list has no slot for a `words` story; I put it after `phrases`.
- `--keyword` counts are an exact or case-sensitive match? It wasn't clear, so I grepped myself: the nicknames really are absent.
- Map: the schema says the first place is home, but nothing says what to do when home is also one of the trips (Madrid). I dropped the duplicate point and wrote the heading count by hand.
- Tricount categories look mislabelled in the source (góndola, kayak and hostal under "Comida"; mercadillo under "Viajes"). The receipt shows them as given.

## Intake questions the answers file didn't cover (my choices)
- **Home town** (map start): not given. I assumed **Madrid** and labelled it "Madrid", not "Casa". Ask the user.
- **Sensitive periods to exclude:** not answered. I excluded nothing and found nothing sensitive in the chat.
- **Relationship start date:** the concert date wasn't given, so I used the first message date, 2024-10-03 (the counter says "desde el primer mensaje").
- **Trip dates and coordinates:** I used city or region centres. For Asturias' "puente colgante" I used central Asturias (Oviedo area), and for Galicia I used Santiago.
- **Whether money should appear:** I took the Tricount as a yes. It shows totals and categories, the most expensive item, and two "who paid" quiz questions.
- **Phone or TV:** not answered. The template handles both.
- **Read-back confirmation** ("¿Algo que cambiar?"): no live user to ask, so it was skipped.
- **Surprise reminder:** don't share the link before the day.
