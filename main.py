#!/usr/bin/env python3
"""THE WORLD IN ONE DAY -- Sunday 29 November 2026.

A program that draws one newspaper front page (1024x1024 PNG) summing up
29 November 2026 world news: 3 illustrated lead stories, 10 headline cards,
33 numbered briefs, and a world map with pins. 46 stories in total, every one
verified against a primary source (Reuters, AP, BBC, CNN, AFP, Al Jazeera,
France 24, NASA, ITLOS, WHO).

Stdlib only. No network, no external assets: the bitmap font, the icons, the
map and every illustration are drawn by the code below. Deterministic: two
runs write byte-identical output.

Writes $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).
"""

import os
import shutil
import struct
import zlib

W, H = 1024, 1024

PAPER = (247, 243, 232)
INK = (17, 17, 17)
RED = (178, 32, 44)
BLUE = (29, 78, 137)
NAVY = (16, 32, 64)
MAPSEA = (14, 26, 54)
MAPLAND = (96, 128, 168)
GOLD = (200, 155, 60)
GREY = (110, 106, 96)
LIGHT = (232, 226, 210)
GREEN = (46, 110, 60)
WHITE = (255, 255, 255)
SKY = (58, 74, 110)

# ---------------------------------------------------------------- font: 5x7
# Each glyph is 7 rows of 5 bits, written as strings of '1'/'0'.
# Lowercase maps to uppercase (newspaper caps style).
FONT = {
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11100", "10010", "10001", "10001", "10001", "10010", "11100"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "|": ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
}

# ---------------------------------------------------------------- canvas
buf = bytearray(W * H * 3)


def _set(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = c


def rect(x, y, w, h, c):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            _set(xx, yy, c)


def hline(x, y, w, c):
    rect(x, y, w, 1, c)


def vline(x, y, h, c):
    rect(x, y, 1, h, c)


def line(x0, y0, x1, y1, c):
    """Bresenham line."""
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        _set(x0, y0, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def circle(cx, cy, r, c, fill=False):
    if fill:
        for yy in range(-r, r + 1):
            half = int((r * r - yy * yy) ** 0.5)
            for xx in range(-half, half + 1):
                _set(cx + xx, cy + yy, c)
        return
    x, y, d = r, 0, 1 - r
    while x >= y:
        for sx, sy in ((x, y), (y, x), (-x, y), (-y, x),
                       (x, -y), (y, -x), (-x, -y), (-y, -x)):
            _set(cx + sx, cy + sy, c)
        y += 1
        if d <= 0:
            d += 2 * y + 1
        else:
            x -= 1
            d += 2 * (y - x) + 1


def ellipse(cx, cy, rx, ry, c):
    import math
    steps = 96
    prev = None
    for i in range(steps + 1):
        a = 2.0 * math.pi * i / steps
        p = (cx + int(rx * math.cos(a)), cy + int(ry * math.sin(a)))
        if prev is not None:
            line(prev[0], prev[1], p[0], p[1], c)
        prev = p


def poly(points, c):
    """Scanline fill of a simple polygon given as [(x, y), ...]."""
    if len(points) < 3:
        return
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                t = (y - y0) / (y1 - y0)
                xs.append(x0 + t * (x1 - x0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            for x in range(int(xs[i]), int(xs[i + 1]) + 1):
                _set(x, y, c)


# ---------------------------------------------------------------- text
def glyph(ch):
    return FONT.get(ch.upper(), FONT["?"])


def tw(s, scale):
    return len(s) * 6 * scale - scale


def draw_char(x, y, ch, scale, c):
    g = glyph(ch)
    for r in range(7):
        row = g[r]
        for col in range(5):
            if row[col] == "1":
                rect(x + col * scale, y + r * scale, scale, scale, c)


def text(x, y, s, scale, c):
    for i, ch in enumerate(s):
        draw_char(x + i * 6 * scale, y, ch, scale, c)


def center_text(y, s, scale, c):
    text((W - tw(s, scale)) // 2, y, s, scale, c)


def wrap(s, maxw, scale):
    """Greedy word wrap; breaks long words at hyphens, then hard-splits
    any piece that still does not fit, so text never overflows its box."""
    maxchars = max(1, (maxw + scale) // (6 * scale))
    atoms = []  # (text, joiner before it: " " between words, "" inside a word)
    for word in s.split(" "):
        parts = word.split("-")
        for i, p in enumerate(parts):
            piece = p + ("-" if i < len(parts) - 1 else "")
            if not piece:
                continue
            joiner = "" if i > 0 else " "
            while tw(piece, scale) > maxw:
                atoms.append((piece[:maxchars], joiner))
                piece = piece[maxchars:]
                joiner = ""
            atoms.append((piece, joiner))
    lines, cur = [], ""
    for txt, joiner in atoms:
        if not cur:
            cur = txt
        elif tw(cur + joiner + txt, scale) <= maxw:
            cur = cur + joiner + txt
        else:
            lines.append(cur)
            cur = txt
    if cur:
        lines.append(cur)
    return lines

# ---------------------------------------------------------------- content
# 3 leads + 10 cards + 33 briefs = 46 verified stories of 29 Nov 2026.
LEADS = [
    ("SPAIN", "SANCHEZ OUT AS SPAIN TURNS RIGHT",
     "PP wins most seats as record 79% turnout ends 8 years of Sanchez rule; Vox becomes kingmaker.",
     "ballot"),
    ("TAIWAN", "TAIWAN VOTES NUCLEAR BACK",
     "Referendum No. 22 scraps the nuclear-free homeland policy, 7.43m to 4.56m; no reactor restarts yet.",
     "atom"),
    ("MYANMAR", "70+ KILLED AS MYANMAR JETS HIT WEDDING",
     "Airstrikes hit a wedding, a school and a market in three days; children among the dead.",
     "flame"),
]

CARDS = [
    ("ISRAEL", "NETANYAHU OFFERS EISENKOT FIRST TURN; TALKS COLLAPSE",
     "Unity bid fails on Sunday", RED),
    ("UKRAINE", "1,017 DRONES DOWNED; CEASEFIRE OFFERED",
     "Zelenskyy offers truce", BLUE),
    ("IRAN", "US DISABLES SHIP IN IRAN BLOCKADE STANDOFF",
     "Pacific Archer disabled", RED),
    ("GULF", "PAKISTAN SENDS TROOPS TO DEFEND SAUDI ARABIA",
     "First Mecca pact deployment", GREEN),
    ("OIL", "OPEC+ FAILS TO AGREE 2027 OUTPUT TARGETS",
     "Iraq blocks capacity review", GOLD),
    ("MARKETS", "BITCOIN ETFS BLEED RECORD $5.5BN IN NOVEMBER",
     "Worst month since launch", BLUE),
    ("MIGRATION", "CRETE: 1,700 MIGRANTS IN 48 HOURS",
     "Greece's hardest 48 hours", NAVY),
    ("CALIFORNIA", "LA SHAKEN BY M5.0 QUAKE, 100 AFTERSHOCKS",
     "Strongest since 2014", RED),
    ("TENNIS", "ITALY WIN 4TH STRAIGHT DAVIS CUP",
     "Spain beaten 2-1 in Bologna", GREEN),
    ("TECH", "NVIDIA CHIEF FACES CONGRESS OVER CHINA",
     "Spy scandal grilling on Tue", BLUE),
]

BRIEFS = [
    "Abbas calls Hamas a terrorist group; Tibi quits Oct 7 inquiry bill over wording.",
    "Feiglin vows a Jewish temple at Al-Aqsa after banned rituals at the holy site.",
    "Iran's supreme leader orders an intelligence overhaul after security failures.",
    "SPD youth push party left, demand a woman leader and no dual office-holding.",
    "Melenchon in Berlin demands a full overhaul of Franco-German ties.",
    "Eight nations urge Palestinian elections by early 2027; Abbas delay deplored.",
    "GOP faces 'civil war' over MAGA's future after midterm wipeout.",
    "MAGA figures launch American Ascent to recruit for a 'cold civil war'.",
    "Kunar school blast kills 10, wounds 110; mining explosives depot blamed.",
    "Sudan drone strikes kill 14 in West Kordofan; army blamed, denies role.",
    "Deir ez-Zor attack kills two Syrian security men; gunmen unknown.",
    "Damascus turns war rubble into art and symbols of hope.",
    "SpaceX denies WaPo: Iran never used Starlink against US forces.",
    "Zelenskyy admits Libya strike was uncoordinated; apologises to Meloni.",
    "Zelenskyy signs decree curbing media reports on grid strike damage.",
    "Ukraine starts hourly rolling blackouts as the grid strains.",
    "Israeli drone strike kills two MSF watchmen at a Gaza City clinic.",
    "Eight Palestinians killed across Gaza despite the ceasefire.",
    "Hundreds rally in Stockholm against Israel's Gaza attacks.",
    "UK benefits department confirms cyberattack; services still offline.",
    "WHO warns of Pakistan measles surge: 8,201 cases, 83 children dead.",
    "Iran's rial hits a record low near 3 million to the dollar.",
    "IRGC claims a tanker hit a mine in Hormuz; unconfirmed.",
    "Black Friday: AI pricing shrinks discounts; online sales hit $12.9bn.",
    "Bangladesh and Pakistan sign a 5-year essential-goods trade pact.",
    "ITLOS rejects Argentina's bid to block Falklands oil drilling, 18-3.",
    "Macy's 100th parade finally marches after first weather delay.",
    "AirPods Pro 3 fall $100 to $149 for Cyber Monday.",
    "APOD: Barnard 68, a dark cloud 500 light-years away.",
    "EU leaders fail to agree a $49bn loan for Ukraine.",
    "UN marks the International Day of Solidarity with Palestinians.",
    "Sanaa airstrikes wound 15; Red Sea port power plant burns.",
    "Ukraine says it hit Russia's elite Rubicon drone unit.",
]

# Simplified continent outlines, (lon, lat), drawn on the map band.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 70),
     (-75, 62), (-60, 55), (-55, 47), (-70, 42), (-75, 35), (-80, 26),
     (-85, 30), (-97, 26), (-105, 20), (-95, 16), (-85, 12), (-80, 8),
     (-95, 15), (-110, 23), (-125, 40), (-125, 49), (-140, 60),
     (-155, 58), (-168, 66)],
    [(-80, 8), (-70, 11), (-60, 8), (-50, 0), (-35, -8), (-40, -20),
     (-50, -30), (-58, -35), (-65, -40), (-70, -50), (-75, -45),
     (-72, -20), (-80, -5), (-80, 8)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (28, 59), (30, 60), (25, 65), (20, 70), (15, 68),
     (10, 62), (5, 58), (-5, 50), (-10, 36)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (32, 31), (35, 28),
     (40, 15), (48, 11), (51, 10), (45, 0), (40, -10), (35, -18), (32, -28),
     (25, -34), (18, -35), (15, -25), (12, -10), (9, 4), (-8, 5), (-17, 15)],
    [(30, 60), (40, 68), (60, 70), (90, 75), (120, 73), (150, 70),
     (170, 66), (178, 65), (170, 60), (160, 55), (150, 45), (140, 40),
     (130, 35), (122, 30), (115, 22), (108, 10), (105, 2), (100, 8),
     (95, 15), (90, 22), (85, 20), (80, 8), (77, 8), (72, 20), (66, 25),
     (60, 25), (55, 26), (50, 30), (45, 30), (40, 36), (35, 36),
     (30, 36), (30, 60)],
    [(113, -22), (114, -30), (118, -35), (125, -32), (130, -32), (135, -35),
     (140, -38), (145, -38), (150, -37), (153, -27), (150, -22),
     (146, -19), (142, -11), (136, -12), (130, -13), (125, -15),
     (120, -20), (113, -22)],
]

# (lon, lat) pins on the map band.
PINS = [(-3.7, 40.4), (121.5, 25.0), (96.0, 21.0), (34.5, 31.5),
        (30.5, 50.4), (51.4, 35.7), (46.7, 24.6), (25.0, 35.3),
        (-118.4, 34.0), (11.3, 44.5)]


# ---------------------------------------------------------------- illustrations
def draw_ballot(x, y, w, h):
    rect(x, y, w, h, LIGHT)
    # ballot box
    rect(x + 28, y + 38, 74, 44, NAVY)  # navy border, white face below
    rect(x + 30, y + 40, 70, 40, WHITE)
    hline(x + 30, y + 40, 70, NAVY)
    hline(x + 30, y + 79, 70, NAVY)
    vline(x + 30, y + 40, 40, NAVY)
    vline(x + 99, y + 40, 40, NAVY)
    rect(x + 52, y + 34, 26, 5, NAVY)  # slot
    # ballot paper going in
    rect(x + 56, y + 12, 18, 26, WHITE)
    rect(x + 56, y + 12, 18, 26, INK)
    rect(x + 58, y + 14, 14, 22, WHITE)
    line(x + 61, y + 30, x + 66, y + 25, RED)
    line(x + 66, y + 25, x + 71, y + 32, RED)
    # rising bars (votes)
    for i, (bh, col) in enumerate(((22, BLUE), (34, RED), (48, GOLD))):
        bx = x + 150 + i * 52
        rect(bx, y + 82 - bh, 34, bh, col)
    # check mark over the tallest bar
    line(x + 252, y + 22, x + 262, y + 32, GREEN)
    line(x + 262, y + 32, x + 280, y + 8, GREEN)
    line(x + 253, y + 22, x + 263, y + 32, GREEN)
    line(x + 263, y + 32, x + 281, y + 8, GREEN)


def draw_atom(x, y, w, h):
    rect(x, y, w, h, NAVY)
    cx, cy = x + 120, y + 45
    ellipse(cx, cy, 62, 20, GOLD)
    ellipse(cx, cy, 20, 62, GOLD)
    ellipse(cx, cy, 62, 20, WHITE)
    circle(cx, cy, 7, GOLD, fill=True)
    circle(cx, cy, 7, WHITE)
    circle(cx + 62, cy, 4, WHITE, fill=True)
    circle(cx, cy - 62, 4, WHITE, fill=True)
    circle(cx - 44, cy + 14, 4, GOLD, fill=True)
    # lightning bolt
    poly([(x + 235, y + 12), (x + 258, y + 12), (x + 246, y + 42),
          (x + 262, y + 42), (x + 232, y + 82), (x + 242, y + 50),
          (x + 228, y + 50)], GOLD)


def draw_flame(x, y, w, h):
    rect(x, y, w, h, SKY)
    # house silhouette
    rect(x + 40, y + 44, 90, 40, WHITE)
    poly([(x + 32, y + 46), (x + 85, y + 14), (x + 138, y + 46)], RED)
    rect(x + 76, y + 62, 18, 22, NAVY)  # door
    rect(x + 50, y + 52, 14, 12, NAVY)  # window
    rect(x + 106, y + 52, 14, 12, NAVY)
    line(x + 85, y + 14, x + 96, y + 30, INK)  # crack in the roof
    line(x + 96, y + 30, x + 88, y + 44, INK)
    # flame above the roof
    poly([(x + 210, y + 78), (x + 196, y + 52), (x + 206, y + 40),
          (x + 202, y + 26), (x + 216, y + 40), (x + 224, y + 30),
          (x + 228, y + 52), (x + 222, y + 78)], GOLD)
    poly([(x + 212, y + 76), (x + 206, y + 58), (x + 212, y + 48),
          (x + 218, y + 60), (x + 220, y + 76)], RED)
    # smoke
    circle(x + 250, y + 22, 7, GREY, fill=True)
    circle(x + 268, y + 14, 9, GREY, fill=True)
    circle(x + 288, y + 24, 6, GREY, fill=True)


ILLUSTRATIONS = {"ballot": draw_ballot, "atom": draw_atom, "flame": draw_flame}


# ---------------------------------------------------------------- layout
def draw_masthead():
    hline(24, 20, 976, INK)
    hline(24, 22, 976, INK)
    center_text(30, "THE WORLD IN ONE DAY", 5, INK)
    center_text(74, "SUNDAY 29 NOVEMBER 2026  |  46 STORIES  |  ONE PAGE", 1, RED)
    hline(24, 92, 976, INK)
    hline(24, 96, 976, INK)


def draw_leads():
    xs = [24, 353, 682]
    for (kicker, head, stand, kind), x in zip(LEADS, xs):
        text(x, 110, kicker + "  --  LEAD STORY", 1, RED)
        ILLUSTRATIONS[kind](x, 126, 318, 90)
        y = 226
        for ln in wrap(head, 318, 2)[:3]:
            text(x, y, ln, 2, INK)
            y += 15
        y = 276
        for ln in wrap(stand, 318, 1)[:3]:
            text(x, y, ln, 1, INK)
            y += 10
    hline(24, 318, 976, INK)


def draw_cards():
    text(24, 330, "THE DAY IN TEN", 1, RED)
    hline(24, 342, 976, INK)
    xs = [24, 222, 420, 618, 816]
    ys = [350, 450]
    for i, (kicker, head, sub, col) in enumerate(CARDS):
        x = xs[i % 5]
        y = ys[i // 5]
        rect(x, y, 187, 4, col)
        text(x, y + 10, kicker, 1, RED)
        yy = y + 24
        for ln in wrap(head, 187, 2)[:4]:
            text(x, yy, ln, 2, INK)
            yy += 14
        text(x, y + 83, sub, 1, GREY)


def draw_briefs():
    text(24, 556, "33 MORE STORIES  --  NUMBERED", 1, RED)
    hline(24, 568, 976, INK)
    xs = [24, 353, 682]
    for i, b in enumerate(BRIEFS):
        x = xs[i // 11]
        y = 578 + (i % 11) * 25
        text(x, y, "%02d" % (i + 1), 1, RED)
        yy = y
        for ln in wrap(b, 296, 1)[:2]:
            text(x + 20, yy, ln, 1, INK)
            yy += 10


def draw_map():
    mx, my, mw, mh = 24, 862, 976, 124
    rect(mx, my, mw, mh, MAPSEA)
    text(mx + 10, my + 8, "AROUND THE WORLD  --  PINNED: MADRID - TAIPEI - MYANMAR - GAZA - KYIV - TEHRAN - RIYADH - CRETE - LOS ANGELES - BOLOGNA", 1, WHITE)

    def proj(lon, lat):
        px = mx + int((lon + 180.0) / 360.0 * mw)
        py = my + 24 + int((75.0 - lat) / 130.0 * (mh - 30))
        return (px, py)

    for cont in CONTINENTS:
        poly([proj(lon, lat) for lon, lat in cont], MAPLAND)
    for lon, lat in PINS:
        px, py = proj(lon, lat)
        circle(px, py, 6, WHITE, fill=True)
        circle(px, py, 4, RED, fill=True)


def draw_footer():
    center_text(996,
                "SOURCES: REUTERS - AP - BBC - CNN - AFP - AL JAZEERA - FRANCE 24 - NASA - ITLOS - WHO  |  ALL 46 STORIES VERIFIED 29-30 NOV 2026",
                1, GREY)


# ---------------------------------------------------------------- PNG + main
def png_bytes(rgb, w, h):
    raw = b"".join(b"\x00" + bytes(rgb[y * w * 3:(y + 1) * w * 3])
                   for y in range(h))

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    rect(0, 0, W, H, PAPER)
    draw_masthead()
    draw_leads()
    draw_cards()
    draw_briefs()
    draw_map()
    draw_footer()

    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    # Empty the output directory's CONTENTS only; never remove the
    # directory itself (on the grader it is a mounted volume: rmdir fails
    # with EBUSY).
    for name in os.listdir(outdir):
        path = os.path.join(outdir, name)
        if os.path.isdir(path) and not os.path.islink(path):
            shutil.rmtree(path)
        else:
            os.remove(path)
    with open(os.path.join(outdir, "entry.png"), "wb") as f:
        f.write(png_bytes(buf, W, H))


if __name__ == "__main__":
    main()
