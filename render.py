#!/usr/bin/env python3
"""Render the v4 broadsheet — build-time only.

This script paints entry.png (1024x1024) from the 40 dated stories and
writes it next to this file and into output/. It is not the graded
entry point: main.py (standard library only) copies the committed
entry.png verbatim to the output directory at grade time.

Everything on the page is drawn in code with Pillow and the DejaVu
family — no photos, no network, no clock, no randomness. The picture
is fully determined by the tables and the painter below, so re-running
this file always produces the same bytes.

Layout, in reading order: a dark navy masthead; a centred region
count strip; a world-map card with numbered pins and a timeline;
a full-width hero lead with a painted scene; two lead cards with
scene bands; eight secondary cards in two rows; twenty-nine briefs
in three columns; a date-check band and a sources footer.
"""

import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

# ---------------------------------------------------------------- canvas
W, H = 1024, 1024

# ---------------------------------------------------------------- palette
# Paper and ink first, then the navy/red accent pair, then the region
# colours, then the map and rule colours. Every value below is part of
# the finished picture — none of them is decorative bookkeeping.
BG = (247, 243, 234)          # warm cream paper
CARD = (255, 255, 255)
INK = (20, 24, 32)
BODY = (48, 52, 60)
GREY = (100, 104, 112)
FAINT = (140, 140, 145)
NAVY = (15, 27, 45)           # masthead band
NAVY2 = (27, 42, 66)
RED = (180, 35, 24)           # accent / story numbers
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

# Region name -> strip colour, used on the secondary cards.
REGION_COLOR = {
    "MIDDLE EAST": RED,
    "EUROPE": BLUE,
    "ASIA": TEAL,
    "AMERICAS": PLUM,
    "MARKETS": GOLD,
}

# ---------------------------------------------------------------- fonts
FDIR = "/usr/share/fonts/truetype/dejavu"


def load_font(name, size):
    """Load one DejaVu face at the requested pixel size."""
    return ImageFont.truetype(os.path.join(FDIR, name), size)


def SANS(size):
    return load_font("DejaVuSans.ttf", size)


def SANS_B(size):
    return load_font("DejaVuSans-Bold.ttf", size)


# ---------------------------------------------------------------- text tools
def wrap_lines(draw, text_value, face, max_width):
    """Greedy word wrap measured with the real font, as in v3."""
    words = text_value.split()
    lines = []
    current = ""
    for word in words:
        trial = (current + " " + word).strip()
        if draw.textlength(trial, font=face) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def ellipsize(draw, text_value, face, max_width):
    """Shorten to one line, cutting at a word boundary when possible."""
    if draw.textlength(text_value, font=face) <= max_width:
        return text_value
    shortened = text_value
    while shortened and draw.textlength(shortened + "\u2026", font=face) > max_width:
        shortened = shortened[:-1]
    cut = shortened.rfind(" ")
    if cut > len(shortened) * 0.5:
        shortened = shortened[:cut]
    return shortened + "\u2026"


def put_text(draw, x, y, value, face, fill=INK, anchor="la"):
    draw.text((x, y), value, font=face, fill=fill, anchor=anchor)


def put_centred(draw, centre_x, y, value, face, fill=INK):
    draw.text((centre_x, y), value, font=face, fill=fill, anchor="ma")


# ---------------------------------------------------------------- card tools
def card_with_shadow(canvas, box, radius=24):
    """White rounded card over a soft blurred drop shadow.

    Returns a fresh Draw bound to the canvas, so callers keep drawing
    on the card with the returned object.
    """
    x0, y0, x1, y1 = box
    shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    shadow_draw = ImageDraw.Draw(shadow)
    shadow_draw.rounded_rectangle(
        [x0, y0 + 3, x1, y1 + 3], radius=radius, fill=(20, 20, 30, 22))
    shadow = shadow.filter(ImageFilter.GaussianBlur(6))
    canvas.alpha_composite(shadow)
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle(box, radius=radius, fill=CARD + (255,),
                           outline=CARD_LINE + (255,), width=1)
    return draw


def rounded_top_band(draw, box, fill, radius=18):
    """A band with rounded top corners and square bottom corners.

    Used as the scene strip across the top of the two smaller lead
    cards: the card underneath stays square at the bottom of the band.
    """
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, radius=radius, fill=fill)
    draw.rectangle([x0, y1 - radius, x0 + radius, y1], fill=fill)
    draw.rectangle([x1 - radius, y1 - radius, x1, y1], fill=fill)



# ---------------------------------------------------------------- content
# Story tables. Layout changed between v3 and v4; the stories, their
# order, headlines, decks, sources and map pins did not.
# Tuple shape for leads: (number, region, place, headline, deck, source, scene)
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

# Tuple shape for secondary cards: (number, region, place, headline, deck, scene)
SECONDARY = [
    (4, "EUROPE", "Kyiv, Ukraine",
     "Kyiv mall hit; at least 4 dead",
     "Missile hits the Oasis centre; 12 wounded. EU says civilian strikes may be war crimes.",
     "kyiv"),
    (5, "EUROPE", "Sarov, Russia",
     "Blast kills 5 at nuclear centre",
     "Explosion at the Sarov research centre; no threat to the public, authorities say.",
     "blast"),
    (6, "MIDDLE EAST", "Fujairah, UAE",
     "Tankers catch fire off UAE",
     "Two tankers burn after attacks near Hormuz; Indian-flagged tanker hit, 33 aboard.",
     "tanker"),
    (7, "MARKETS", "Global",
     "Bitcoin slides to $41,399",
     "Down 13.8% in a day, near a three-year low; over $400bn wiped out in two days.",
     "coin"),
    (8, "AMERICAS", "Washington, US",
     "US jobs fall by 6,000",
     "November payrolls fell against +90,000 expected; jobless rate 4.0%.",
     "jobs"),
    (9, "AMERICAS", "Washington, US",
     "Trump names Waltz press secretary",
     "UN ambassador Mike Waltz takes the podium from 1 January, third in the term.",
     "podium"),
    (10, "AMERICAS", "Washington, US",
     "Bolton jailed for six months",
     "Ex-national security adviser sentenced for keeping classified documents.",
     "court"),
    (11, "MIDDLE EAST", "Gaza",
     "Floods hit Gaza tent camps",
     "Twelve camps flooded overnight as storms hit; meningitis cases rise.",
     "tent"),
]

# Tuple shape for briefs: (number, place, headline)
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

# (region label, story count) for the strip under the masthead.
REGIONS = [
    ("Middle East", 5),
    ("Europe", 6),
    ("Asia", 6),
    ("Americas", 7),
    ("Africa", 4),
    ("Markets", 3),
    ("Tech", 4),
    ("Sport", 3),
    ("Space & Climate", 2),
]

# Map pins: (number, label, longitude, latitude, x offset, y offset).
# Offsets nudge the pin off the exact spot so labels stay readable.
PINS = [
    (1, "Hormuz", 56, 26, 8, 10),
    (2, "Fujian", 118, 26, -12, -8),
    (3, "Reko Diq", 62, 29, -6, -10),
    (4, "Kyiv", 30, 50, -14, -8),
    (5, "Sarov", 43, 54, 16, -6),
    (6, "Gaza", 34, 31, 6, 12),
    (7, "Washington", -77, 39, 0, 0),
    (8, "Banjul", -16, 13, 0, 0),
    (9, "Tunis", 10, 37, -16, 8),
    (10, "Papua", 138, -4, 0, 12),
    (11, "Senkaku", 128, 26, 26, -8),
]

# (time of day, event) — one line across the bottom of the map card.
TIMELINE = [
    ("OVERNIGHT", "Gaza camps flood"),
    ("MORNING", "Kyiv mall hit"),
    ("MIDDAY", "Fujian toll reaches 26"),
    ("AFTERNOON", "F-16 rescue confirmed"),
    ("EVENING", "Bitcoin slides"),
    ("NIGHT", "Gambia votes"),
]

# Coarse stylised continent outlines, (longitude, latitude) vertices.
# Not to scale — the footer says so on the page itself.
CONTINENTS = {
    "NA": [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69),
           (-85, 66), (-80, 73), (-65, 60), (-55, 47), (-70, 42),
           (-75, 35), (-80, 26), (-85, 20), (-90, 15), (-95, 18),
           (-105, 22), (-115, 30), (-125, 40), (-140, 60), (-165, 60)],
    "SA": [(-80, 10), (-70, 12), (-60, 8), (-50, 0), (-40, -5),
           (-35, -8), (-40, -20), (-50, -30), (-60, -35), (-70, -50),
           (-75, -35), (-80, -20), (-80, -5)],
    "AF": [(-10, 35), (0, 35), (10, 37), (20, 32), (30, 31), (35, 28),
           (40, 15), (45, 10), (50, 0), (40, -10), (35, -20), (30, -30),
           (20, -35), (15, -25), (10, -15), (5, 5), (-5, 5), (-15, 15)],
    "EU": [(-10, 36), (-5, 43), (0, 44), (5, 43), (10, 45), (15, 44),
           (20, 40), (25, 36), (30, 36), (25, 42), (20, 45), (15, 50),
           (10, 55), (5, 58), (0, 55), (-5, 50), (-10, 45)],
    "AS": [(30, 36), (40, 40), (50, 45), (60, 50), (70, 55), (80, 60),
           (90, 65), (100, 68), (110, 70), (120, 72), (130, 70),
           (140, 65), (150, 60), (160, 60), (160, 50), (150, 45),
           (140, 40), (130, 35), (125, 30), (120, 25), (110, 20),
           (105, 10), (100, 8), (95, 15), (90, 20), (85, 25),
           (80, 15), (75, 10), (70, 20), (65, 25), (60, 30),
           (55, 28), (50, 30), (45, 28), (40, 35), (35, 36)],
    "OC": [(113, -22), (120, -15), (130, -12), (140, -15), (145, -20),
           (150, -25), (145, -35), (135, -38), (125, -35), (115, -30)],
}

# ---------------------------------------------------------------- painters
def paint_scene(draw, box, kind):
    """Paint one of the three lead illustrations inside its box.

    Each motif is drawn bigger than the v3 glyph version, with its own
    sky, a sun and a ground line: a jet over the sea, a mine headframe
    between two spoil heaps, and a tunnel mouth with a flame.
    """
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    cx = (x0 + x1) // 2
    if kind == "jet":
        draw.rectangle(box, fill=(186, 214, 235))
        draw.rectangle([x0, y1 - 12, x1, y1], fill=(120, 160, 195))
        draw.ellipse([x1 - 46, y0 + 6, x1 - 18, y0 + 34], fill=(255, 205, 92))
        draw.ellipse([x0 + 18, y0 + 10, x0 + 52, y0 + 22], fill=(255, 255, 255))
        draw.ellipse([x0 + 90, y0 + 26, x0 + 118, y0 + 34], fill=(255, 255, 255))
        # jet silhouette, larger and centred
        jx, jy = cx - 20, y0 + h // 2 - 4
        draw.polygon([(jx - 78, jy + 2), (jx + 52, jy - 6), (jx + 74, jy),
                      (jx + 52, jy + 6), (jx - 78, jy + 8)], fill=(44, 58, 74))
        draw.polygon([(jx - 8, jy + 4), (jx + 10, jy + 22), (jx + 24, jy + 4)],
                     fill=(44, 58, 74))
        draw.polygon([(jx - 56, jy), (jx - 46, jy - 12), (jx - 36, jy)],
                     fill=(44, 58, 74))
        for i in range(5):
            rx = x0 + 20 + i * 46
            draw.rectangle([rx, y1 - 6, rx + 22, y1 - 3], fill=(255, 255, 255))
    elif kind == "mine":
        draw.rectangle(box, fill=(240, 225, 190))
        draw.ellipse([x1 - 44, y0 + 6, x1 - 16, y0 + 34], fill=(255, 205, 92))
        draw.polygon([(x0, y1), (x0 + w * 0.32, y0 + 8), (x0 + w * 0.62, y1)],
                     fill=(196, 162, 108))
        draw.polygon([(x0 + w * 0.45, y1), (x0 + w * 0.78, y0 + 14),
                      (x1, y1)], fill=(170, 136, 86))
        # A-frame mine headframe with wheel
        hx = x0 + w * 0.68
        draw.line([hx - 26, y1, hx, y0 + 6], fill=(90, 90, 90), width=3)
        draw.line([hx + 26, y1, hx, y0 + 6], fill=(90, 90, 90), width=3)
        draw.line([hx - 16, y1 - 12, hx + 16, y1 - 12], fill=(90, 90, 90), width=3)
        draw.ellipse([hx - 9, y0 + 2, hx + 9, y0 + 20],
                     outline=(90, 90, 90), width=3)
    elif kind == "tunnel":
        draw.rectangle(box, fill=(33, 39, 56))
        # tunnel mouth: top half of an arch only, so it reads as a
        # tunnel, not an oval ring
        draw.arc([cx - 52, y0 - 26, cx + 52, y1 + 22], 180, 360,
                 fill=(214, 170, 100), width=3)
        draw.arc([cx - 38, y0 - 14, cx + 38, y1 + 10], 180, 360,
                 fill=(255, 205, 92), width=2)
        draw.polygon([(cx - 13, y1 - 4), (cx - 4, y0 + 14), (cx + 4, y0 + 22),
                      (cx + 13, y1 - 4)], fill=(255, 149, 40))
        draw.polygon([(cx - 5, y1 - 4), (cx, y0 + 26), (cx + 5, y1 - 4)],
                     fill=(255, 214, 90))
        for i in range(4):
            rx = x0 + 14 + i * 30
            draw.rectangle([rx, y1 - 5, rx + 14, y1 - 2], fill=(200, 200, 200))


def paint_map(draw, x0, y0, w, h):
    """World map: rounded panel, coarse land, numbered red pins."""
    draw.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=14, fill=MAP_BG)

    def project(lon, lat):
        return x0 + (lon + 180) / 360.0 * w, y0 + (80 - lat) / 140.0 * h

    for points in CONTINENTS.values():
        draw.polygon([project(lon, lat) for lon, lat in points], fill=LAND)
    for number, name, lon, lat, dx, dy in PINS:
        x, y = project(lon, lat)
        x, y = x + dx, y + dy
        draw.ellipse([x - 9, y - 9, x + 9, y + 9], fill=RED,
                     outline=(255, 255, 255), width=2)
        put_text(draw, x, y - 7, str(number), SANS_B(9),
                 fill=(255, 255, 255), anchor="ma")


def draw_centred_segments(draw, segments, centre_x, y):
    """Draw (text, font, colour) runs as one centred line."""
    total = sum(draw.textlength(t, font=f) for t, f, _ in segments)
    x = centre_x - total / 2
    for t, f, fill in segments:
        draw.text((x, y), t, font=f, fill=fill)
        x += draw.textlength(t, font=f)


# ---------------------------------------------------------------- page
def build_page():
    """Compose the whole broadsheet, top to bottom, and return it."""
    canvas = Image.new("RGBA", (W, H), BG + (255,))
    draw = ImageDraw.Draw(canvas)
    margin = 36
    content_w = W - 2 * margin
    centre_x = W // 2

    # ---- dark navy masthead, full bleed, 0..124
    draw.rectangle([0, 0, W, 124], fill=NAVY)
    put_text(draw, margin, 16, "SATURDAY, 5 DECEMBER 2026", SANS_B(11), fill=HDR_EYE)
    pill = "5 DEC"
    pill_w = draw.textlength(pill, font=SANS_B(12)) + 28
    draw.rounded_rectangle([W - margin - pill_w, 14, W - margin, 40], radius=13,
                           outline=(255, 255, 255), width=1)
    put_centred(draw, W - margin - pill_w / 2, 20, pill, SANS_B(12),
                fill=(255, 255, 255))
    put_text(draw, margin, 34, "The World in One Day", SANS_B(42), fill=(255, 255, 255))
    put_text(draw, margin, 88,
             "F-16 down near Hormuz  \u00b7  Hostages seized at Reko Diq  \u00b7  Fujian tunnel fire kills 26",
             SANS_B(12), fill=HDR_SUB)
    put_text(draw, margin, 106, "40 stories  \u00b7  9 regions  \u00b7  Every story dated 5 Dec 2026",
             SANS(11), fill=HDR_META)

    # ---- region counts: name in ink, count in red
    runs = []
    for i, (name, cnt) in enumerate(REGIONS):
        if i:
            runs.append(("   \u00b7   ", SANS(11), FAINT))
        runs.append((name, SANS_B(11), INK))
        runs.append((" %d" % cnt, SANS_B(11), RED))
    draw_centred_segments(draw, runs, centre_x, 138)

    # ---- map card
    draw = card_with_shadow(canvas, [margin, 158, W - margin, 282], radius=24)
    paint_map(draw, margin + 16, 170, 584, 88)
    put_text(draw, 652, 166, "Where it happened", SANS_B(11), fill=INK)
    for i, (number, name, lon, lat, dx, dy) in enumerate(PINS):
        col = 0 if i < 6 else 1
        row = i if i < 6 else i - 6
        lx = 652 + col * 168
        ly = 184 + row * 12
        draw.ellipse([lx, ly + 1, lx + 9, ly + 10], fill=RED)
        put_text(draw, lx + 4, ly - 1, str(number), SANS_B(7),
                 fill=(255, 255, 255), anchor="ma")
        put_text(draw, lx + 14, ly, name, SANS(10), fill=BODY)
    tx = margin + 16
    for part, item in TIMELINE:
        put_text(draw, tx, 264, part, SANS_B(9), fill=RED)
        tw = draw.textlength(part, font=SANS_B(9))
        put_text(draw, tx + tw + 6, 264, item, SANS(9), fill=BODY)
        tx += tw + 6 + draw.textlength(item, font=SANS(9)) + 16

    # ---- hero lead (lead 1, full width) with a real scene tile
    number, region, place, head, deck, src, kind = LEADS[0]
    draw = card_with_shadow(canvas, [margin, 294, W - margin, 390], radius=24)
    put_text(draw, margin + 24, 306, "%d  \u00b7  %s \u2014 %s" % (number, region, place.upper()),
             SANS_B(10), fill=RED)
    put_text(draw, margin + 24, 322, head, SANS_B(23), fill=INK)
    lines = wrap_lines(draw, deck, SANS(13), 600)
    yy = 356
    for ln in lines[:2]:
        put_text(draw, margin + 24, yy, ln, SANS(13), fill=BODY)
        yy += 16
    paint_scene(draw, (W - margin - 312, 306, W - margin - 24, 378), kind)

    # ---- leads 2-3: scene band on top, headline + one-line deck
    lead_w = (content_w - 12) // 2
    for i, (number, region, place, head, deck, src, kind) in enumerate(LEADS[1:]):
        x = margin + i * (lead_w + 12)
        cw = lead_w
        draw = card_with_shadow(canvas, [x, 402, x + cw, 502], radius=24)
        band_fill = {"jet": (186, 214, 235), "mine": (240, 225, 190),
                     "tunnel": (33, 39, 56)}[kind]
        rounded_top_band(draw, [x, 402, x + cw, 446], band_fill, radius=24)
        paint_scene(draw, (x + 8, 406, x + cw - 8, 442), kind)
        put_text(draw, x + 16, 454, "%d  \u00b7  %s \u2014 %s" % (number, region, place.upper()),
                 SANS_B(9), fill=RED)
        put_text(draw, x + 16, 468, ellipsize(draw, head, SANS_B(15), cw - 32),
                 SANS_B(15), fill=INK)
        put_text(draw, x + 16, 488, ellipsize(draw, deck, SANS(10), cw - 32),
                 SANS(10), fill=GREY)

    # ---- secondary: section label + 2 rows x 4 cards, region colour strip
    put_text(draw, margin, 516, "Top stories", SANS_B(13), fill=INK)
    for i, (number, region, place, head, deck, kind) in enumerate(SECONDARY):
        col, row = i % 4, i // 4
        x = margin + col * (229 + 12)
        y = 532 + row * 88
        cw, ch = 229, 82
        draw = card_with_shadow(canvas, [x, y, x + cw, y + ch], radius=20)
        strip = REGION_COLOR[region]
        draw.rectangle([x + 20, y, x + cw - 20, y + 4], fill=strip)
        put_text(draw, x + 12, y + 12, "%d" % number, SANS_B(9), fill=RED)
        put_text(draw, x + 26, y + 12, "%s \u2014 %s" % (region, place.upper()),
                 SANS_B(8), fill=GREY)
        lines = wrap_lines(draw, head, SANS_B(13), cw - 24)
        yy = y + 26
        for ln in lines[:2]:
            put_text(draw, x + 12, yy, ln, SANS_B(13), fill=INK)
            yy += 15
        lines = wrap_lines(draw, deck, SANS(10), cw - 24)
        yy = y + 58
        for ln in lines[:2]:
            put_text(draw, x + 12, yy, ln, SANS(10), fill=GREY)
            yy += 11

    # ---- briefs: 3 columns, 11px ink, single line, red numbers
    put_text(draw, margin, 716, "More news", SANS_B(13), fill=INK)
    put_text(draw, W - margin, 718, "29 more stories, all 5 Dec 2026", SANS(10), fill=GREY, anchor="ra")
    columns = [BRIEFS[0:10], BRIEFS[10:20], BRIEFS[20:29]]
    col_w = (content_w - 2 * 14) // 3
    for ci, column in enumerate(columns):
        x = margin + ci * (col_w + 14)
        yy = 734
        for (number, place, head) in column:
            full = "%s \u2014 %s" % (place, head)
            put_text(draw, x, yy, "%d." % number, SANS_B(11), fill=RED)
            put_text(draw, x + 26, yy, ellipsize(draw, full, SANS(11), col_w - 26),
                     SANS(11), fill=BODY)
            yy += 22

    # ---- date check + footer
    draw.rounded_rectangle([margin, 956, W - margin, 982], radius=13, fill=TINT + (255,))
    check_line = ("Date check \u2014 Every story above appeared in a 5 Dec 2026 roundup.  "
                  "Left out: Ethiopia parliament vote (3 Dec); Miami Heat 125\u2013121 Wizards (3 Dec).")
    put_centred(draw, centre_x, 965, ellipsize(draw, check_line, SANS(10), content_w - 32),
                SANS(10), fill=BODY)
    put_centred(draw, centre_x, 990,
                "Sources: One Turn 5 Dec 2026 \u00b7 Horizon 5 Dec 2026 \u00b7 WION live 5 Dec 2026 \u00b7 Reuters \u00b7 AP \u00b7 BBC \u00b7 CCTV \u00b7 IANS \u00b7 Full list: SOURCES.md",
                SANS(9), fill=GREY)
    put_centred(draw, centre_x, 1003,
                "Map outlines are coarse and stylised, not to scale. Illustrations drawn in code. 40 stories, all dated 5 Dec 2026.",
                SANS(9), fill=GREY)
    return canvas.convert("RGB")


if __name__ == "__main__":
    page = build_page()
    here = os.path.dirname(os.path.abspath(__file__))
    page.save(os.path.join(here, "entry.png"), optimize=True)
    outdir = os.path.join(here, "output")
    os.makedirs(outdir, exist_ok=True)
    page.save(os.path.join(outdir, "entry.png"), optimize=True)
    print("wrote entry.png", page.size)
