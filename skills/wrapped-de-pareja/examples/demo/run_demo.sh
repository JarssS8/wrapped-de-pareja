#!/usr/bin/env bash
# End-to-end test on the synthetic couple "Ana y Leo" (no real data).
#   bash run_demo.sh [/tmp/wrapped-demo]
set -euo pipefail
SK="$(cd "$(dirname "$0")/../.." && pwd)"; S="$SK/scripts"; D="${1:-/tmp/wrapped-demo}"
python3 "$SK/examples/demo/make_demo.py" --out "$D"
python3 "$S/analyze_whatsapp.py" "$D/chat_ios.txt" --list-senders
python3 "$S/analyze_whatsapp.py" "$D/chat_ios.txt" --out "$D/work/stats.json" --year 2026 \
  --names "Ana=Ana" --names "Leo=Leo" --quotes "$D/work/quotes.json" --keyword peque
python3 "$S/analyze_whatsapp.py" "$D/chat_android.txt" --out "$D/work/stats_android.json" --year 2026 --names "Ana=Ana" --names "Leo=Leo"
python3 "$S/photos.py" scan "$D/fotos" --out "$D/work/photos.json" --thumbs "$D/work/thumbs" --sheets "$D/work/sheets"
python3 "$S/expenses.py" "$D/tricount.csv" "$D/revolut.csv" --out "$D/work/expenses.json" --year 2026 \
  --trip "Lisboa:2026-04-10:2026-04-13" --trip "Viena:2026-11-06:2026-11-09"
python3 "$S/make_content.py" --stats "$D/work/stats.json" --intake "$SK/examples/demo/intake.json" \
  --photos "$D/work/photos.json" --expenses "$D/work/expenses.json" --out "$D/work/content.json"
# the draft still has "_todo" markers: a deliverable build must refuse it
if python3 "$S/build.py" "$D/work/content.json" --out "$D/out" --photos "$D/work/photos.json" 2>/dev/null; then
  echo "ERROR: build.py accepted a draft with _todo markers"; exit 1; else echo "ok: build.py refuses the unfinished draft"; fi
python3 "$SK/examples/demo/picks.py" "$D/work/content.json"   # stand-in for the agent's manual pass
python3 "$SK/examples/demo/gallery.py" "$D/work/content.json" "$D/work/content_gallery.json"
python3 "$S/build.py" "$D/work/content.json" --out "$D/out" --photos "$D/work/photos.json"
python3 "$S/build.py" "$D/work/content_gallery.json" --out "$D/out_gallery" --photos "$D/work/photos.json" --fonts local
python3 "$S/screenshot.py" "$D/out/index.html" --out "$D/shots" --func
python3 "$S/screenshot.py" "$D/out_gallery/index.html" --out "$D/shots_gallery" --sizes 360x740
echo "Open $D/out/index.html ; contact sheets in $D/shots/*/sheet_*.jpg"
