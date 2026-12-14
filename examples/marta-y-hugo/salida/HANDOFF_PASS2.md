# Handoff: pass 2 (design)

Wrapped de pareja for **Marta y Hugo 2026**. Pass 2 was done by Fable (model id `claude-fable-5-2`) with the taste skill installed in `./taste/` (`npx skills add Leonxlnx/taste-skill` worked; it installs as `design-taste-frontend`). The skill folder was used unmodified. Nothing was published.

## State
- `out/index.html` + `out/img/00-12.jpg`: final build, 31 stories, built without `--draft` or `--allow-unapproved`, no `_todo` left.
- `content.json`: final content. `content.pass1.json` is the untouched pass-1 version.
- `shots/360`, `shots/430`: last screenshots and contact sheets. `shots/extra360`, `shots/extra430`: award steps 2-3, quiz answers and result, map mid-route (taken by `extra.py`, my own helper; it does not inject the bundled fonts, so those shots show a fallback face).

## Final checks
- Last full run (`screenshot.py --func --wait 3300`): **0 page errors, 0 layout issues at both widths, all 15 functional checks ok, `RESULT: clean`.**
- After that run I changed one string (non-breaking spaces in the emoji card), rebuilt and re-shot only that story: clean. The functional test was not repeated on that last build.
- Not checked: the Spotify link opening (it is a search URL from pass 1) and the synth sound itself; only the mute button's visibility is tested.

## Rounds
Four screenshot/fix rounds, plus one single-story re-shoot:
1. Full shoot of the pass-1 build, both widths, all sheets looked at.
2. 12 changed stories re-shot.
3. 3 stories re-shot, then a full shoot with `--func`.
4. Full shoot with `--func` after the last copy fixes, plus the extra interactive states.

## What I changed
| story | problem seen | fix |
|---|---|---|
| words | Broken: the 18-word cloud ran over the heading and the note at both widths (the layout check did not flag it) | Cut to 8 words; heading split in two lines |
| versus | Lower half empty | Added a `twist` card: "En vídeos manda Hugo", 626 vs 670 (stats `kinds.video`, not shown anywhere else) |
| July (Sanabria) | `arches` with two landscape photos: the couple on the rock was cropped out, kayak cut at the edge | `postcards` layout, new `pos` for both, one stamp ("LAGO DE SANABRIA / JUL") |
| plants fact | Two near-empty `fact` stories in a row | Now a `ring` story on ink: 75 % ring, the fact as typed in the heading, "RIP a la cuarta. Lo intentó." |
| cafés fact | Empty, sticker text tight | Sticker on two lines; bottom line "Sale a uno al mes. Para 2027 hay margen de mejora." |
| map | Labels piled up over northern Spain; heading left "países" alone on a line | `label_pos` set per place, Asturias and Sanabria labels hidden (they still show in the route counter), heading broken after "11 escapadas," |
| intro | Kiss photo used three times (intro, February, final) | First intro card is now Capadocia |
| August (Cádiz) | Top third of the card was blown-out sky | `pos` 50% 75% |
| December | Same look as August (lem + heart) | tan field, spark sticker |
| emoji card | Copy unclear ("veces el segundo"), 4-line wrap with an orphan | "veces. Plata, con el ❤️ a solo 6." |
| countdown | 4-line text repeating the year from the pill | "para el 15 de abril. Ve haciendo la maleta, Martita." |
| weekdays | Note repeated the heading | "Sábados y domingos el chat cae a menos de un tercio." (2.280 and 2.096 vs about 7.800) |
| April, June | "incluido/incluida" three months running | Reworded April and June; July keeps "Kayak incluido" |

Checked and left as they were: final (faces clear above the text at both widths), Sierra Nevada, Picos, Asturias, Lisboa full-bleeds, Venice duo, chat, counter, clock, streak, phrases, receipt, quiz, awards.

## Decisions the user should confirm
- **The 75 % ring is derived** from "4 plantas adoptadas y 3 siguen vivas". The typed fact is still shown word for word, but ground rule 5 says manual facts appear "as given", so revert to a `fact` story if that reads as too much.
- **"Sale a uno al mes"** is arithmetic on the 12 cafés; same caveat.
- **Awards are a 3-0 sweep for Marta.** I left pass 1's selection alone and gave Hugo the video win in the versus twist instead.
- Pass 1's open assumptions still stand (Madrid as home, money shown, no excluded periods).

## Still weak
- The cafés `fact` story is still mostly empty between the heading and the bottom line; the template has nothing else to put there.
- July has an empty band between the postcards and the title (the third-photo slot), partly filled by the stamp.
- The October "Étretat" photo is plainly not Étretat (stock input); I did not swap it.

## Unclear or broken in the skill
- **`screenshot.py` default `--wait 1800` catches late count-ups mid-animation.** The record-day number showed 439 instead of 484 and the emoji card 7.371 instead of 7.536 in the "settled" shots. Counters with `data-at` of 1300-1500 ms finish around 2.8 s, and `seekEnd()` only jumps stories that have a `frame`. It looks like a wrong number in the product but is a screenshot artefact; `--wait 3300` fixes it. The script should finish counters when settling.
- **The layout check misses overlaps.** The words story was visibly broken and still reported "layout issues: 0"; the check only looks for off-screen text and tiny images.
- **`words` allows 18 words (schema says "max 18") but about 8 fit** at either width with counts on.
- **`--only` leaves stale files** when a story changes type (`27_fact.png` stayed next to `27_pod.png`), and the contact sheets are not regenerated for the full set.
- **Multi-step stories are shot once.** Awards 2+, quiz answers and the quiz result never appear in the sheets; I had to script them myself. `WRAPPED_TEST` has no step or quiz hook.
- **`postcards` first stamp collides with the mute button** at 360 px (stage top-right). I passed `[null, {...}]` to use only the second stamp; that works but is undocumented.
- **`fact` has no way to fill the stage** (no photo, no decoration beyond the sticker), so any fact story looks empty; design.md lists "empty-looking stories" as something to fix but gives no tool for it.
- **`ring` is styled for a podcast stat** (equaliser bars, moon/heart icon only); there is no neutral percentage block.
- The map has no way to tighten the extent when one far point (Capadocia) stretches it; `aspect` does not change the scale. Half the box is empty Africa.
- design.md says landscape photos go to postcards, but nothing in SKILL.md step 6 or `make_content.py` checks orientation against layout; pass 1 put two landscape photos in arches.
- The taste skill is a website-building skill (page plans, sections); only its copy tells and "look at real renders" discipline apply here, as workflow.md says. The install prints a "security audit skipped" warning without a GitHub token.
- Pass 1's `_facts_used` lists `audio`, `reply`, `sticker`, `pet`, `miss_you` although no story shows audio, reply or sticker stats; the list is not recomputed after stories are dropped by hand.
