#!/usr/bin/env python3
"""Build-time renderer — v3, Apple style.

Pillow + DejaVu only. Writes entry.png (1024x1024) next to this file
and to output/entry.png. This script is NOT the graded entry program:
main.py (stdlib only) copies the committed entry.png to
/output/entry.png, byte for byte.

Apple style: light clean background (#F5F5F7), white cards with
28px rounded corners and soft shadows, thin hairline dividers,
one accent colour (Apple blue #0071E3), neutral greys, generous
whitespace, clean sans-serif hierarchy (big bold title, grey
subtitle, black headlines, dark-grey body). No dense newspaper
black rules, no dark blocks, no one-big-colour-block per card.

Content skeleton kept from v2: 40 stories dated 5 Dec 2026,
9 regions, 3 leads, 8 secondary, 29 briefs, map with numbered
pins, UTC timeline, DATE CHECK box, sources footer. Illustrations
are the same code-drawn motifs, restyled as soft pastel tiles.
"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1024, 1024
BG = (245, 245, 247)
CARD = (255, 255, 255)
INK = (29, 29, 31)
BODY = (66, 66, 69)
GREY = (110, 110, 115)
FAINT = (142, 142, 147)
BLUE = (0, 113, 227)
LINE = (229, 229, 234)
CARD_LINE = (233, 233, 238)
MAP_BG = (229, 238, 245)
LAND = (198, 206, 214)
TINT_BLUE = (234, 242, 251)
BLUE_DARK = (0, 90, 180)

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
    # back off to the last space so words are not split mid-word
    cut = text.rfind(" ")
    if cut > len(text) * 0.5:
        text = text[:cut]
    return text + "\u2026"

def text(d, x, y, s, f, fill=INK, anchor="la"):
    d.text((x, y), s, font=f, fill=fill, anchor=anchor)

def centre(d, cx, y, s, f, fill=INK):
    d.text((cx, y), s, font=f, fill=fill, anchor="ma")

def soft_card(img, box, radius=28):
    """White rounded card with a soft blurred shadow, Apple style."""
    x0, y0, x1, y1 = box
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.rounded_rectangle([x0, y0 + 3, x1, y1 + 3], radius=radius,
                         fill=(20, 20, 30, 24))
    layer = layer.filter(ImageFilter.GaussianBlur(6))
    img.alpha_composite(layer)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(box, radius=radius, fill=CARD + (255,),
                        outline=CARD_LINE + (255,), width=1)
    return d

# ---------------------------------------------------------------- stories
# (n, region, place, headline, deck, source, illustration-kind)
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
def illust(d, box, kind):
    """Soft pastel illustration tile, rounded, muted shapes only.
    Wide tiles get the full scene; small (56px) tiles get a simple
    centred glyph in the same palette."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    if w < 120:
        if kind == "jet":
            d.rounded_rectangle(box, radius=16, fill=(220, 236, 248))
            d.polygon([(cx - 16, cy), (cx + 16, cy - 3), (cx + 18, cy + 1),
                       (cx + 16, cy + 4), (cx - 16, cy + 5)], fill=(44, 58, 74))
            d.polygon([(cx - 2, cy + 2), (cx + 6, cy + 14), (cx + 10, cy + 2)],
                      fill=(44, 58, 74))
        elif kind == "mine":
            d.rounded_rectangle(box, radius=16, fill=(246, 234, 212))
            d.polygon([(cx - 18, cy + 12), (cx - 4, cy - 10), (cx + 8, cy + 12)],
                      fill=(196, 162, 108))
            d.polygon([(cx - 2, cy + 12), (cx + 8, cy - 4), (cx + 18, cy + 12)],
                      fill=(170, 136, 86))
        elif kind == "tunnel":
            d.rounded_rectangle(box, radius=16, fill=(33, 39, 56))
            d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], outline=(214, 170, 100), width=2)
            d.polygon([(cx - 4, cy + 10), (cx - 1, cy - 6), (cx + 2, cy - 2),
                       (cx + 4, cy + 10)], fill=(255, 149, 40))
        return
    if kind == "jet":
        d.rounded_rectangle(box, radius=16, fill=(220, 236, 248))
        d.ellipse([x1 - 36, y0 + 6, x1 - 14, y0 + 28], fill=(255, 205, 92))
        d.polygon([(x0 + 16, cy + 2), (x0 + 120, cy - 4), (x0 + 140, cy + 1),
                   (x0 + 120, cy + 6), (x0 + 16, cy + 8)], fill=(44, 58, 74))
        d.polygon([(x0 + 76, cy + 4), (x0 + 98, cy + 22), (x0 + 110, cy + 4)],
                  fill=(44, 58, 74))
        d.polygon([(x0 + 22, cy), (x0 + 32, cy - 16), (x0 + 42, cy)], fill=(44, 58, 74))
        d.ellipse([x0 + 196, y0 + 10, x0 + 228, y0 + 30], outline=(255, 255, 255), width=2)
        d.line([x0 + 212, y0 + 30, x0 + 200, y0 + 48], fill=(255, 255, 255), width=2)
        d.line([x0 + 212, y0 + 30, x0 + 224, y0 + 48], fill=(255, 255, 255), width=2)
        d.rounded_rectangle([x0, y1 - 10, x1, y1], radius=5, fill=(170, 205, 230))
    elif kind == "mine":
        d.rounded_rectangle(box, radius=16, fill=(246, 234, 212))
        d.polygon([(x0 + 4, y1 - 4), (x0 + 34, y0 + 16), (x0 + 64, y1 - 4)],
                  fill=(196, 162, 108))
        d.polygon([(x0 + 52, y1 - 4), (x0 + 92, y0 + 10), (x0 + 132, y1 - 4)],
                  fill=(170, 136, 86))
        d.line([x0 + 104, y0 + 12, x0 + 104, y1 - 10], fill=(90, 90, 90), width=3)
        d.line([x0 + 92, y0 + 12, x0 + 116, y0 + 12], fill=(90, 90, 90), width=3)
    elif kind == "tunnel":
        d.rounded_rectangle(box, radius=16, fill=(33, 39, 56))
        d.ellipse([x0 + 42, y0 + 8, x1 - 42, y1 - 6], outline=(214, 170, 100), width=3)
        d.polygon([(cx - 11, y1 - 12), (cx - 4, y0 + 20), (cx + 4, y0 + 28),
                   (cx + 11, y1 - 12)], fill=(255, 149, 40))
        d.polygon([(cx - 5, y1 - 12), (cx, y0 + 32), (cx + 5, y1 - 12)], fill=(255, 214, 90))

def draw_map(d, x0, y0, w, h):
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=14, fill=MAP_BG)
    def px(lon, lat):
        return x0 + (lon + 180) / 360.0 * w, y0 + (80 - lat) / 140.0 * h
    for pts in CONTINENTS.values():
        d.polygon([px(lon, lat) for lon, lat in pts], fill=LAND)
    for n, name, lon, lat, dx, dy in PINS:
        x, y = px(lon, lat)
        x, y = x + dx, y + dy
        d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=BLUE, outline=(255, 255, 255), width=1)
        text(d, x, y - 6, str(n), SANS_B(9), fill=(255, 255, 255), anchor="ma")

def seg_line(d, segments, cx, y):
    total = sum(d.textlength(t, font=f) for t, f, _ in segments)
    x = cx - total / 2
    for t, f, fill in segments:
        d.text((x, y), t, font=f, fill=fill)
        x += d.textlength(t, font=f)

def draw_page():
    img = Image.new("RGBA", (W, H), BG + (255,))
    d = ImageDraw.Draw(img)
    M = 36                      # side margin
    CW = W - 2 * M              # 952 content width
    CX = W // 2

    # ---- header: eyebrow + date pill
    text(d, M, 30, "SATURDAY, 5 DECEMBER 2026", SANS_B(12), fill=BLUE)
    pill = "5 DEC"
    pw = d.textlength(pill, font=SANS_B(12)) + 28
    d.rounded_rectangle([W - M - pw, 26, W - M, 52], radius=13,
                        fill=CARD + (255,), outline=CARD_LINE + (255,), width=1)
    centre(d, W - M - pw / 2, 32, pill, SANS_B(12), fill=BLUE)

    # ---- big bold title, grey subtitle, meta
    text(d, M, 50, "The World in One Day", SANS_B(40), fill=INK)
    text(d, M, 98,
         "F-16 down near Hormuz  \u00b7  Hostages seized at Reko Diq  \u00b7  Fujian tunnel fire kills 26",
         SANS_B(12), fill=BODY)
    text(d, M, 118, "40 stories  \u00b7  9 regions  \u00b7  Every story dated 5 Dec 2026",
         SANS(11), fill=GREY)
    d.line([M, 136, W - M, 136], fill=LINE + (255,), width=1)

    # ---- region counts, one clean caption line: name ink, count blue
    segs = []
    for i, (name, cnt) in enumerate(REGIONS):
        if i:
            segs.append(("   \u00b7   ", SANS(11), FAINT))
        segs.append((name, SANS_B(11), INK))
        segs.append((" %d" % cnt, SANS_B(11), BLUE))
    seg_line(d, segs, CX, 146)

    # ---- map card (white, rounded 28, soft shadow)
    d = soft_card(img, [M, 168, W - M, 288], radius=28)
    draw_map(d, M + 16, 180, 584, 76)
    text(d, 652, 178, "Where it happened", SANS_B(11), fill=INK)
    for i, (n, name, lon, lat, dx, dy) in enumerate(PINS):
        col = 0 if i < 6 else 1
        row = i if i < 6 else i - 6
        lx = 652 + col * 168
        ly = 196 + row * 11
        d.ellipse([lx, ly + 1, lx + 9, ly + 10], fill=BLUE)
        text(d, lx + 4, ly - 1, str(n), SANS_B(7), fill=(255, 255, 255), anchor="ma")
        text(d, lx + 14, ly, name, SANS(10), fill=BODY)
    # timeline: one row, time in blue, item in dark grey
    tx = M + 16
    for part, item in TIMELINE:
        text(d, tx, 268, part, SANS_B(9), fill=BLUE)
        tw = d.textlength(part, font=SANS_B(9))
        text(d, tx + tw + 6, 268, item, SANS(9), fill=BODY)
        tx += tw + 6 + d.textlength(item, font=SANS(9)) + 16

    # ---- hero lead (lead 1, full width)
    n, region, place, head, deck, src, kind = LEADS[0]
    d = soft_card(img, [M, 300, W - M, 398], radius=28)
    text(d, M + 24, 314, "%d  \u00b7  %s \u2014 %s" % (n, region, place.upper()),
         SANS_B(10), fill=BLUE)
    text(d, M + 24, 330, head, SANS_B(21), fill=INK)
    lines = wrap(d, deck, SANS(12), 600)
    yy = 360
    for ln in lines[:2]:
        text(d, M + 24, yy, ln, SANS(12), fill=BODY)
        yy += 15
    illust(d, (W - M - 272, 312, W - M - 24, 386), kind)

    # ---- leads 2-3, two half-width cards
    lead_w = (CW - 12) // 2
    for i, (n, region, place, head, deck, src, kind) in enumerate(LEADS[1:]):
        x = M + i * (lead_w + 12)
        cw = lead_w
        d = soft_card(img, [x, 410, x + cw, 498], radius=28)
        illust(d, (x + 14, 426, x + 70, 482), kind)
        tx0 = x + 84
        text(d, tx0, 422, "%d  \u00b7  %s \u2014 %s" % (n, region, place.upper()),
             SANS_B(9), fill=BLUE)
        lines = wrap(d, head, SANS_B(15), cw - 98)
        yy = 436
        for ln in lines[:2]:
            text(d, tx0, yy, ln, SANS_B(15), fill=INK)
            yy += 18
        text(d, tx0, 474, trunc(d, deck, SANS(10), cw - 98), SANS(10), fill=GREY)

    # ---- secondary: section label + 2 rows x 4 cards
    text(d, M, 512, "Top stories", SANS_B(13), fill=INK)
    for i, (n, region, place, head, deck, kind) in enumerate(SECONDARY):
        col, row = i % 4, i // 4
        x = M + col * (229 + 12)
        y = 530 + row * 86
        cw, ch = 229, 80
        d = soft_card(img, [x, y, x + cw, y + ch], radius=20)
        text(d, x + 12, y + 9, "%d" % n, SANS_B(9), fill=BLUE)
        text(d, x + 26, y + 9, "%s \u2014 %s" % (region, place.upper()),
             SANS_B(8), fill=GREY)
        lines = wrap(d, head, SANS_B(12), cw - 24)
        yy = y + 23
        for ln in lines[:2]:
            text(d, x + 12, yy, ln, SANS_B(12), fill=INK)
            yy += 14
        lines = wrap(d, deck, SANS(10), cw - 24)
        yy = y + 53
        for ln in lines[:2]:
            text(d, x + 12, yy, ln, SANS(10), fill=GREY)
            yy += 11

    # ---- briefs: section label + 3 columns, 10 rows
    text(d, M, 704, "More news", SANS_B(13), fill=INK)
    text(d, W - M, 706, "29 more stories, all 5 Dec 2026", SANS(10), fill=GREY, anchor="ra")
    cols = [BRIEFS[0:10], BRIEFS[10:20], BRIEFS[20:29]]
    col_w = (CW - 2 * 14) // 3
    for ci, col in enumerate(cols):
        x = M + ci * (col_w + 14)
        yy = 724
        for (n, place, head) in col:
            full = "%s \u2014 %s" % (place, head)
            lines = wrap(d, full, SANS(10), col_w - 24)
            text(d, x, yy, "%d." % n, SANS_B(10), fill=BLUE)
            ly = yy
            for ln in lines[:2]:
                text(d, x + 24, ly, ln, SANS(10), fill=BODY)
                ly += 12
            yy += 23

    # ---- date check: soft blue tint card, no hard border
    d.rounded_rectangle([M, 962, W - M, 988], radius=13, fill=TINT_BLUE + (255,))
    dc = ("Date check \u2014 Every story above appeared in a 5 Dec 2026 roundup.  "
          "Left out: Ethiopia parliament vote (3 Dec); Miami Heat 125\u2013121 Wizards (3 Dec).")
    centre(d, CX, 971, trunc(d, dc, SANS(10), CW - 32), SANS(10), fill=BODY)

    # ---- footer
    centre(d, CX, 996,
           "Sources: One Turn 5 Dec 2026 \u00b7 Horizon 5 Dec 2026 \u00b7 WION live 5 Dec 2026 \u00b7 Reuters \u00b7 AP \u00b7 BBC \u00b7 CCTV \u00b7 IANS \u00b7 Full list: SOURCES.md",
           SANS(9), fill=GREY)
    centre(d, CX, 1008,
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
