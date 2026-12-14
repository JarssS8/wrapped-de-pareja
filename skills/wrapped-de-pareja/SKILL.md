---
name: wrapped-de-pareja
description: Builds a Spotify-Wrapped-style "year in review" for a couple (two people) from their WhatsApp chat export, a folder of photos and optional extras (Tricount, Revolut, Splitwise or bank CSV, hand-typed facts) as tap-through full-screen stories with chat stats, joke awards, a quiz, a trip map and photo months; use it for "wrapped de pareja", "wrapped con mi novia/novio", "resumen del año con mi pareja", "regalo de aniversario con nuestro chat", "nuestro año en historias", "couple wrapped", "year in review for my girlfriend/boyfriend/partner", "anniversary gift from our WhatsApp chat".
---

# Wrapped de pareja

Turns a couple's WhatsApp chat + photos into a romantic, funny, Instagram-stories-style
"year in review". Output: one portable folder (`index.html` + `img/`) that opens in any
browser, plus, only where a publishing tool exists, a claude.ai artifact.

Works with any agent that can run Python 3.10+ and look at images (Claude Code, Codex,
others). Nothing here needs Claude-only tools.

`<skill>` = this folder. Every script has `--help`.

```
pip install pillow emoji                  # required
pip install pillow-heif openpyxl          # iPhone HEIC photos / .xlsx expense files
pip install playwright && python3 -m playwright install chromium   # screenshots (step 8)
```
No Playwright? Open `index.html` in any browser at 360 and 430 px wide and screenshot by
hand; never skip the look-and-fix pass.

## Models: say this to the user before starting

The original was made in two passes by two models, and the result depends on it:
**Claude Opus** did the analysis and the content; **Fable** redesigned it using the
*taste* design skill. Recommend the same split, plainly, and say which model you are:

| pass | best | fallback |
|---|---|---|
| 1. Content: intake, parsing, stats, quotes, photo picks, copy | strongest reasoning model (Claude Opus or equivalent) | any strong model; double-check numbers against `stats.json` |
| 2. Design: screenshots, crops, rhythm, motion, polish | **Fable + taste skill** (`npx skills add Leonxlnx/taste-skill`) | the best design-capable model available + `references/design.md` followed to the letter |

If Fable is not available (e.g. in Codex), tell the user once that the design pass will be
done with the fallback, then do it properly. The template already implements the visual
system, so pass 2 is about photo choice, crops, copy rhythm and fixing what the
screenshots show, not about inventing a new look.

## Ground rules

1. **Couples only.** One 1-to-1 chat, two people. `analyze_whatsapp.py` stops on a group
   chat: ask for the couple's own chat instead. Tone: romantic + humour, never mean.
2. **Language.** Write everything in the language of the chat (packs: `es`, `en`; add
   others in `scripts/langpacks.py`) and in the couple's own register.
3. **Ask, don't assume.** Anything missing: ask for it, **one question per message**, with
   the exact steps to get it (`references/data-sources.md`). Question list and order:
   `references/intake.md`.
4. **Privacy first** (`references/privacy.md`): no chat line on screen unless the user
   approved that exact line; nothing from sensitive periods (bereavement, illness, a
   breakup...); no phone numbers, IBANs, addresses or third-party full names; a real
   couple's data never goes into this skill folder or anywhere public.
5. **Facts typed by the user are shown as given**, unmarked and uncorrected
   (e.g. "12 domingos de churros, gasto medio 6,40 €").
6. **The quiz only asks facts that no earlier story shows.**
7. **No copyrighted music files.** The song is a link chip; optional original in-page
   instrumental (WebAudio) that starts on the first tap and has a mute button.
8. **Never deliver without looking.** Photos are chosen from contact sheets, and every
   story is checked in screenshots at 360 and 430 px.

## Workflow

Work in a private folder outside the skill, e.g. `~/wrapped-work/` (`work/` below).

**1. Intake.** Follow `references/intake.md` one question at a time: chat, who is who,
nicknames, period, sensitive periods, how it started, photos, trips, manual facts, extra
files, next trip, song, dedication, style, surprise, output. Save to `work/intake.json`
(schema in intake.md; example in `examples/demo/intake.json`).

**2. Chat.** Needs the `.txt` export "Sin archivos" / "Without media".
```
python3 <skill>/scripts/analyze_whatsapp.py chat.txt --list-senders
python3 <skill>/scripts/analyze_whatsapp.py chat.txt --out work/stats.json --year 2026 \
   --names "Contact Name 🌸=Ana" --names "Leo García=Leo" --quotes work/quotes.json \
   [--exclude 2026-03-01:2026-03-20] [--keyword peque --keyword Lisboa]
```
Handles iOS/Android, 12 h/24 h, ES/EN, multi-line messages, emoji names, media markers,
calls, deleted/edited messages. `--from/--to` instead of `--year` for "since we met".
Read what it prints: gaps (WhatsApp truncates long exports: ask about them) and `CAREFUL`
lines (a highlight that falls in an excluded period: drop or reword that story).

**3. Quotes.** Show candidates from `work/quotes.json` (first messages, first "te quiero",
love/funny lines) **one at a time**: "¿Puedo usar esta? Sí / no / cambiarla". Copy only
approved lines into intake.json with `"approved": true`. `build.py` refuses the rest.

**4. Photos.** Ask for one folder with sub-folders named `<lugar> <mes>` (`lisboa abril`);
folder names are the reliable source of place and month because shared photos lose EXIF.
```
python3 <skill>/scripts/photos.py scan ~/Fotos/wrapped --out work/photos.json --thumbs work/thumbs --sheets work/sheets
```
**Open every numbered contact sheet in `work/sheets/` and look at it.** Choose by id:
both people visible, faces clear, a mix of close and wide shots, no near-duplicates.
Note where the faces are in each chosen photo; that becomes its `pos`. Check a tricky crop:
`photos.py crop --photos work/photos.json --id 7 --ratio 0.62 --pos "50% 20%" --out work/crop_7.jpg`.

**5. Extras (optional, money is opt-in).**
```
python3 <skill>/scripts/expenses.py tricount.csv revolut.csv --out work/expenses.json --year 2026 \
   --trip "Lisboa:2026-04-10:2026-04-13"
```

**6. Draft, then finish by hand.**
```
python3 <skill>/scripts/make_content.py --stats work/stats.json --intake work/intake.json \
   --photos work/photos.json [--expenses work/expenses.json] --out work/content.json
```
The draft is not a deliverable. Edit `work/content.json` (`references/content-schema.md`):
- Every photo carries a `"_todo"`: replace the placeholder id with your pick from the
  sheets, set `pos` (focal point), choose the `layout` that suits those photos
  (`references/design.md` §5), then delete the marker. Same for story-level `_todo`s.
- Rewrite the generic copy in the couple's voice (design.md §6). Use their nicknames,
  trips and jokes; one joke per story; no invented facts.
- Drop weak stories (a tiny streak, an award with a 3-2 score). Keep 20-32 stories in this
  order: intro, chat, numbers, awards/emoji, quiz, map, months, extras, countdown, final.
- Quiz: only facts absent from earlier stories (`make_content.py` prints the used ones).

**7. Build.**
```
python3 <skill>/scripts/build.py work/content.json --out work/out --photos work/photos.json
```
Refuses while a `_todo` or an unapproved quote is left (`--draft` builds a preview for
your own screenshots). `--fonts local` bundles the fonts for fully offline use.

**8. Screenshot, look, fix, repeat** (the design pass; at least one full round):
```
python3 <skill>/scripts/screenshot.py work/out/index.html --out work/shots --func
```
Takes 3-5 minutes (use a long timeout); `--only 14,15` re-shoots single stories. Open
every `work/shots/360/sheet_*.jpg` and `work/shots/430/sheet_*.jpg` and fix: cut heads or
faces (change `pos`, or swap the layout: narrow slots crop couples), text over busy photo
areas, weak contrast, overlaps, empty-looking stories, copy longer than two lines.
Rebuild and re-shoot until `RESULT: clean` and every story looks right at both widths.

**9. Deliver.**
- Always: the folder `work/out/` (zip it). Works from `file://`, any static host, a phone.
- Only if your environment has a claude.ai artifact publishing tool: publish `index.html`
  + `img/*` as a multi-file artifact (`references/workflow.md`; build without
  `--fonts local`). No such tool: skip it without comment.
- TV: mirror the phone (AirPlay/Chromecast), or open it in a desktop/TV browser: landscape
  shows the 9:16 story at full height; arrows and space work.
- Surprise: remind the user not to share the link before the day.

## Style

Default: **"como el nuestro"** (`"theme": {"preset": "nuestro"}`), the original's look:
flat colour fields (tangerine, cobalt, bubblegum, lemon, ink, milk), condensed Archivo
numerals, Fraunces italic accents, Caveat handwriting, stickers, polaroids, a real-coastline
map. Fully specified in `references/design.md`; change nothing unless asked.

Custom: if the user describes another mood ("más pastel", "noche y dorado", "verde y
rosa"), map it onto the same six colour roles and three font roles in `theme.colors` /
`theme.fonts` (design.md §7), fix any contrast warning `build.py` prints, and re-shoot
every story. Layout, motion and story structure stay the same.

## Files

- `scripts/analyze_whatsapp.py` chat to stats.json + quote candidates
- `scripts/photos.py` scan / contact sheets / export / crop preview
- `scripts/expenses.py` Tricount, Revolut, Splitwise, bank CSV/XLSX to expenses.json
- `scripts/make_content.py` drafts content.json (tracks facts used, for the quiz)
- `scripts/build.py` content.json to index.html + img/ (map baking, theme, privacy gates)
- `scripts/screenshot.py` screenshots, contact sheets, layout checks, functional test
- `scripts/langpacks.py` ES/EN dictionaries (media markers, stopwords, phrases, UI)
- `assets/template/` story engine, blocks, CSS; `assets/geo/` Natural Earth countries;
  `assets/fonts/` Archivo, Fraunces, Caveat (OFL)
- `references/` intake, data-sources, privacy, design, content-schema, workflow
- `examples/demo/` synthetic couple "Ana y Leo": `bash run_demo.sh` runs everything
