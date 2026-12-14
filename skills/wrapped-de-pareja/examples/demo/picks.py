#!/usr/bin/env python3
"""Demo stand-in for the agent's manual pass over the draft (SKILL.md step 6).

With a real couple YOU do this by hand: open the contact sheets, choose every photo by
looking, set its focal point ("pos"), write the copy the draft could not know, and delete
each "_todo" marker. The synthetic demo photos are all alike, so this script only confirms
the evenly spaced picks, sets the focal points, fills the two folders that had no trip in
intake.json and removes the markers, so build.py accepts the result as a deliverable.

  python3 picks.py work/content.json
"""
import json
import sys

path = sys.argv[1]
c = json.load(open(path, encoding="utf-8"))
COPY = {"cumple marzo": {"title": "Treinta\ny una vela de más", "text": "Tarta casera, vela torcida y un deseo que no se cuenta.", "note": "pide un deseo"},
        "fiestas agosto": {"title": "Fiestas del pueblo", "text": "Verbena, peñas y volver a casa de día."}}
for st in c["stories"]:
    for ph in st.get("photos") or []:
        ph.pop("_todo", None)
        ph["pos"] = "50% 42%"  # the demo figures stand in the middle of every picture
    if isinstance(st.get("photo"), dict):
        st["photo"].pop("_todo", None)
    if st.get("_todo"):
        st.update(COPY.get(st.get("_folder"), {}))
        st.pop("_todo")
json.dump(c, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("demo picks applied:", path)
