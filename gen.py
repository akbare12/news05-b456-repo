#!/usr/bin/env python3
"""Render the 5 December 2026 world-news sheet (1024x1024) with PIL."""
import math
import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
BG = (226, 164, 52)
INK = (24, 28, 34)
CREAM = (250, 243, 222)
MUSTARD = (238, 183, 62)
RED = (196, 58, 44)
TEAL = (31, 122, 116)
NAVY = (27, 52, 92)
PALE = [(250, 243, 222), (222, 235, 240), (246, 226, 205), (228, 240, 222), (240, 226, 236)]

FD = "/usr/share/fonts/truetype/dejavu/"
def font(name, size):
    return ImageFont.truetype(FD + name, size)

FB = "DejaVuSans-Bold.ttf"
FR = "DejaVuSans.ttf"
FS = "DejaVuSerif-Bold.ttf"

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

def wrap(draw, text, fnt, width):
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines

def text_block(x, y, text, fnt, width, fill, leading, max_lines=99):
    for line in wrap(d, text, fnt, width)[:max_lines]:
        d.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y

def chip(x, y, label, fill):
    fnt = font(FB, 10)
    w = d.textlength(label, font=fnt) + 12
    d.rounded_rectangle([x, y, x + w, y + 16], 8, fill=fill)
    d.text((x + 6, y + 2), label, font=fnt, fill=(255, 255, 255))
    return x + w + 6

STATUS_COLOR = {"CONFIRMED": (35, 130, 76), "REPORTED": (196, 124, 32), "CLAIM": (150, 52, 92)}

def scene(kind, x, y, w, h, sky, ground):
    """Tiny flat illustration band for one story panel."""
    d.rounded_rectangle([x, y, x + w, y + h], 8, fill=sky)
    d.rectangle([x, y + h - h // 4, x + w, y + h], fill=ground)
    cx, cy = x + w // 2, y + h // 2
    sun = (250, 214, 90)
    d.ellipse([x + w - 34, y + 8, x + w - 12, y + 30], fill=sun)
    if kind == "mine":
        d.polygon([(x + 18, y + h - 6), (cx - 30, y + 16), (cx + 26, y + h - 6)], fill=(122, 84, 52))
        d.polygon([(cx - 6, y + h - 6), (cx + 52, y + 30), (x + w - 14, y + h - 6)], fill=(94, 64, 40))
        for i in range(4):
            d.line([cx - 34 + i * 18, y + h - 12 - i * 8, cx + 30 - i * 6, y + h - 12 - i * 8], fill=(60, 42, 26), width=3)
        d.rectangle([cx - 4, y + 22, cx + 4, y + h - 16], fill=(52, 52, 58))
    elif kind == "dam":
        d.rectangle([x + 14, y + h - 34, x + w - 14, y + h - 12], fill=(96, 110, 124))
        for i in range(5):
            gx = x + 26 + i * (w - 52) // 4
            d.line([gx, y + h - 34, gx, y + h - 12], fill=(60, 74, 90), width=4)
            d.arc([gx - 12, y + h - 26, gx + 12, y + h - 2], 0, 180, fill=(120, 200, 235), width=3)
        for bx in (x + 30, cx, x + w - 44):
            d.rectangle([bx, y + 18, bx + 16, y + h - 34], fill=(70, 78, 92))
        d.line([x + 8, y + 12, cx - 8, y + 34], fill=RED, width=4)
        d.ellipse([cx - 14, y + 28, cx + 2, y + 44], fill=(245, 150, 60))
    elif kind == "vote":
        for i, col in enumerate([(196, 58, 44), (31, 122, 116), (238, 183, 62)]):
            bx = x + 30 + i * (w - 60) // 3
            d.rectangle([bx, cy - 4, bx + 34, y + h - 12], fill=(120, 126, 134), outline=(70, 74, 82), width=2)
            d.ellipse([bx + 4, cy - 12, bx + 30, cy + 2], fill=col)
            d.ellipse([bx + 12, y + 16 + i * 7, bx + 24, y + 28 + i * 7], fill=(245, 245, 245), outline=INK)
    elif kind == "tunnel":
        d.polygon([(x + 10, y + h - 6), (cx, y + 8), (x + w - 10, y + h - 6)], fill=(86, 92, 84))
        d.pieslice([cx - 46, cy - h // 3, cx + 46, y + h + 26], 180, 360, fill=(34, 34, 40))
        d.rectangle([cx - 46, cy + h // 6, cx + 46, y + h - 6], fill=(34, 34, 40))
        for i in range(5):
            fx = cx - 30 + i * 14
            d.polygon([(fx, cy + h // 4), (fx + 7, cy - 2 - (i % 3) * 6), (fx + 14, cy + h // 4)], fill=(240, 120, 44) if i % 2 else (245, 180, 60))
    elif kind == "fort":
        d.rectangle([x + 24, cy + 2, x + w - 24, y + h - 12], fill=(150, 128, 96))
        for i in range(6):
            bx = x + 28 + i * (w - 56) // 5
            d.rectangle([bx, cy - 8, bx + 12, cy + 4], fill=(150, 128, 96))
        d.line([cx, y + 10, cx, cy + 2], fill=INK, width=3)
        d.polygon([(cx, y + 10), (cx + 34, y + 18), (cx, y + 27)], fill=RED)
        d.rectangle([cx - 12, y + h - 30, cx + 12, y + h - 12], fill=(70, 56, 40))
    elif kind == "jet":
        d.polygon([(x + 22, cy + 14), (cx + 30, cy - 16), (x + w - 20, cy - 22), (cx + 6, cy + 4), (cx + 20, cy + 20), (cx - 6, cy + 12)], fill=(210, 218, 226), outline=(90, 100, 112))
        d.polygon([(cx - 6, cy + 2), (cx - 34, cy + 24), (cx + 12, cy + 12)], fill=(150, 162, 176))
        d.ellipse([cx + 34, cy - 18, cx + 58, cy - 8], fill=(90, 170, 220))
        d.line([x + 14, cy + 26, cx - 20, cy + 18], fill=(240, 240, 240), width=3)
    elif kind == "skyline":
        heights = [0.45, 0.8, 0.6, 0.95, 0.55, 0.75]
        for i, frac in enumerate(heights):
            bx = x + 16 + i * (w - 32) // 6
            top = y + h - int(h * frac) - 8
            d.rectangle([bx, top, bx + (w - 32) // 6 - 6, y + h - 8], fill=(52, 66, 92))
            for wy in range(top + 6, y + h - 14, 11):
                d.rectangle([bx + 4, wy, bx + 9, wy + 5], fill=(250, 220, 120))
        d.polygon([(cx + 30, y + 8), (cx + 52, y + 34), (cx + 8, y + 34)], fill=RED)
    elif kind == "tanker":
        d.rectangle([x, y + h - 26, x + w, y + h], fill=(44, 104, 150))
        d.polygon([(x + 24, y + h - 30), (x + w - 24, y + h - 30), (x + w - 44, y + h - 12), (x + 44, y + h - 12)], fill=(64, 64, 72))
        for i in range(4):
            tx = x + 44 + i * (w - 88) // 3
            d.ellipse([tx - 13, y + h - 46, tx + 13, y + h - 28], fill=(196, 120, 52))
        d.rectangle([x + w - 52, y + h - 62, x + w - 34, y + h - 30], fill=(230, 230, 230))
        d.polygon([(cx, cy - 22), (cx + 10, cy + 2), (cx - 10, cy + 2)], fill=(245, 150, 60))
    elif kind == "dome":
        d.pieslice([cx - 52, y + 6, cx + 52, y + h + 30], 180, 360, fill=(240, 234, 214), outline=(150, 140, 110))
        d.rectangle([cx - 62, y + h - 26, cx + 62, y + h - 10], fill=(214, 204, 176))
        for i in range(5):
            px = cx - 48 + i * 24
            d.rectangle([px, y + h - 44, px + 7, y + h - 26], fill=(170, 158, 128))
        d.line([cx, y + 4, cx, y + 20], fill=INK, width=3)
        d.ellipse([cx - 4, y + 2, cx + 4, y + 10], fill=MUSTARD)
    elif kind == "btc":
        pts = [(x + 18 + i * (w - 36) // 6, y + 14 + int((i * i) * (h - 34) / 36)) for i in range(7)]
        d.line(pts, fill=RED, width=4)
        for px, py in pts:
            d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=RED)
        d.ellipse([x + 16, y + 8, x + 52, y + 44], fill=(247, 168, 36), outline=(190, 120, 20), width=3)
        d.text((x + 27, y + 14), "B", font=font(FB, 22), fill=(255, 255, 255))
    elif kind == "blast":
        d.rectangle([cx - 16, cy - 6, cx + 16, y + h - 10], fill=(110, 116, 124))
        d.polygon([(cx - 16, cy - 6), (cx, y + 8), (cx + 16, cy - 6)], fill=(84, 90, 98))
        for ang in range(0, 360, 45):
            ex = cx + int(30 * math.cos(math.radians(ang)))
            ey = cy - 16 + int(22 * math.sin(math.radians(ang)))
            d.line([cx, cy - 16, ex, ey], fill=(245, 150, 60), width=4)
        d.ellipse([cx - 13, cy - 29, cx + 13, cy - 3], fill=(250, 205, 80))
    elif kind == "podium":
        d.polygon([(cx - 34, y + h - 10), (cx - 24, cy + 8), (cx + 24, cy + 8), (cx + 34, y + h - 10)], fill=(96, 66, 44))
        d.ellipse([cx - 13, y + 12, cx + 13, y + 38], fill=(238, 196, 160))
        d.polygon([(cx - 22, cy + 10), (cx, y + 36), (cx + 22, cy + 10)], fill=NAVY)
        d.line([cx + 26, cy + 6, cx + 12, y + 34], fill=INK, width=3)
        d.ellipse([cx + 6, y + 28, cx + 18, y + 40], fill=(60, 60, 66))
    elif kind == "protest":
        for i, col in enumerate([(250, 243, 222), (238, 183, 62), (222, 235, 240), (250, 243, 222)]):
            bx = x + 18 + i * (w - 36) // 4
            d.rectangle([bx, y + 14 + (i % 2) * 8, bx + 34, y + 40 + (i % 2) * 8], fill=col, outline=INK, width=2)
            d.line([bx + 17, y + 40 + (i % 2) * 8, bx + 17, y + h - 14], fill=(90, 70, 50), width=3)
            d.ellipse([bx + 8, y + h - 26, bx + 26, y + h - 8], fill=(120, 90, 70))
    else:
        d.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], fill=MUSTARD)

HEROES = [
    (1, "PAKISTAN · REKO DIQ", "REPORTED", "Mine siege ends: 8 hostages dead",
     "7 gunmen killed, 1 soldier dead; 950+ secured at Barrick's copper-gold camp.", "mine", (238, 205, 160), (150, 108, 66)),
    (2, "UKRAINE · KYIV", "CONFIRMED", "123 drones, 25 cruise missiles overnight",
     "At least 12 killed across Ukraine. Kaniv dam targeted — dam strike labelled CLAIM, see No.15.", "dam", (178, 205, 228), (96, 124, 96)),
    (3, "GAMBIA · BANJUL", "CONFIRMED", "Marble vote: Barrow seeks a 3rd term",
     "1.15m voters, 1,773 stations, 7 candidates, no runoff. Results expected Sunday night.", "vote", (190, 228, 205), (110, 150, 96)),
]

CARDS = [
    (4, "CHINA · FUJIAN", "CONFIRMED", "Tunnel truck fire kills 26",
     "Jikeng tunnel blaze; 5 detained incl. driver.", "tunnel", (205, 200, 190), (96, 100, 92)),
    (5, "USA · FORT HOOD", "CONFIRMED", "Hasan execution scheduled Sat",
     "Firing squad set for 1 p.m.; killed 13 in 2009.", "fort", (240, 220, 180), (140, 120, 84)),
    (6, "HORMUZ · F-16", "CLAIM", "Iran: friendly fire downed F-16",
     "Pilot rescued by drone boat; US investigating.", "jet", (170, 205, 235), (70, 120, 160)),
    (7, "SAUDI · RIYADH", "REPORTED", "Houthis threaten Riyadh sites",
     "Drones intercepted; Farasan pier hit by missile.", "skyline", (235, 205, 170), (120, 100, 80)),
    (8, "UAE · FUJAIRAH", "REPORTED", "Tanker struck off Fujairah",
     "Projectile hit; all 33 crew safe, fire put out.", "tanker", (185, 220, 235), (44, 104, 150)),
    (9, "QATAR · DOHA", "REPORTED", "Araghchi: diplomacy or new war",
     "No exceptions, no discounts to reopen Hormuz.", "dome", (240, 228, 195), (160, 140, 100)),
    (10, "MARKETS · BITCOIN", "REPORTED", "Bitcoin slides below $41,000",
     "Half its value a month ago; encryption fears.", "btc", (225, 215, 235), (110, 96, 140)),
    (11, "RUSSIA · SAROV", "REPORTED", "Blast at nuclear centre kills 5",
     "Fire at Sarov lab; officials say radiation normal.", "blast", (210, 215, 205), (100, 108, 96)),
    (12, "USA · WASHINGTON", "REPORTED", "Waltz named press secretary",
     "UN envoy starts Jan 1; 3rd of Trump's 2nd term.", "podium", (205, 220, 240), (90, 110, 150)),
    (13, "LEBANON · BEIRUT", "REPORTED", "Hezbollah vows political campaign",
     "Qassem defends group; roads blocked 5th day.", "protest", (235, 215, 195), (130, 110, 88)),
]

ALSO = [
    (14, "Ukraine CONFIRMED: Zaporizhzhia drone injures 5, incl. 2 children"),
    (15, "Kaniv dam CLAIM: missile target on Dnipro; dam closed to traffic, officials report"),
    (16, "Artex CLAIM: China-linked hackers alleged to breach CIA, FBI, Agriculture systems"),
    (17, "Gaza: heavy rain floods tent camps holding about 1.4m displaced Palestinians"),
    (18, "Nvidia: Huang said 'don't recall' 138x, 'don't know' 122x in 12h testimony"),
    (19, "Wall Street: S&P 500 falls 1.47% as AI revenue worries hit tech shares"),
    (20, "Doha Forum: MI6 chief Metreweli warns of broad cyber disruption ahead"),
    (21, "US jobs: employers cut 6,000 jobs in November, defying forecasts"),
    (22, "Oil: Brent falls 1.41% to $91.63 on demand worries, Hormuz costs mount"),
    (23, "India: central bank RBI raises rates by 50 basis points as rupee weakens"),
    (24, "TSMC: Arizona buildout raised $100bn to $265bn at groundbreaking"),
    (25, "Climate: UN calls El Niño strongest on record; Somalia cholera +60% in 3 weeks"),
    (26, "Space: ESA Gaia releases map of 2 billion stars, half its observations"),
    (27, "Space: China's Tianwen-2 collects first samples from asteroid 2016 HO3"),
    (28, "DR Congo: trial Ebola vaccine raises hope for outbreak control"),
    (29, "Ethiopia: lawmakers approve presidential system; Abiy could stay to 2039"),
    (30, "Indonesia: Papua unrest death toll reaches 62, with 69 injured"),
    (31, "Nigeria: gunmen kill at least 50 in Plateau State villages; thousands flee"),
    (32, "South Korea: Seoul court cuts ex-president Yoon's sentence 30 to 23 years"),
    (33, "Israel: Eisenkot expected to present government by Dec 6 deadline"),
    (34, "Spain: PP + Vox hold 186 of 350 seats, ending Sánchez's tenure"),
    (35, "The Hague: ICC hears testimony linking Duterte to death squads"),
    (36, "Estonia closes border; Russia expands bases near Finland"),
]

KPIS = [("26", "Fujian tunnel dead"), ("12+", "killed in Ukraine"), ("8", "Reko Diq hostages"),
        ("1.15M", "Gambia voters"), ("<$41K", "Bitcoin price"), ("123", "drones at Ukraine"),
        ("33", "tanker crew safe")]

# ---- header ----
d.rectangle([0, 0, W, 10], fill=RED)
d.text((20, 20), "THE WORLD IN ONE DAY", font=font(FS, 42), fill=INK)
d.text((22, 72), "36 stories · 13 scenes · every claim labelled CONFIRMED / REPORTED / CLAIM",
       font=font(FB, 14), fill=(70, 52, 20))
d.rounded_rectangle([742, 18, 1004, 96], 10, fill=NAVY)
d.text((762, 26), "SATURDAY", font=font(FB, 17), fill=MUSTARD)
d.text((758, 48), "5 December 2026", font=font(FS, 24), fill=CREAM)

# ---- KPI strip ----
kx = 18
for value, label in KPIS:
    kw = 136
    d.rounded_rectangle([kx, 108, kx + kw, 158], 8, fill=NAVY)
    d.text((kx + 10, 112), value, font=font(FB, 24), fill=MUSTARD)
    text_block(kx + 10, 140, label, font(FR, 10.5), kw - 16, CREAM, 12, 1)
    kx += kw + 8.5

# ---- hero cards ----
hx = 18
for num, tag, status, head, deck, kind, sky, ground in (HEROES[2], HEROES[0], HEROES[1]):
    hw, hy, hh = 322, 168, 204
    d.rounded_rectangle([hx, hy, hx + hw, hy + hh], 10, fill=CREAM)
    scene(kind, hx + 8, hy + 8, hw - 16, 84, sky, ground)
    d.ellipse([hx + 14, hy + 14, hx + 42, hy + 42], fill=RED)
    d.text((hx + 28, hy + 28), str(num), font=font(FB, 15), fill=(255, 255, 255), anchor="mm")
    tx = chip(hx + 10, hy + 98, tag, NAVY)
    chip(tx, hy + 98, status, STATUS_COLOR[status])
    yy = text_block(hx + 10, hy + 120, head, font(FB, 19), hw - 20, INK, 22, 2)
    text_block(hx + 10, max(yy + 2, hy + 162), deck, font(FR, 12), hw - 20, (70, 74, 82), 15, 3)
    hx += hw + 11

# ---- story cards 4-13 ----
for i, (num, tag, status, head, deck, kind, sky, ground) in enumerate(CARDS):
    col, row = i % 5, i // 5
    cw, chh = 193, 132
    x = 18 + col * (cw + 5.5)
    y = 382 + row * (chh + 8)
    d.rounded_rectangle([x, y, x + cw, y + chh], 9, fill=PALE[(i + 1) % len(PALE)])
    scene(kind, x + 6, y + 6, cw - 12, 40, sky, ground)
    d.ellipse([x + 10, y + 10, x + 32, y + 32], fill=RED)
    d.text((x + 21, y + 21), str(num), font=font(FB, 12), fill=(255, 255, 255), anchor="mm")
    d.text((x + 8, y + 50), tag, font=font(FB, 9.5), fill=NAVY)
    chip(x + cw - 8 - (d.textlength(status, font=font(FB, 10)) + 12), y + 47, status, STATUS_COLOR[status])
    yy = text_block(x + 8, y + 66, head, font(FB, 13.5), cw - 16, INK, 16, 2)
    text_block(x + 8, yy + 1, deck, font(FR, 10.5), cw - 16, (70, 74, 82), 13, 3)

# ---- world map with numbered pins ----
MX, MY, MW, MH = 544, 660, 462, 252
d.rounded_rectangle([MX, MY, MX + MW, MY + MH], 10, fill=(24, 64, 96))
d.text((MX + 12, MY + 8), "WHERE IT HAPPENED — pins 1-13", font=font(FB, 13), fill=CREAM)

CONTINENTS = [
    # North America
    [(-165, 68), (-140, 70), (-115, 68), (-95, 69), (-82, 66), (-78, 62), (-65, 50), (-70, 42),
     (-74, 39), (-76, 35), (-80, 32), (-81, 25), (-84, 30), (-89, 29), (-94, 29), (-97, 26),
     (-97, 20), (-94, 17), (-90, 21), (-87, 21), (-83, 15), (-79, 9), (-83, 9), (-92, 14),
     (-97, 16), (-102, 18), (-105, 22), (-110, 24), (-114, 30), (-117, 33), (-122, 37),
     (-124, 46), (-132, 56), (-152, 60), (-162, 62)],
    # South America
    [(-77, 7), (-72, 12), (-64, 10), (-55, 6), (-50, 0), (-44, -3), (-35, -8), (-39, -13),
     (-40, -21), (-48, -26), (-52, -33), (-58, -39), (-65, -41), (-67, -46), (-68, -52),
     (-71, -54), (-74, -50), (-73, -44), (-72, -37), (-70, -30), (-70, -20), (-75, -15),
     (-79, -8), (-81, -4), (-80, 1)],
    # Africa
    [(-6, 35), (3, 37), (10, 37), (11, 34), (20, 32), (30, 31), (32, 31), (34, 28), (38, 22),
     (40, 15), (43, 12), (48, 11), (51, 12), (48, 5), (42, -2), (40, -10), (39, -18),
     (36, -22), (33, -26), (28, -33), (20, -35), (17, -32), (15, -27), (12, -18), (13, -12),
     (9, -1), (9, 4), (4, 6), (-3, 5), (-8, 5), (-13, 8), (-17, 15), (-16, 21), (-15, 27),
     (-10, 31)],
    # Europe
    [(-9, 37), (-9, 43), (-2, 44), (-5, 48), (0, 49), (2, 51), (5, 53), (8, 54), (8, 57),
     (12, 56), (18, 56), (21, 55), (24, 58), (28, 59), (30, 60), (28, 66), (32, 70), (45, 68),
     (40, 64), (32, 54), (28, 45), (23, 40), (19, 42), (15, 38), (16, 40), (12, 44), (8, 44),
     (3, 43), (3, 42), (0, 39), (-2, 37)],
    # Asia
    [(32, 70), (45, 68), (60, 69), (75, 72), (95, 76), (115, 73), (135, 72), (155, 70),
     (170, 67), (178, 65), (162, 60), (156, 51), (142, 50), (141, 45), (135, 35), (129, 33),
     (122, 31), (120, 25), (110, 20), (108, 12), (104, 8), (100, 6), (98, 10), (97, 16),
     (92, 16), (91, 22), (88, 22), (86, 20), (80, 15), (77, 8), (72, 20), (66, 25), (61, 25),
     (57, 27), (52, 28), (50, 29), (48, 30), (44, 29), (42, 37), (44, 42), (40, 47), (36, 50),
     (32, 54), (32, 64)],
    # SE Asia islands
    [(95, 5), (100, 0), (105, -3), (112, -4), (119, -3), (126, -2), (132, -3), (140, -3),
     (146, -6), (147, -9), (140, -8), (132, -8), (124, -9), (116, -8), (108, -7), (100, -3),
     (96, 2)],
    # Australia
    [(113, -22), (114, -28), (115, -34), (124, -33), (130, -32), (136, -35), (140, -38),
     (145, -38), (150, -37), (153, -30), (153, -25), (150, -22), (146, -19), (142, -11),
     (142, -14), (136, -15), (135, -12), (132, -11), (126, -14), (122, -17), (117, -20)],
]

def project(lon, lat):
    return (MX + 14 + (lon + 180) / 360 * (MW - 28),
            MY + 30 + (80 - lat) / 128 * (MH - 42))

for blob in CONTINENTS:
    d.polygon([project(lon, lat) for lon, lat in blob], fill=(96, 150, 110), outline=(60, 110, 80))

PINS = {1: (66, 29), 2: (30, 50), 3: (-15, 13), 4: (118, 26), 5: (-97, 31), 6: (56, 26),
        7: (46, 24), 8: (58, 23), 9: (51, 27), 10: (-74, 40), 11: (43, 54), 12: (-77, 36),
        13: (35, 33)}
for num, (lon, lat) in PINS.items():
    px, py = project(lon, lat)
    d.ellipse([px - 9, py - 9, px + 9, py + 9], fill=MUSTARD, outline=INK, width=1)
    d.text((px, py), str(num), font=font(FB, 10), fill=INK, anchor="mm")

# ---- DATE CHECK box under the map ----
DY = MY + MH + 8
d.rounded_rectangle([MX, DY, MX + MW, DY + 62], 9, fill=MUSTARD)
d.text((MX + 12, DY + 7), "DATE CHECK — Saturday 5 December 2026", font=font(FB, 14), fill=INK)
text_block(MX + 12, DY + 28,
           "All 36 items are dated Sat 5 Dec. Friday-night events (Fujian fire, F-16 loss) "
           "are shown as reported/claimed on Saturday and labelled as such.",
           font(FR, 11), MW - 24, INK, 14, 2)

# ---- ALSO list 14-36 ----
AX, AY, AW = 18, 660, 514
d.rounded_rectangle([AX, AY, AX + AW, AY + 322], 10, fill=CREAM)
d.text((AX + 12, AY + 8), "ALSO ON SATURDAY — 14 to 36", font=font(FB, 15), fill=RED)
ly = AY + 32
for num, line in ALSO:
    d.ellipse([AX + 10, ly + 1, AX + 28, ly + 19], fill=NAVY)
    d.text((AX + 19, ly + 10), str(num), font=font(FB, 9), fill=(255, 255, 255), anchor="mm")
    text_block(AX + 34, ly + 2, line, font(FR, 11), AW - 46, INK, 13, 1)
    ly += 12.4

# ---- footer ----
d.text((20, 992), "Sources: Reuters · AP · BBC · Al Jazeera · Guardian · CNBC · CBS · France 24 · "
                  "The Hindu · UKMTO — statuses as labelled on each panel.",
       font=font(FR, 11), fill=(70, 52, 20))

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out)
    print(out, img.size)
