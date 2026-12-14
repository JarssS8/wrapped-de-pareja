# Workflow details: models, passes, outputs

## Two passes (as in the original)

1. **Content pass** (strong reasoning model, e.g. Claude Opus): intake, parsing, stats,
   quotes approval, photo selection by looking at contact sheets, draft content.json,
   copy. Build once.
2. **Design pass** (Fable + taste skill when available; otherwise the strongest design model
   + `design.md`): screenshot every story at 360x740 and 430x932, look at the sheets, fix
   crops (`pos`, layout), contrast, overlaps, rhythm of colours, copy length, empty space,
   animation timing; rebuild; repeat until clean. Then publish.

Say the recommendation to the user up front. If the session runs on one model only, do
both passes with it but keep them separate: finish the content, build, and only then
start looking at screenshots with design.md open.

Install the design skill where supported: `npx skills add Leonxlnx/taste-skill`. Its
website rules (one section per screen, footer, etc.) don't apply to stories; use its copy
tells, motion quality and "look at real renders" discipline.

## Checks before delivering

- `build.py` ran without `--draft` and without `--allow-unapproved`.
- `screenshot.py ... --func` prints `RESULT: clean` (0 page errors, 0 layout issues,
  functional checks ok: tap, hold, auto-advance, quiz/final not auto, restart).
- Every photo story looked at, at both widths; no cut heads; both people visible where
  intended.
- Every quote approved; nothing from excluded periods; numbers match stats.json or the
  user's own facts.
- Quiz questions are not repeated from earlier stories.
- The song link opens; the music button mutes.

## Outputs

**Portable folder (always).** `work/out/index.html` + `work/out/img/`. Zip it. Works from
`file://`, any static host (GitHub Pages, Netlify drop, a NAS), AirDrop to the phone.
Single-file alternative: not provided on purpose (base64 images make it heavy); if needed,
inline the images as data: URLs yourself.

**claude.ai artifact (only if a publishing tool exists in your environment).** Publish the
folder as a multi-file artifact: `index.html` as the entry plus every `img/*.jpg` at the
same relative path. Constraints the template already meets: scripts inline only; fonts
from Google Fonts only (don't use `--fonts local` here); images only from the artifact's
own relative files or data:/blob:; no fetch to other hosts; no alert/download/window.open
(the song chip is a plain link); JPEG/PNG/WebP only; `<meta name="claude:search">` right
after `<title>`. The artifact starts private; give the user the link and let them share.

**TV.** Best: open the link on the phone and mirror the screen (AirPlay to Apple TV /
smart TV, Chromecast "cast screen"). Alternative: open the HTML in the TV's browser or a
laptop on HDMI: landscape screens show the 9:16 story at full height; remote arrows and
OK/space work.

**Live parts.** "Days since the first message" and "days until the next trip" are
computed from the viewer's local date every time it opens.

## Updating later

Keep `work/` (intake.json, content.json, photos.json). To add a trip or fix a line, edit
content.json and rebuild; no need to re-run the analysis.
