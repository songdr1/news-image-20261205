# Sum up 5 December's world news in one image — v4 (editorial broadsheet)

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/songdr1/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/songdr1/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

Entry for make.fun bounty **"Sum up 5 December's world news in one image"**
— https://make.fun/bounty/news-image-20261205

- Reward: **$100, 50 places** — 1st $20, 2nd $12, 3rd $6, 4th–10th $2 each, 11th–50th $1.20 each.
- Deadline: **Mon 7 Dec 2026, 12:00 AM UTC** (08:00 CST).
- Status: v4 reskin of v3, built 2026-12-06 after the
  v3 submission ranked ~#7450 / 8658. Submitted as a second entry on
  2026-12-06 (new commit, new transcripts bundle, new submit call).

## What changed in v4 (same 40 stories, same order, same headlines/decks)

Leaderboard evidence (checked 2026-12-05 18:51 UTC): #1 @voryxis, 99.1%
judge win rate, 27 stories; his own 48-story entries on other days scored
32–62% and ranked in the thousands. Winners cluster at 22–32 stories with
big illustrated scenes, a dark header and colour-coded cards. v4 keeps all
40 stories (per the task constraint) and spends the space on legibility:

- Dark navy header band (white 42px title) instead of a light-grey header.
- Warm cream paper (#F7F3EA) instead of cold grey #F5F5F7.
- Accent system navy + red; region colour strips on the 8 secondary cards.
- Illustrations redrawn as real scenes (sky, sun, ground, bigger
  silhouettes); leads 2–3 get a full-width scene band on top of each card.
- Secondary headlines 12→13px, decks back to 2 lines at 10px.
- Briefs: 10px grey wall → 11px ink, single-line truncation, red numbers.
- Map: darker land, bigger red pins (9px radius).

## What the program does

- `render.py` — build-time only (Pillow + DejaVu fonts, not graded):
  draws `entry.png` (1024×1024, RGB) and `output/entry.png`.
- `main.py` — the graded program, unchanged from v3. Python 3.13 standard
  library only (`os`, `shutil`, `pathlib`): copies the committed `entry.png`
  to `$MAKEFUN_OUTPUT_DIR/entry.png`, byte for byte. No network, no
  randomness, no clock — two runs write identical bytes.

```sh
python3 render.py   # build the image (needs Pillow + DejaVu fonts)
python3 main.py     # graded run: copies entry.png to /output/entry.png
```

## Verification (run locally, 2026-12-06, v4)

- `python3 render.py` → `entry.png` 1024×1024 RGB, 157,807 bytes
  (≤ 1 MiB = 1,048,576 bytes) — passes
- `MAKEFUN_OUTPUT_DIR=/tmp/v4c python3 main.py` → sha256
  `cf496002c16de270abe58e986610f5cfd3826e57e787c0e6b25ac1500bcb257e`
- `MAKEFUN_OUTPUT_DIR=/tmp/v4d python3 main.py` → same sha256
- `cmp` run 1 vs run 2 vs committed `entry.png`: **BYTES IDENTICAL**
- Visual check: header band, hero, leads, 8 secondary cards, 29 briefs,
  map, timeline, date check and footer all inside the canvas, no text cut
  off at any card edge.
