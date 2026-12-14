# content.json schema (input of build.py)

```json
{
 "lang": "es", "year": "2026", "title": "Ana y Leo 2026",
 "people": [{"name": "Ana"}, {"name": "Leo"}],
 "theme": {"preset": "nuestro"},                 // "nuestro" = "original"; or {"colors": {...}, "fonts": {...}} (design.md §7)
 "music": {"song": {"title": "", "artist": "", "url": ""}, "synth": true, "volume": 0.16, "bpm": 84},
 "auto_ms": 8000,                                // default story duration
 "ui": {"hint": "..."},                          // optional overrides of langpacks UI strings
 "search": "...",                                // optional <meta name="claude:search">
 "stories": [ {...}, ... ]
}
```

Every story: `type` (below), optional `bg` (tan|cob|pink|lem|ink|milk), optional `auto`
(ms; 0 = wait for a tap). Keys starting with `_` are working notes: they are
stripped from the output, and any `_todo` left blocks `build.py` (use `--draft` to preview).
Text fields accept `**bold**`, `*serif accent*`, `__accent colour__`, `~handwritten~` and
`\n` (chat messages are shown as plain text). Values may be
numbers (formatted + animated count-up) or strings (shown exactly as given, e.g. "42,50 €").

**Photo object**: `{"id": 12, "pos": "50% 30%", "alt": "...", "tag": "Lisboa", "cap": "polaroid caption"}`
(`id` from photos.json, or `"src": "img/x.jpg"` relative to content.json). `pos` = CSS
object-position (focal point). `tag` = pill on the photo, `cap` = handwritten polaroid caption.

| type | fields |
|---|---|
| `intro` | `title_a`, `title_b`, `and`, `year`, `photos` (up to 5), `button`, `hint`, `song` (false hides chip) |
| `chat` | `kicker`, `heading`, `me` (name on the right), `contact` {`name`,`status`,`rename`}, `messages` [{`who`,`text`,`time`,`approved`}] (max 5, **approved only**), `note`, `caption` |
| `counter` | live days since `since` (YYYY-MM-DD): `kicker`, `unit`, `accent`, `sticker`, `card` {`kicker`,`text`,`bubble`,`meta`} |
| `bignum` | `kicker`, `value`, `unit`, `text`, `split` {`kicker`, `a`{label,value}, `b`{label,value}, `note`} |
| `versus` | `kicker`, `heading`, `a`{name,value}, `b`{name,value}, `note`, `twist` {`kicker`,`heading`,`split`,`note`} |
| `months` | `kicker`, `heading`, `value`, `unit`, `bars` [{label,value}], `hot` (index), `record` {`kicker`,`date`,`value`,`text`,`highlight`[dates]}, `note` |
| `streak` | `kicker`, `value` (days, dots capped at 120), `heading`, `from_label`, `to_label`, `note` |
| `weekdays` | `kicker`, `heading`, `days` [{label,value}] Mon..Sun, `sticker`, `note` |
| `clock` | `kicker`, `heading`, `accent`, `hours` [24 numbers], `center`, `center_sub`, `legend` [3], `note`, `aria` |
| `phrases` | `kicker`, `word`, `count`, `count_unit`, `names` [a,b], `rows` [{label,a,b}] (max 4), `note` |
| `awards` | `kicker`, `heading`, `items` [{`icon`,`title`,`winner`,`value`,`text`}] (max 6). Icons: sun bolt stk wav flag ja cam moon phone heart star chat |
| `emoji` | `kicker`, `emoji`, `count`, `unit`, `accent`, `card` {`value`,`text`,`prefix`} |
| `quiz` | `kicker`, `options` [two names], `questions` [{`q`,`answer`,`explain`}] (3-6, unseen facts only), `messages` {`full`,`good`,`bad`,`sub_full`,`sub_bad`} |
| `map` | `kicker`, `heading`, `places` [{`name`,`lat`,`lon`,`label`(bool),`label_pos`(right/left/above/below),`country`}] first = home; `country_names` {EnglishName: display}; `aspect` |
| `photos` | `month` (pill), `title`, `text`, `layout` (design.md §5), `photos`, `note` (hero: handwritten aside), `deco`, `sticker`, `stamps` [{text,mid}] (postcards), `band` (band) |
| `ticket` | `pill`, `heading`, `venue`, `artist`, `date_line`, `meta`, `stamp` {`text`,`sub`,`kind`: missed/attended}, `after_heading`, `after_text` |
| `receipt` | `kicker`, `value`, `heading`, `icons` (0-9 bags), `title`, `lines` [{label,value}], `total` {label,value}, `footer` |
| `ring` | `kicker`, `value` (0-100), `heading`, `accent`, `note`, `icon` (moon/heart) |
| `tv` | `kicker`, `heading`, `note`, `photo` (optional, on the screen) |
| `countdown` | live days until `date`: `kicker`, `heading`, `word`, `pill`, `text`, `icon` (plane/eiffel) |
| `words` | `kicker`, `heading`, `words` [[word,count]] (max 18), `counts` (false hides numbers), `note` |
| `fact` | `kicker`, `value`, `dec`, `heading`, `sticker`, `text` |
| `text` | `kicker`, `heading`, `text`, `photo` |
| `final` | `photo`, `heading`, `accent`, `text`, `signature`, `button`, `song` |

Add a new block: write `B.<type>=s=>({c:'class',h:`...`})` in `assets/template/blocks.js`
(+ CSS in `wrapped.css`), reuse `.a` entrance classes (`--d` = delay step), `md()` for text,
`im()` for photos, `cnt()` for animated numbers. Test with `examples/demo/gallery.py`.
