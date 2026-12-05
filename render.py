#!/usr/bin/env python3
"""Build-time renderer — v4, editorial broadsheet.

Pillow + DejaVu only. Writes entry.png (1024x1024) next to this file
and to output/entry.png. NOT the graded entry program: main.py
(stdlib only, unchanged from v3) copies the committed entry.png to
/output/entry.png, byte for byte.

v4 vs v3 — same 40 stories, same order, same headlines/decks, same
map pins, timeline, date check and sources. Only layout/visuals change,
driven by what the leaderboard winners do (checked 2026-12-05):

- #1 @voryxis, 99.1% judge win rate, 27 stories; his own 48-story
  entries on other days scored 32-62% and ranked in the thousands.
  Winners cluster at 22-32 stories with big illustrated scenes.
  Our 40 stories stay (task constraint), so v4 spends the space on
  legibility instead of density.
- Dark navy header band (white 42px title) instead of a light-grey
  header: reads as a newspaper at any size, gives a contrast anchor.
- Warm cream paper (#F7F3EA) instead of cold grey #F5F5F7.
- One accent system: navy + red, region colour strips on cards.
- Illustrations are real scenes again (sky, sun, ground, bigger
  silhouettes), not 56px flat glyphs; leads 2-3 get a full-width
  scene band on top of each card.
- Secondary headlines 12->13px, decks 10->11px single line.
- Briefs: 10px grey wall -> 11px ink, single-line truncation,
  red numbers, 22px pitch. Same 29 briefs, same height.
- Map: darker land, bigger red pins (9px radius, 9px numbers).
"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1024, 1024
BG = (247, 243, 234)          # warm cream paper
CARD = (255, 255, 255)
INK = (20, 24, 32)
BODY = (48, 52, 60)
GREY = (100, 104, 112)
FAINT = (140, 140, 145)
NAVY = (15, 27, 45)           # header band
NAVY2 = (27, 42, 66)
RED = (180, 35, 24)           # accent / numbers
BLUE = (29, 78, 137)          # Europe
TEAL = (14, 124, 107)         # Asia
PLUM = (107, 79, 161)         # Americas
GOLD = (176, 124, 4)          # Markets
LINE = (222, 216, 202)
CARD_LINE = (228, 222, 208)
MAP_BG = (222, 233, 242)
LAND = (168, 176, 186)
TINT = (233, 227, 213)         # date-check band
HDR_SUB = (216, 222, 233)
HDR_META = (147, 167, 191)
HDR_EYE = (157, 185, 220)

REGION_COLOR = {
    "MIDDLE EAST": RED,
    "EUROPE": BLUE,
    "ASIA": TEAL,
    "AMERICAS": PLUM,
    "MARKETS": GOLD,
}

FDIR = "/usr/share/fonts/truetype/dejavu"

def font(name, size):
    return ImageFont.truetype(os.path.join(FDIR, name), size)

SANS = lambda s: font("DejaVuSans.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)

def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def trunc(d, text, f, maxw):
    if d.textlength(text, font=f) <= maxw:
        return text
    while text and d.textlength(text + "\u2026", font=f) > maxw:
        text = text[:-1]
    cut = text.rfind(" ")
    if cut > len(text) * 0.5:
        text = text[:cut]
    return text + "\u2026"

def text(d, x, y, s, f, fill=INK, anchor="la"):
    d.text((x, y), s, font=f, fill=fill, anchor=anchor)

def centre(d, cx, y, s, f, fill=INK):
    d.text((cx, y), s, font=f, fill=fill, anchor="ma")

def soft_card(img, box, radius=24):
    """White rounded card with a soft blurred shadow."""
    x0, y0, x1, y1 = box
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.rounded_rectangle([x0, y0 + 3, x1, y1 + 3], radius=radius,
                         fill=(20, 20, 30, 22))
    layer = layer.filter(ImageFilter.GaussianBlur(6))
    img.alpha_composite(layer)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(box, radius=radius, fill=CARD + (255,),
                        outline=CARD_LINE + (255,), width=1)
    return d

def top_band(d, box, fill, radius=18):
    """Scene band: rounded top corners, square bottom corners."""
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, radius=radius, fill=fill)
    d.rectangle([x0, y1 - radius, x0 + radius, y1], fill=fill)
    d.rectangle([x1 - radius, y1 - radius, x1, y1], fill=fill)

# ---------------------------------------------------------------- stories
# (n, region, place, headline, deck, source, illustration-kind)
# Content identical to v3 — only layout/visuals changed in v4.
LEADS = [
    (1, "MIDDLE EAST", "Strait of Hormuz",
     "F-16 down near Hormuz; pilot rescued",
     "US jet down Friday; pilot ejected off Oman and was picked up by a drone boat. Iran claims friendly fire.",
     "ONE TURN \u00b7 WION", "jet"),
    (2, "ASIA", "Balochistan, Pakistan",
     "Hostages seized at Reko Diq mine",
     "BLF militants storm the copper-gold mine; five killed and hostages seized, including foreigners.",
     "ONE TURN \u00b7 HORIZON", "mine"),
    (3, "ASIA", "Fujian, China",
     "Fujian tunnel fire kills 26",
     "Truck fire in a highway tunnel; 26 dead, mostly from smoke, state media CCTV reports.",
     "CCTV VIA WION", "tunnel"),
]
SECONDARY = [
    (4, "EUROPE", "Kyiv, Ukraine", "Kyiv mall hit; at least 4 dead",
     "Missile hits the Oasis centre; 12 wounded. EU says civilian strikes may be war crimes.", "kyiv"),
    (5, "EUROPE", "Sarov, Russia", "Blast kills 5 at nuclear centre",
     "Explosion at the Sarov research centre; no threat to the public, authorities say.", "blast"),
    (6, "MIDDLE EAST", "Fujairah, UAE", "Tankers catch fire off UAE",
     "Two tankers burn after attacks near Hormuz; Indian-flagged tanker hit, 33 aboard.", "tanker"),
    (7, "MARKETS", "Global", "Bitcoin slides to $41,399",
     "Down 13.8% in a day, near a three-year low; over $400bn wiped out in two days.", "coin"),
    (8, "AMERICAS", "Washington, US", "US jobs fall by 6,000",
     "November payrolls fell against +90,000 expected; jobless rate 4.0%.", "jobs"),
    (9, "AMERICAS", "Washington, US", "Trump names Waltz press secretary",
     "UN ambassador Mike Waltz takes the podium from 1 January, third in the term.", "podium"),
    (10, "AMERICAS", "Washington, US", "Bolton jailed for six months",
     "Ex-national security adviser sentenced for keeping classified documents.", "court"),
    (11, "MIDDLE EAST", "Gaza", "Floods hit Gaza tent camps",
     "Twelve camps flooded overnight as storms hit; meningitis cases rise.", "tent"),
]
BRIEFS = [
    (12, "Papua, Indonesia", "Papua unrest toll reaches 62"),
    (13, "Tunisia", "At least 23 migrants dead off Tunisia; four children among them"),
    (14, "Off Mauritania", "More than 100 dead as migrant boat capsizes"),
    (15, "Banjul, Gambia", "Gambians vote as Barrow seeks a third term"),
    (16, "Victoria, Seychelles", "Seychelles wins UN Champion of the Earth award"),
    (17, "Moscow, Russia", "Russia summons UK and French envoys over a fake transcript"),
    (18, "Paris / London", "France and UK denounce fake-call disinformation"),
    (19, "Beirut, Lebanon", "Hezbollah protests turn tense in the capital"),
    (20, "Riyadh, Saudi Arabia", "Saudi Arabia intercepts Houthi missile aimed at Riyadh"),
    (21, "Havana, Cuba", "Plane drops leaflets over Havana calling for elections"),
    (22, "Buenos Aires, Argentina", "OECD cuts Argentina growth forecast to 0.8%"),
    (23, "New York, US", "US stocks fall on AI worries: S&P -1.47%, Nasdaq -2.37%"),
    (24, "Washington, US", "Huang said \u201cI don\u2019t know\u201d 250+ times in testimony"),
    (25, "Santa Clara, US", "Nvidia delays quarterly filing, citing control weaknesses"),
    (26, "Phoenix, US", "TSMC adds $100bn to its Arizona buildout"),
    (27, "Davos, Switzerland", "Lagarde chosen to lead the World Economic Forum"),
    (28, "Mumbai, India", "India\u2019s central bank raises rates by 50 basis points"),
    (29, "Zurich, Switzerland", "Billionaire count and wealth hit a record, UBS says"),
    (30, "Global", "Post-quantum panic hits computer security worldwide"),
    (31, "Jupiter route", "Europa Clipper slingshots past Earth on its way to Jupiter"),
    (32, "Washington, US", "Trump posthumously pardons jazz singer Billie Holiday"),
    (33, "Gqeberha, South Africa", "South Africa seal ODI series with a 123-run win"),
    (34, "Geneva, Switzerland", "Sindarov keeps chess title lead after draw with Gukesh"),
    (35, "Rome, Italy", "Suruchi wins air-pistol bronze at the ISSF World Cup Final"),
    (36, "Fort Hood, US", "Fort Hood shooter faces firing-squad execution"),
    (37, "Global", "El Ni\u00f1o is strongest on record, UN weather agency says"),
    (38, "Senkaku Islands", "Japan reports Russian helicopter near the Senkakus"),
    (39, "Narva, Estonia", "Russia expands bases near Finland as Estonia closes a border"),
    (40, "Beijing, China", "China \u2018tested armed satellite\u2019, reports say; claim unconfirmed"),
]
REGIONS = [
    ("Middle East", 5), ("Europe", 6), ("Asia", 6), ("Americas", 7),
    ("Africa", 4), ("Markets", 3), ("Tech", 4), ("Sport", 3),
    ("Space & Climate", 2),
]
PINS = [
    (1, "Hormuz", 56, 26, 8, 10), (2, "Fujian", 118, 26, -12, -8),
    (3, "Reko Diq", 62, 29, -6, -10),
    (4, "Kyiv", 30, 50, -14, -8), (5, "Sarov", 43, 54, 16, -6),
    (6, "Gaza", 34, 31, 6, 12),
    (7, "Washington", -77, 39, 0, 0), (8, "Banjul", -16, 13, 0, 0),
    (9, "Tunis", 10, 37, -16, 8),
    (10, "Papua", 138, -4, 0, 12), (11, "Senkaku", 128, 26, 26, -8),
]
TIMELINE = [
    ("OVERNIGHT", "Gaza camps flood"),
    ("MORNING", "Kyiv mall hit"),
    ("MIDDAY", "Fujian toll reaches 26"),
    ("AFTERNOON", "F-16 rescue confirmed"),
    ("EVENING", "Bitcoin slides"),
    ("NIGHT", "Gambia votes"),
]

CONTINENTS = {
    "NA": [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66),
           (-80, 73), (-65, 60), (-55, 47), (-70, 42), (-75, 35), (-80, 26),
           (-85, 20), (-90, 15), (-95, 18), (-105, 22), (-115, 30), (-125, 40),
           (-140, 60), (-165, 60)],
    "SA": [(-80, 10), (-70, 12), (-60, 8), (-50, 0), (-40, -5), (-35, -8),
           (-40, -20), (-50, -30), (-60, -35), (-70, -50), (-75, -35),
           (-80, -20), (-80, -5)],
    "AF": [(-10, 35), (0, 35), (10, 37), (20, 32), (30, 31), (35, 28),
           (40, 15), (45, 10), (50, 0), (40, -10), (35, -20), (30, -30),
           (20, -35), (15, -25), (10, -15), (5, 5), (-5, 5), (-15, 15)],
    "EU": [(-10, 36), (-5, 43), (0, 44), (5, 43), (10, 45), (15, 44),
           (20, 40), (25, 36), (30, 36), (25, 42), (20, 45), (15, 50),
           (10, 55), (5, 58), (0, 55), (-5, 50), (-10, 45)],
    "AS": [(30, 36), (40, 40), (50, 45), (60, 50), (70, 55), (80, 60),
           (90, 65), (100, 68), (110, 70), (120, 72), (130, 70), (140, 65),
           (150, 60), (160, 60), (160, 50), (150, 45), (140, 40), (130, 35),
           (125, 30), (120, 25), (110, 20), (105, 10), (100, 8), (95, 15),
           (90, 20), (85, 25), (80, 15), (75, 10), (70, 20), (65, 25),
           (60, 30), (55, 28), (50, 30), (45, 28), (40, 35), (35, 36)],
    "OC": [(113, -22), (120, -15), (130, -12), (140, -15), (145, -20),
           (150, -25), (145, -35), (135, -38), (125, -35), (115, -30)],
}

# ---------------------------------------------------------------- drawing
def scene(d, box, kind):
    """A richer illustrated scene that fills its whole box.
    Same three motifs as v3, redrawn bigger with sky, sun and ground."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    cx = (x0 + x1) // 2
    if kind == "jet":
        d.rectangle(box, fill=(186, 214, 235))
        d.rectangle([x0, y1 - 12, x1, y1], fill=(120, 160, 195))
        d.ellipse([x1 - 46, y0 + 6, x1 - 18, y0 + 34], fill=(255, 205, 92))
        d.ellipse([x0 + 18, y0 + 10, x0 + 52, y0 + 22], fill=(255, 255, 255))
        d.ellipse([x0 + 90, y0 + 26, x0 + 118, y0 + 34], fill=(255, 255, 255))
        # jet silhouette, larger and centred
        jx, jy = cx - 20, y0 + h // 2 - 4
        d.polygon([(jx - 78, jy + 2), (jx + 52, jy - 6), (jx + 74, jy),
                   (jx + 52, jy + 6), (jx - 78, jy + 8)], fill=(44, 58, 74))
        d.polygon([(jx - 8, jy + 4), (jx + 10, jy + 22), (jx + 24, jy + 4)],
                  fill=(44, 58, 74))
        d.polygon([(jx - 56, jy), (jx - 46, jy - 12), (jx - 36, jy)],
                  fill=(44, 58, 74))
        for i in range(5):
            rx = x0 + 20 + i * 46
            d.rectangle([rx, y1 - 6, rx + 22, y1 - 3], fill=(255, 255, 255))
    elif kind == "mine":
        d.rectangle(box, fill=(240, 225, 190))
        d.ellipse([x1 - 44, y0 + 6, x1 - 16, y0 + 34], fill=(255, 205, 92))
        d.polygon([(x0, y1), (x0 + w * 0.32, y0 + 8), (x0 + w * 0.62, y1)],
                  fill=(196, 162, 108))
        d.polygon([(x0 + w * 0.45, y1), (x0 + w * 0.78, y0 + 14),
                   (x1, y1)], fill=(170, 136, 86))
        # A-frame mine headframe with wheel
        hx = x0 + w * 0.68
        d.line([hx - 26, y1, hx, y0 + 6], fill=(90, 90, 90), width=3)
        d.line([hx + 26, y1, hx, y0 + 6], fill=(90, 90, 90), width=3)
        d.line([hx - 16, y1 - 12, hx + 16, y1 - 12], fill=(90, 90, 90), width=3)
        d.ellipse([hx - 9, y0 + 2, hx + 9, y0 + 20],
                  outline=(90, 90, 90), width=3)
    elif kind == "tunnel":
        d.rectangle(box, fill=(33, 39, 56))
        # tunnel mouth: top half of an arch only, so it reads as a
        # tunnel, not an oval ring
        d.arc([cx - 52, y0 - 26, cx + 52, y1 + 22], 180, 360,
              fill=(214, 170, 100), width=3)
        d.arc([cx - 38, y0 - 14, cx + 38, y1 + 10], 180, 360,
              fill=(255, 205, 92), width=2)
        d.polygon([(cx - 13, y1 - 4), (cx - 4, y0 + 14), (cx + 4, y0 + 22),
                   (cx + 13, y1 - 4)], fill=(255, 149, 40))
        d.polygon([(cx - 5, y1 - 4), (cx, y0 + 26), (cx + 5, y1 - 4)],
                  fill=(255, 214, 90))
        for i in range(4):
            rx = x0 + 14 + i * 30
            d.rectangle([rx, y1 - 5, rx + 14, y1 - 2], fill=(200, 200, 200))

def draw_map(d, x0, y0, w, h):
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=14, fill=MAP_BG)
    def px(lon, lat):
        return x0 + (lon + 180) / 360.0 * w, y0 + (80 - lat) / 140.0 * h
    for pts in CONTINENTS.values():
        d.polygon([px(lon, lat) for lon, lat in pts], fill=LAND)
    for n, name, lon, lat, dx, dy in PINS:
        x, y = px(lon, lat)
        x, y = x + dx, y + dy
        d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=RED,
                  outline=(255, 255, 255), width=2)
        text(d, x, y - 7, str(n), SANS_B(9), fill=(255, 255, 255), anchor="ma")

def seg_line(d, segments, cx, y):
    total = sum(d.textlength(t, font=f) for t, f, _ in segments)
    x = cx - total / 2
    for t, f, fill in segments:
        d.text((x, y), t, font=f, fill=fill)
        x += d.textlength(t, font=f)

def draw_page():
    img = Image.new("RGBA", (W, H), BG + (255,))
    d = ImageDraw.Draw(img)
    M = 36
    CW = W - 2 * M
    CX = W // 2

    # ---- dark navy header band, full bleed, 0..124
    d.rectangle([0, 0, W, 124], fill=NAVY)
    text(d, M, 16, "SATURDAY, 5 DECEMBER 2026", SANS_B(11), fill=HDR_EYE)
    pill = "5 DEC"
    pw = d.textlength(pill, font=SANS_B(12)) + 28
    d.rounded_rectangle([W - M - pw, 14, W - M, 40], radius=13,
                        outline=(255, 255, 255), width=1)
    centre(d, W - M - pw / 2, 20, pill, SANS_B(12), fill=(255, 255, 255))
    text(d, M, 34, "The World in One Day", SANS_B(42), fill=(255, 255, 255))
    text(d, M, 88,
         "F-16 down near Hormuz  \u00b7  Hostages seized at Reko Diq  \u00b7  Fujian tunnel fire kills 26",
         SANS_B(12), fill=HDR_SUB)
    text(d, M, 106, "40 stories  \u00b7  9 regions  \u00b7  Every story dated 5 Dec 2026",
         SANS(11), fill=HDR_META)

    # ---- region counts: name ink, count red
    segs = []
    for i, (name, cnt) in enumerate(REGIONS):
        if i:
            segs.append(("   \u00b7   ", SANS(11), FAINT))
        segs.append((name, SANS_B(11), INK))
        segs.append((" %d" % cnt, SANS_B(11), RED))
    seg_line(d, segs, CX, 138)

    # ---- map card
    d = soft_card(img, [M, 158, W - M, 282], radius=24)
    draw_map(d, M + 16, 170, 584, 88)
    text(d, 652, 166, "Where it happened", SANS_B(11), fill=INK)
    for i, (n, name, lon, lat, dx, dy) in enumerate(PINS):
        col = 0 if i < 6 else 1
        row = i if i < 6 else i - 6
        lx = 652 + col * 168
        ly = 184 + row * 12
        d.ellipse([lx, ly + 1, lx + 9, ly + 10], fill=RED)
        text(d, lx + 4, ly - 1, str(n), SANS_B(7), fill=(255, 255, 255), anchor="ma")
        text(d, lx + 14, ly, name, SANS(10), fill=BODY)
    tx = M + 16
    for part, item in TIMELINE:
        text(d, tx, 264, part, SANS_B(9), fill=RED)
        tw = d.textlength(part, font=SANS_B(9))
        text(d, tx + tw + 6, 264, item, SANS(9), fill=BODY)
        tx += tw + 6 + d.textlength(item, font=SANS(9)) + 16

    # ---- hero lead (lead 1, full width) with a real scene tile
    n, region, place, head, deck, src, kind = LEADS[0]
    d = soft_card(img, [M, 294, W - M, 390], radius=24)
    text(d, M + 24, 306, "%d  \u00b7  %s \u2014 %s" % (n, region, place.upper()),
         SANS_B(10), fill=RED)
    text(d, M + 24, 322, head, SANS_B(23), fill=INK)
    lines = wrap(d, deck, SANS(13), 600)
    yy = 356
    for ln in lines[:2]:
        text(d, M + 24, yy, ln, SANS(13), fill=BODY)
        yy += 16
    scene(d, (W - M - 312, 306, W - M - 24, 378), kind)

    # ---- leads 2-3: scene band on top, headline + one-line deck
    lead_w = (CW - 12) // 2
    for i, (n, region, place, head, deck, src, kind) in enumerate(LEADS[1:]):
        x = M + i * (lead_w + 12)
        cw = lead_w
        d = soft_card(img, [x, 402, x + cw, 502], radius=24)
        band_fill = {"jet": (186, 214, 235), "mine": (240, 225, 190),
                     "tunnel": (33, 39, 56)}[kind]
        top_band(d, [x, 402, x + cw, 446], band_fill, radius=24)
        scene(d, (x + 8, 406, x + cw - 8, 442), kind)
        text(d, x + 16, 454, "%d  \u00b7  %s \u2014 %s" % (n, region, place.upper()),
             SANS_B(9), fill=RED)
        text(d, x + 16, 468, trunc(d, head, SANS_B(15), cw - 32),
             SANS_B(15), fill=INK)
        text(d, x + 16, 488, trunc(d, deck, SANS(10), cw - 32),
             SANS(10), fill=GREY)

    # ---- secondary: section label + 2 rows x 4 cards, region colour strip
    text(d, M, 516, "Top stories", SANS_B(13), fill=INK)
    for i, (n, region, place, head, deck, kind) in enumerate(SECONDARY):
        col, row = i % 4, i // 4
        x = M + col * (229 + 12)
        y = 532 + row * 88
        cw, ch = 229, 82
        d = soft_card(img, [x, y, x + cw, y + ch], radius=20)
        rc = REGION_COLOR[region]
        d.rectangle([x + 20, y, x + cw - 20, y + 4], fill=rc)
        text(d, x + 12, y + 12, "%d" % n, SANS_B(9), fill=RED)
        text(d, x + 26, y + 12, "%s \u2014 %s" % (region, place.upper()),
             SANS_B(8), fill=GREY)
        lines = wrap(d, head, SANS_B(13), cw - 24)
        yy = y + 26
        for ln in lines[:2]:
            text(d, x + 12, yy, ln, SANS_B(13), fill=INK)
            yy += 15
        lines = wrap(d, deck, SANS(10), cw - 24)
        yy = y + 58
        for ln in lines[:2]:
            text(d, x + 12, yy, ln, SANS(10), fill=GREY)
            yy += 11

    # ---- briefs: 3 columns, 11px ink, single line, red numbers
    text(d, M, 716, "More news", SANS_B(13), fill=INK)
    text(d, W - M, 718, "29 more stories, all 5 Dec 2026", SANS(10), fill=GREY, anchor="ra")
    cols = [BRIEFS[0:10], BRIEFS[10:20], BRIEFS[20:29]]
    col_w = (CW - 2 * 14) // 3
    for ci, col in enumerate(cols):
        x = M + ci * (col_w + 14)
        yy = 734
        for (n, place, head) in col:
            full = "%s \u2014 %s" % (place, head)
            text(d, x, yy, "%d." % n, SANS_B(11), fill=RED)
            text(d, x + 26, yy, trunc(d, full, SANS(11), col_w - 26),
                 SANS(11), fill=BODY)
            yy += 22

    # ---- date check + footer
    d.rounded_rectangle([M, 956, W - M, 982], radius=13, fill=TINT + (255,))
    dc = ("Date check \u2014 Every story above appeared in a 5 Dec 2026 roundup.  "
          "Left out: Ethiopia parliament vote (3 Dec); Miami Heat 125\u2013121 Wizards (3 Dec).")
    centre(d, CX, 965, trunc(d, dc, SANS(10), CW - 32), SANS(10), fill=BODY)
    centre(d, CX, 990,
           "Sources: One Turn 5 Dec 2026 \u00b7 Horizon 5 Dec 2026 \u00b7 WION live 5 Dec 2026 \u00b7 Reuters \u00b7 AP \u00b7 BBC \u00b7 CCTV \u00b7 IANS \u00b7 Full list: SOURCES.md",
           SANS(9), fill=GREY)
    centre(d, CX, 1003,
           "Map outlines are coarse and stylised, not to scale. Illustrations drawn in code. 40 stories, all dated 5 Dec 2026.",
           SANS(9), fill=GREY)
    return img.convert("RGB")

if __name__ == "__main__":
    img = draw_page()
    here = os.path.dirname(os.path.abspath(__file__))
    img.save(os.path.join(here, "entry.png"), optimize=True)
    outdir = os.path.join(here, "output")
    os.makedirs(outdir, exist_ok=True)
    img.save(os.path.join(outdir, "entry.png"), optimize=True)
    print("wrote entry.png", img.size)
