# Sum up 5 December's world news in one image — v3 (Apple style)

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/songdr1/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/songdr1/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

Entry for make.fun bounty **"Sum up 5 December's world news in one image"**
— https://make.fun/bounty/news-image-20261205

- Reward: **$100, 50 places** — 1st $20, 2nd $12, 3rd $6, 4th–10th $2 each, 11th–50th $1.20 each.
- Deadline: **Mon 7 Dec 2026, 12:00 AM UTC** (08:00 CST).
- Status: **NOT submitted yet.** v3 restyles v2 in Apple style. GitHub repo created: https://github.com/songdr1/news-image-20261205. Wallet linked, GitHub linked, transcripts ready; first submit attempt was refused only for missing make.fun badges in this README and repo About, now fixed here.

## What changed in v3 (Apple style)

Same 40 stories and content skeleton as v2, re-laid-out Apple style:
light clean background (#F5F5F7), white cards with 28px rounded corners
and soft blurred shadows, thin hairline dividers, one accent colour
(Apple blue #0071E3), neutral greys, generous whitespace, clean
sans-serif hierarchy (big bold title, grey subtitle, black headlines,
dark-grey body). No dense newspaper black rules, no dark blocks, no
one-big-colour-block per card. Secondary decks now get two lines
instead of one truncated line; long text is cut at word boundaries
with "…", never mid-word. Map continents slightly darkened for
contrast; lead illustrations restyled as soft pastel tiles.

## What the program does

- `render.py` — build-time only (Pillow + DejaVu fonts, not graded):
  draws `entry.png` (1024×1024, RGB) and `output/entry.png`.
- `main.py` — the graded program. Python 3.13 standard library only
  (`os`, `shutil`, `pathlib`): copies the committed `entry.png` to
  `$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output/entry.png`), byte for
  byte. No network, no randomness, no clock — two runs write identical
  bytes.

```sh
python3 render.py   # build the image (needs Pillow + DejaVu fonts)
python3 main.py     # graded run: copies entry.png to /output/entry.png
python3 main.py     # run again
sha256sum /output/entry.png   # same hash both times; see Verification
```

## The 40 stories (5 December 2026)

Full list with a source per story: **`SOURCES.md`**. Every story appeared
in a 5 Dec 2026 roundup (One Turn, Horizon, WION live, Meskerem morning
brief, Reuters via Minutes, and others); events that happened 4 Dec and
were first reported in the 5 Dec roundups are marked "reported 5 Dec".
Region counts: MIDDLE EAST 5 · EUROPE 6 · ASIA 6 · AMERICAS 7 · AFRICA 4 ·
MARKETS 3 · TECH 4 · SPORT 3 · SPACE / CLIMATE 2 = 40.

Leads: 1 F-16 down near Hormuz, pilot rescued · 2 Hostages seized at
Reko Diq mine · 3 Fujian tunnel fire kills 26.
Secondary: 4 Kyiv mall hit, ≥4 dead · 5 Blast kills 5 at Sarov nuclear
centre · 6 Tankers catch fire off UAE · 7 Bitcoin slides to $41,399
(−13.8%) · 8 US jobs fall by 6,000 · 9 Trump names Waltz press secretary ·
10 Bolton jailed for six months · 11 Floods hit Gaza tent camps.
Briefs 12–40: Papua unrest toll 62 · Tunisia migrant deaths · Mauritania
boat capsize · Gambia votes · Seychelles UN award · Russia summons UK/FR
envoys · France/UK fake-call row · Hezbollah protests · Saudi intercepts
Houthi missile · Havana leaflet drop · Argentina growth cut · US stocks
fall · Huang "I don't know" 250+ times · Nvidia filing delay · TSMC
+$100bn Arizona · Lagarde to lead WEF · India rate rise 50bp ·
billionaire wealth record · post-quantum panic · Europa Clipper slingshot ·
Trump pardons Billie Holiday · South Africa ODI series win · Sindarov
chess lead · Suruchi air-pistol bronze · Fort Hood firing squad · El Niño
strongest on record · Russian helicopter near Senkakus · Russia bases near
Finland · China "tested armed satellite" (alleged).

## Layout (1024×1024, Apple style)

Header: blue eyebrow date + "5 DEC" pill, big bold sans title "The World
in One Day", bold kicker line (top 3 stories), grey meta line, hairline
divider, one-line region counts (name in ink, count in Apple blue) ·
map card: light-blue map panel (coarse hand-drawn continent outlines,
stylised, not to scale) with 11 blue numbered pins + legend, UTC
timeline in one row (dayparts, no invented clock times) · hero lead
card (full width, pastel illustration tile) · 2 half-width lead cards
with small pastel icon tiles · "Top stories": 8 cards in 2×4, two-line
decks · "More news": 29 briefs in 3 columns · DATE CHECK in a soft
blue-tint card · sources footer.

## Verification (run locally, 2026-12-05, v3)

- `python3 render.py` → `entry.png` 1024×1024 RGB, 164,823 bytes
  (≤ 1 MiB = 1,048,576 bytes) — passes
- Run 1: `MAKEFUN_OUTPUT_DIR=/tmp/v3a python3 main.py` →
  sha256 `63137bf3c45e26f994622c120a473693687a09e217f029e6fce78e96571678a1`
- Run 2: `MAKEFUN_OUTPUT_DIR=/tmp/v3b python3 main.py` → same sha256
- `cmp` run 1 vs run 2: **BYTES IDENTICAL**
- Same sha256 for committed `entry.png` and `output/entry.png`
- `main.py` imports only `os`, `shutil`, `pathlib` — stdlib only, no
  network/time/random calls
- Visual check: all 40 headlines legible, no text cut off at any card
  edge, no mid-word truncation, map pins separated, timeline fits on
  one line, date-check and footer inside the canvas
- Note: local Python is 3.12.3; `main.py` uses no 3.13-only syntax and is
  written for the bounty runner's Python 3.13.

## Submission (NOT done yet)

To submit, the owner still has to, after confirming this entry:
1. Public GitHub repo created: https://github.com/songdr1/news-image-20261205
   (own account, created after the bounty opened, OSI licence — MIT
   `LICENSE` is included in this folder), with `main.py` at its root.
2. Attach the AI coding-agent transcripts of the sessions that built it.
3. Link a Solana wallet for the USDC payout (payout only; the wallet is
   not needed to build or test the program).
4. Submit the repo on make.fun before the deadline; the last submission
   before the deadline is the final entry.
