# Design: the "como el nuestro" system

The template (`assets/template/`) already implements everything below. Read this before
editing content.json, choosing photos or restyling. If you have Fable + the taste skill,
use them for the design pass, but keep this system: the default promise of this skill is
that the result looks like the original.

## 1. Format

- Instagram-stories format: one full-screen story at a time, 9:16, max 480 px wide on
  desktop (rounded frame), full screen on phones. Landscape desktop/TV: 9:16 at full height.
- Engine: tap right 70 % = next, left 30 % = back; press and hold = pause (pause badge,
  CSS animations paused); progress bars on top; auto-advance 8 s (charts 9.5 s, chat
  ~12 s, map by number of places, awards 4.3 s per award); **no auto-advance on intro,
  quiz and final**; arrows + space on keyboards and TV remotes; restart button at the end.
- Story transition: slide in from the side 0.5 s, previous slides 28 % back and dims.
- Sizes are in `--u` (container units, ~1 % of width, capped by height) so every story
  scales from 320 to 480 px wide without reflow surprises. One-line giant words (the two
  names on the intro, the word of the year, award winners, the next destination) shrink
  automatically to fit; headings wrap. Keep headings to 2-3 lines anyway.
- `height:100%` (never 100vh on mobile), safe-area insets, `prefers-reduced-motion`
  turns animations off and shows final states.

## 2. Colour: flat fields

Each story is ONE flat colour field. No gradients except a dark scrim on full-bleed photos.

| role | name  | hex      |
|------|-------|----------|
| warm primary | tangerine `tan` | `#ff6a13` |
| cool primary | cobalt `cob`    | `#2438ff` |
| soft         | bubblegum `pink`| `#ff9bcb` |
| bright accent| lemon `lem`     | `#f2ee3b` |
| dark         | ink             | `#1b0e07` |
| light        | milk            | `#fff6ee` |
| alarm        | red             | `#e5301c` (stamps, hearts) |
| extra        | sky             | `#8fd3ff` (TV screen, confetti) |

Field -> text / accent pairs (`.t-*` classes, `bg` in content.json):
tan -> ink/milk · cob -> pink/lemon · pink -> cobalt/lemon · lem -> ink/tan ·
ink -> tan/lemon · milk -> ink/tan. Never put two stories with the same field in a row
(`make_content.py` already alternates). Photo stories avoid `ink` except full-bleed ones.

## 3. Type

- **Archivo** condensed (width 62 %, weight 900, line-height .9) for every number and
  heading: giant numerals (`.giant` ~34-44u), headings 12.4u, tabular figures.
- **Fraunces italic 800** for one accent word per story ("y contando", "amor", "Roma",
  the partner's name in the final). Use `*word*` in content.json. `__words__` paints a
  span of a heading in the field's accent colour (map heading: "__5 sitios,__ 3 países").
- **Caveat 700** for handwritten notes: polaroid captions, stickers, signature, asides
  ("spoiler: repetimos"). Use `~text~` or the `note`/`sticker` fields.
- Body 4.4u Archivo 500, max 31ch. Kicker (small label above the heading) 4u weight 750.
- Fonts come from Google Fonts only (artifact CSP); `--fonts local` bundles them for offline.

## 4. Visual vocabulary (what makes it look like ours)

Stickers (spinning starburst with handwritten text, spark, flower, heart, arrow), polaroids
with handwritten captions, postcards with drop shadow `0 1.8u 0 ink`, arches + round
portrait, film strips that scroll, passport-style ticket stamps on postcards, concert
ticket with barcode and a slammed "NO ASISTIDO" / "ASISTIDO" stamp, radial 24 h clock,
month bars + record-day calendar, streak dots (one per day), weekday bars, versus race with
a crown, phrase duel bars, award medals with confetti, receipts printing out under a shop
awning, percentage ring with an equaliser, TV set, live counters, map with the route drawn
segment by segment over a real coastline, falling snow/leaves/hearts, waves, mountains.

Motion: entrances once (rise, pop, drop with rotation, slam, line reveal), then gentle loops
(spin 20-50 s, float, beat, wobble). Ken Burns on photos (10 s). Counters count up with an
ease-out. Nothing loops faster than ~1 s except typing dots and equalisers.

## 5. Photo rules (lessons from the original)

1. **Choose by looking** at the numbered contact sheets (`photos.py scan`), never by file
   name. Prefer: both people visible, faces clear, a mix of close-ups and wide shots, one
   "postcard" image per trip. Avoid near-duplicates, screenshots, blurry night shots.
2. **Set `pos` (CSS object-position) for every photo.** Default "50% 35%" keeps faces in
   the upper third. Heads near the top edge (someone standing on something, selfies held high) need
   "50% 0%"-"50% 10%"; a couple on one side needs e.g. "72% 50%".
3. **Narrow slots crop couples.** Tall thin arches cut one person out. For a couple shot
   use `duo`, `grid3` top slot, `hero`, `full` or the wide `arches` (2 arches at 49 % + a
   round portrait) layout; keep portraits of one person for the round/narrow slots.
4. Portrait photos go to tall slots (arches, polaroids, strips), landscape to postcards,
   `grid3` top and `mosaic` bottom.
5. **Verify every photo story in screenshots at 360 and 430 px** and fix crops. Use
   `photos.py crop --ratio <slot w/h> --pos ...` to iterate quickly on one photo.
6. Export: JPEG/PNG/WebP only (HEIC is converted), <=1280 px for full-bleed/hero/final,
   <=1040 px elsewhere, quality ~78. 25-50 photos total is plenty.
7. Text never sits on a busy photo area: full-bleed stories have a dark scrim top and
   bottom; captions go under the stage.

### Photo layouts (`layout` in a photos story)

| layout | photos | look | best for |
|---|---|---|---|
| hero | 1 | big tilted card + handwritten `note`; with `deco` mountains/snow the card is square over a ridge, otherwise it fills the stage | one perfect photo |
| duo | 2 | two overlapping tilted cards | two couple photos |
| polaroids | 3 | three dropped polaroids with captions | casual moments |
| grid3 | 3 | wide top + two bottom tiles with tags | a place + details |
| postcards | 2-3 | two wide postcards + small card + travel stamps | city trips |
| quad | 3-4 | two tilted sides, centre card, bottom strip | busy month |
| trail | 3 | dashed path + cards (+ arrow sticker) | hikes, routes |
| mosaic | 3-4 | two tall tiles, wide bottom, round portrait | mixed day out |
| arches | 2-3 | two wide arches + round portrait + waves | beach, summer |
| full | 1-3 | full-bleed photo + up to 2 polaroids, title on top | a party, a big event |
| band | 1-2 | big photo + marquee band + polaroid + equaliser | concerts |
| strips | 4-8 | two scrolling film strips | long trips |

Decorations: `deco` = snow | leaves | hearts | mountains (hero) | none (arches without waves);
`sticker` = heart | flower | spark | arrow | burst.

## 6. Copy rules (romantic + humour)

- Write in the chat's language and in the couple's own register (their nicknames, their
  jokes). Short: headings 2-6 words, body <= 2 lines.
- One joke per story, at most. Tender is fine; mean is not. Never mock weight, money
  trouble, family or anything from a sensitive period.
- Numbers come from stats.json or from the user. **No invented specifics** (no made-up
  times, places or quotes). Manual facts appear exactly as the user typed them.
- Don't label a whole laugh total as one style ("1.200 HAHAHA"): say "risas escritas, casi
  todas «HAHAHA»" only when one style is >= 60 %.
- Love-phrase counts exclude false friends ("te quiero decir/preguntar...").
- The quiz uses facts that no earlier story showed (`_facts_used` lists the ones shown).
- Avoid AI tells (from the taste skill): no "journey/tapestry/testament", no "not X but Y"
  frames, no "The result? ..." reveals, no em-dash chains, no exclamation marks in body,
  no "X. Y." two-fragment headings on every story.

## 7. Custom palettes / moods

The user may describe another mood ("más pastel", "noche y dorado", "verde y rosa"). Map
it onto the same 6 roles in `content.json`:

```json
"theme": {"colors": {"tan": "#e07a5f", "cob": "#3d405b", "pink": "#f2cc8f", "lem": "#f4f1de",
                      "ink": "#1d1b22", "milk": "#fffaf3", "red": "#d1495b", "sky": "#81b29a"},
          "fonts": {"display": "Archivo", "serif": "Fraunces", "hand": "Caveat"}}
```

Rules: keep one dark (`ink`) and one light (`milk`); `tan` and `cob` must be strong and
different in hue; `lem` must read on `cob` and `ink`. `build.py` prints a contrast warning
for any field/text pair under 3:1: fix those. Fonts: any Google Fonts family. `display`
is used for headings and numerals only and should be condensed or heavy ("Anton", "Bebas
Neue", "Big Shoulders Display"); `serif` should have an italic ("Playfair Display",
"Instrument Serif"); `hand` is the handwriting ("Kalam", "Gochi Hand"). Body text stays in
Archivo unless you add `"body": "..."`. Custom fonts are not bundled: `--fonts local` does
not apply and `screenshot.py` loads them online, so check in the sheets that they really
loaded (a missing font shows as a plain system face) and that long names still fit.
Re-screenshot everything after a palette change.
