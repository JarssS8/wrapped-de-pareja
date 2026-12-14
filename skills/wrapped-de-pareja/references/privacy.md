# Privacy and sensitivity

A couple's chat is among the most private data a person has. Treat it that way.

## Hard rules

1. **No quote without approval.** No chat line appears in the Wrapped unless the user
   approved that exact line (or an edited version) in this conversation. Propose
   candidates one by one from `quotes.json`; record `"approved": true`. `build.py` refuses
   to build chat stories with unapproved messages (`--allow-unapproved` exists only for
   private drafts that are never shared).
2. **Sensitive periods are off-limits.** Ask once whether some period should be excluded
   (a death in the family, illness, a breakup, a crisis). Pass it as `--exclude` so no
   candidate quote, "first te quiero" or record day comes from it, do not mention it in
   copy, and do not ask for details. Counts still include those days: if the analyser
   prints `CAREFUL` (busiest month or longest streak inside the period), drop or reword
   that story instead of celebrating it.
   If you notice such a period yourself (e.g. condolence messages), avoid it and tell the
   user you left it out.
3. **Never on screen:** phone numbers, IBANs/card numbers, addresses, emails, IDs, health
   details, third-party full names (friends, family) unless the user explicitly asks, and
   anything sexual. `analyze_whatsapp.py` skips candidate quotes with long digit runs, URLs
   and emails, and `build.py` warns about phone/IBAN/e-mail/URL patterns in on-screen text,
   but read every line yourself.
4. **Money is opt-in.** Expenses appear only if the user wants them; prefer totals and
   categories over individual purchases.
5. **Keep real data out of shared places.** Work in a private folder. Never copy a real
   couple's chat, photos, stats or outputs into this skill, a repo or a public link.
   Delete intermediate files (thumbs, sheets, stats) when the user is done if they ask.
   `build.py` strips working notes (`_keys`) from the HTML and removes photos the stories
   do not use from `out/img/`, so the delivered folder holds only what is on screen.
6. **Artifacts start private.** Publishing to claude.ai creates a private artifact; only
   the user decides to share it. If it is a surprise, remind them not to share early.
7. **The other person.** The partner did not consent to the analysis. Keep it loving,
   avoid "exposing" stats (who apologises more is fine as a joke; who ignored whom during
   a fight is not).

## What stats.json contains

Counts only, plus the date/sender of the first message and of the first love phrases.
Message texts are written only to the quotes candidates file, which exists to be reviewed
with the user and then can be deleted.
