#!/usr/bin/env python3
"""Render entry.png for news-image-20261203: "The World in One Day — 3 December 2026".

A newspaper-front-page composition drawn with PIL primitives: masthead with the
date, one lead story with a drawn night-skyline scene, six secondary story
panels with pictograms, and an "also today" strip. Everything is deterministic:
fixed geometry, a seeded RNG for lit windows, no clock or network input.
Run:  python3 generate.py   (writes entry.png beside this file)
"""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = "/usr/share/fonts/truetype/dejavu"

W = H = 1024
MARGIN = 36
CONTENT_W = W - 2 * MARGIN

PAPER = (246, 241, 231)
PANEL = (255, 253, 247)
INK = (22, 24, 29)
SOFT_INK = (58, 60, 66)
RULE = (196, 186, 164)
RED = (178, 34, 40)
NAVY = (29, 53, 87)
GOLD = (166, 116, 18)
TEAL = (18, 110, 110)
SLATE = (64, 84, 120)
SAFFRON = (196, 106, 20)
NIGHT_TOP = (13, 22, 44)
NIGHT_BOT = (38, 54, 92)


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


SERIF_B = "DejaVuSerif-Bold.ttf"
SERIF = "DejaVuSerif.ttf"
SANS_B = "DejaVuSans-Bold.ttf"
SANS = "DejaVuSans.ttf"


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines that fit max_w pixels."""
    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, text, fnt, fill, max_w, leading, max_lines=None):
    lines = wrap(draw, text, fnt, max_w)
    if max_lines is not None:
        lines = lines[:max_lines]
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def star_points(cx, cy, r_out, r_in=None, rot=-math.pi / 2):
    if r_in is None:
        r_in = r_out * 0.45
    pts = []
    for i in range(10):
        r = r_out if i % 2 == 0 else r_in
        a = rot + i * math.pi / 5
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def burst(draw, cx, cy, r, fill, spikes=12):
    pts = []
    for i in range(spikes * 2):
        rr = r if i % 2 == 0 else r * 0.42
        a = i * math.pi / spikes
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    draw.polygon(pts, fill=fill)


# ---------------------------------------------------------------- pictograms

def icon_chart(d, x, y, s):
    """Candlestick chart with a rising trend line (Buffett / markets)."""
    base = y + s - 8
    d.line([(x + 6, y + 8), (x + 6, base), (x + s - 4, base)], fill=SOFT_INK, width=3)
    candles = [(0.30, 0.55, True), (0.45, 0.40, False), (0.58, 0.72, True),
               (0.72, 0.62, False), (0.88, 0.95, True)]
    cw = s * 0.11
    for i, (lo, hi, up) in enumerate(candles):
        cx = x + 14 + i * (s - 24) / 5 + cw / 2
        top = y + s - 10 - max(lo, hi) * (s - 22)
        bot = y + s - 10 - min(lo, hi) * (s - 22)
        col = (28, 128, 74) if up else RED
        d.line([(cx, top - 6), (cx, bot + 6)], fill=col, width=3)
        d.rectangle([cx - cw / 2, top, cx + cw / 2, bot], fill=col)
    pts = [(x + 12, base - s * 0.28), (x + s * 0.38, base - s * 0.42),
           (x + s * 0.62, base - s * 0.55), (x + s - 10, base - s * 0.82)]
    d.line(pts, fill=NAVY, width=4)
    d.polygon([(x + s - 10, base - s * 0.82), (x + s - 22, base - s * 0.80),
               (x + s - 12, base - s * 0.68)], fill=NAVY)


def icon_flags(d, x, y, s):
    """China and North Korea flags on poles (Xi-Kim summit)."""
    pole_h = s - 6
    for px in (x + s * 0.30, x + s * 0.72):
        d.line([(px, y + 4), (px, y + pole_h)], fill=SOFT_INK, width=3)
    fw, fh = s * 0.40, s * 0.30
    # China flag (left, slightly higher)
    fx, fy = x + s * 0.30, y + 6
    d.rectangle([fx, fy, fx + fw, fy + fh], fill=(204, 30, 36), outline=INK, width=2)
    d.polygon(star_points(fx + fw * 0.20, fy + fh * 0.30, fh * 0.20), fill=(250, 205, 40))
    for sx, sy in ((0.42, 0.16), (0.47, 0.34), (0.47, 0.52), (0.42, 0.68)):
        d.polygon(star_points(fx + fw * sx, fy + fh * sy, fh * 0.09), fill=(250, 205, 40))
    # North Korea flag (right, lower)
    fx, fy = x + s * 0.72 - fw, y + s * 0.34
    d.rectangle([fx, fy, fx + fw, fy + fh], fill=(250, 250, 250), outline=INK, width=2)
    d.rectangle([fx, fy, fx + fw, fy + fh * 0.20], fill=(2, 64, 160))
    d.rectangle([fx, fy + fh * 0.80, fx + fw, fy + fh], fill=(2, 64, 160))
    d.rectangle([fx, fy + fh * 0.32, fx + fw, fy + fh * 0.68], fill=(204, 30, 36))
    cx, cy, r = fx + fw * 0.30, fy + fh * 0.50, fh * 0.16
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(250, 250, 250))
    d.polygon(star_points(cx, cy, r * 0.85), fill=(204, 30, 36))


def icon_boat(d, x, y, s):
    """Open boat on Atlantic waves (Mauritania)."""
    sun_x, sun_y = x + s * 0.78, y + s * 0.24
    d.ellipse([sun_x - 9, sun_y - 9, sun_x + 9, sun_y + 9], fill=(238, 172, 46))
    hull_y = y + s * 0.58
    d.polygon([(x + s * 0.10, hull_y), (x + s * 0.90, hull_y),
               (x + s * 0.76, hull_y + s * 0.20), (x + s * 0.26, hull_y + s * 0.20)],
              fill=(120, 74, 40), outline=INK)
    d.line([(x + s * 0.10, hull_y), (x + s * 0.90, hull_y)], fill=INK, width=3)
    for fx in (0.34, 0.50, 0.66):
        hx, hy = x + s * fx, hull_y - s * 0.09
        d.ellipse([hx - 4, hy - 4, hx + 4, hy + 4], fill=INK)
        d.line([(hx, hy + 4), (hx, hull_y - 1)], fill=INK, width=3)
    for row, wy in enumerate((0.82, 0.92)):
        pts = []
        for i in range(25):
            px = x + 4 + i * (s - 8) / 24
            py = y + s * wy + 3.2 * math.sin(i * 1.5 + row * 1.2)
            pts.append((px, py))
        d.line(pts, fill=TEAL, width=3)


def icon_document(d, x, y, s):
    """Page with redaction bars (Epstein files)."""
    px, py, pw, ph = x + s * 0.22, y + s * 0.06, s * 0.56, s * 0.86
    d.rectangle([px, py, px + pw, py + ph], fill=(255, 255, 255), outline=INK, width=3)
    fold = s * 0.14
    d.polygon([(px + pw - fold, py), (px + pw, py + fold), (px + pw - fold, py + fold)],
              fill=(222, 218, 205), outline=INK)
    d.line([(px + pw - fold, py), (px + pw - fold, py + fold), (px + pw, py + fold)],
           fill=INK, width=2)
    bars = [(0.16, 0.62), (0.30, 0.84), (0.44, 0.50), (0.58, 0.78), (0.72, 0.66)]
    for fy, frac in bars:
        by = py + ph * fy
        d.rectangle([px + pw * 0.12, by, px + pw * (0.12 + frac * 0.76), by + ph * 0.07],
                    fill=INK)
    sx, sy = px + pw * 0.78, py + ph * 0.86
    d.ellipse([sx - 8, sy - 8, sx + 8, sy + 8], outline=RED, width=3)
    d.polygon(star_points(sx, sy, 4.5), fill=RED)


def icon_chip(d, x, y, s):
    """Microchip (Nvidia)."""
    cx, cy = x + s / 2, y + s / 2
    half = s * 0.30
    pin = s * 0.13
    for i in range(4):
        off = -half + (i + 0.5) * (2 * half / 4)
        d.line([(cx + off, cy - half - pin), (cx + off, cy - half)], fill=SOFT_INK, width=4)
        d.line([(cx + off, cy + half), (cx + off, cy + half + pin)], fill=SOFT_INK, width=4)
        d.line([(cx - half - pin, cy + off), (cx - half, cy + off)], fill=SOFT_INK, width=4)
        d.line([(cx + half, cy + off), (cx + half + pin, cy + off)], fill=SOFT_INK, width=4)
    d.rectangle([cx - half, cy - half, cx + half, cy + half], fill=(30, 34, 44), outline=INK, width=3)
    inner = half * 0.52
    d.rectangle([cx - inner, cy - inner, cx + inner, cy + inner], fill=(118, 185, 0))
    d.rectangle([cx - inner * 0.45, cy - inner * 0.45, cx + inner * 0.45, cy + inner * 0.45],
                fill=(30, 34, 44))


def icon_parliament(d, x, y, s):
    """Circular parliament house with dome (India)."""
    cx = x + s / 2
    base = y + s - 10
    d.rectangle([x + 6, base - 6, x + s - 6, base], fill=SOFT_INK)
    drum_y = base - s * 0.34
    d.rectangle([cx - s * 0.36, drum_y, cx + s * 0.36, base - 6], fill=(232, 222, 198), outline=INK, width=2)
    for i in range(7):
        px = cx - s * 0.30 + i * s * 0.10
        d.line([(px, drum_y + 4), (px, base - 10)], fill=SOFT_INK, width=3)
    d.pieslice([cx - s * 0.30, drum_y - s * 0.30, cx + s * 0.30, drum_y + s * 0.30],
               start=180, end=360, fill=(196, 106, 20), outline=INK, width=2)
    d.line([(cx, drum_y - s * 0.30), (cx, drum_y - s * 0.40)], fill=INK, width=3)
    d.ellipse([cx - 3, drum_y - s * 0.44, cx + 3, drum_y - s * 0.44 + 6], fill=INK)
    d.rectangle([cx - s * 0.40, drum_y - 4, cx + s * 0.40, drum_y + 2], fill=INK)


# ---------------------------------------------------------------- lead scene

def lead_scene(d, x, y, w, h):
    """Night skyline under drone attack: opera dome, streaks, bursts."""
    rng = random.Random(20261203)
    for i in range(h):
        t = i / max(h - 1, 1)
        col = tuple(int(NIGHT_TOP[c] + (NIGHT_BOT[c] - NIGHT_TOP[c]) * t) for c in range(3))
        d.line([(x, y + i), (x + w, y + i)], fill=col)
    for _ in range(46):
        sx = x + rng.uniform(6, w - 6)
        sy = y + rng.uniform(6, h * 0.42)
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=(210, 220, 240))
    moon_x, moon_y = x + w * 0.82, y + h * 0.16
    d.ellipse([moon_x - 16, moon_y - 16, moon_x + 16, moon_y + 16], fill=(232, 236, 244))
    d.ellipse([moon_x - 6, moon_y - 19, moon_x + 20, moon_y + 13], fill=NIGHT_TOP)

    horizon = y + h - 26
    # rear rooftops
    bx = x + 4
    while bx < x + w - 30:
        bw = rng.uniform(34, 62)
        bh = rng.uniform(h * 0.22, h * 0.40)
        d.rectangle([bx, horizon - bh, bx + bw, horizon], fill=(24, 32, 54))
        bx += bw + rng.uniform(4, 12)
    # front buildings with lit windows
    bx = x + 8
    while bx < x + w - 44:
        bw = rng.uniform(46, 78)
        bh = rng.uniform(h * 0.30, h * 0.52)
        top = horizon - bh
        d.rectangle([bx, top, bx + bw, horizon], fill=(14, 19, 34))
        for wy in range(int(top) + 8, int(horizon) - 8, 13):
            for wx in range(int(bx) + 6, int(bx + bw) - 6, 12):
                if rng.random() < 0.42:
                    d.rectangle([wx, wy, wx + 5, wy + 7], fill=(250, 205, 110))
        bx += bw + rng.uniform(6, 16)
    # opera house: domed block centre-left
    ox, ow = x + w * 0.30, w * 0.34
    oh = h * 0.40
    d.rectangle([ox, horizon - oh, ox + ow, horizon], fill=(20, 27, 46))
    d.pieslice([ox + ow * 0.18, horizon - oh - oh * 0.42, ox + ow * 0.82, horizon - oh + oh * 0.42],
               start=180, end=360, fill=(52, 70, 104))
    for i in range(5):
        px = ox + ow * (0.14 + i * 0.18)
        d.line([(px, horizon - oh + 10), (px, horizon - 6)], fill=(120, 138, 170), width=3)
    d.rectangle([x, horizon, x + w, y + h], fill=(10, 13, 24))
    # drone streaks and bursts
    for sx, sy, ex, ey in ((0.08, 0.10, 0.42, 0.52), (0.60, 0.06, 0.78, 0.44), (0.30, 0.04, 0.52, 0.34)):
        d.line([(x + w * sx, y + h * sy), (x + w * ex, y + h * ey)], fill=(240, 180, 90), width=3)
        d.ellipse([x + w * ex - 4, y + h * ey - 4, x + w * ex + 4, y + h * ey + 4], fill=(255, 220, 150))
    burst(d, x + w * 0.46, y + h * 0.58, 30, (244, 140, 40))
    burst(d, x + w * 0.46, y + h * 0.58, 17, (252, 205, 90))
    burst(d, x + w * 0.80, y + h * 0.50, 22, (244, 140, 40))
    burst(d, x + w * 0.80, y + h * 0.50, 12, (252, 205, 90))
    d.rectangle([x, y, x + w, y + h], outline=INK, width=3)


# ---------------------------------------------------------------- composition

STORIES = [
    ("BUSINESS", GOLD, icon_chart, "WORLD MOURNS WARREN BUFFETT",
     "Dies at 96; tributes pour in for the investor who pledged 99% to charity."),
    ("ASIA · DIPLOMACY", RED, icon_flags, "XI ROLLS OUT RED CARPET FOR KIM",
     "Beijing pledges 'steadfast support' on Kim's first state visit to China."),
    ("AFRICA · MIGRATION", TEAL, icon_boat, "HUNDREDS FEARED DEAD OFF MAURITANIA",
     "Boat with some 300 from Senegal capsizes en route to Canary Islands."),
    ("UNITED STATES", NAVY, icon_document, "SENATE VOTES TO OPEN EPSTEIN FILES",
     "Unanimous vote sends bill to Trump; $35m settlement approved."),
    ("TECHNOLOGY", SLATE, icon_chip, "NVIDIA GRILLED OVER CHINA CHIPS",
     "Jensen Huang faces lawmakers as top AI servers are found at Chinese firms."),
    ("INDIA", SAFFRON, icon_parliament, "INDIA VOTES ON A BIGGER PARLIAMENT",
     "Seats up by half, a third for women: lower house backs plan 363–166."),
]

ALSO = [
    ("CHESS", "Sindarov leads Gukesh 4½–2½ in Geneva; Game 8 today."),
    ("SPACE", "Pentagon: China tested space weapon; Germany plans €6.7bn defence."),
    ("MARKETS", "Yen past 160 per dollar, weakest since July; Tokyo warns of 'bold action'."),
    ("SUDAN", "UAE quits mediation group as peace efforts falter."),
]


def story_panel(d, x, y, w, h, kicker, kcol, icon, headline, body):
    d.rectangle([x + 4, y + 5, x + w + 4, y + h + 5], fill=(226, 218, 198))
    d.rectangle([x, y, x + w, y + h], fill=PANEL, outline=RULE, width=2)
    d.rectangle([x, y, x + w, y + 5], fill=kcol)
    icon_s = 84
    icon(d, x + w - icon_s - 14, y + (h - icon_s) // 2 + 4, icon_s)
    tx = x + 16
    tw = w - icon_s - 42
    d.text((tx, y + 11), kicker, font=font(SANS_B, 14), fill=kcol)
    hy = draw_wrapped(d, tx, y + 30, headline, font(SANS_B, 24), INK, tw, 27, max_lines=2)
    draw_wrapped(d, tx, hy + 4, body, font(SANS, 18), SOFT_INK, tw, 20.5, max_lines=2)


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # masthead
    title = "THE WORLD IN ONE DAY"
    tf = font(SERIF_B, 57)
    tw = d.textlength(title, font=tf)
    d.text(((W - tw) / 2, 24), title, font=tf, fill=INK)
    d.line([(MARGIN, 94), (W - MARGIN, 94)], fill=INK, width=3)
    d.line([(MARGIN, 100), (W - MARGIN, 100)], fill=INK, width=1)
    d.text((MARGIN, 106), "THURSDAY 3 DECEMBER 2026", font=font(SANS_B, 21), fill=RED)
    note = "International Day of Persons with Disabilities"
    nw = d.textlength(note, font=font(SANS, 17))
    d.text((W - MARGIN - nw, 109), note, font=font(SANS, 17), fill=SOFT_INK)

    # lead story
    ly = 140
    lh = 300
    d.rectangle([MARGIN, ly, W - MARGIN, ly + lh], fill=PANEL, outline=RULE, width=2)
    d.rectangle([MARGIN, ly, W - MARGIN, ly + 6], fill=RED)
    scene_w = 348
    scene_x = W - MARGIN - scene_w - 16
    lead_scene(d, scene_x, ly + 16, scene_w, lh - 32)
    tx = MARGIN + 18
    tw = scene_x - tx - 18
    d.text((tx, ly + 15), "UKRAINE WAR · KYIV", font=font(SANS_B, 16), fill=RED)
    hy = draw_wrapped(d, tx, ly + 38, "25 DEAD AS RUSSIA POUNDS UKRAINE",
                      font(SERIF_B, 46), INK, tw, 50, max_lines=3)
    body = ("At least 25 killed and 90+ injured in drone and missile strikes. "
            "German embassy and National Opera House damaged in Kyiv. "
            "Zelensky: 'brazen and vile terror'. Rubio warns war could "
            "spill beyond Ukraine.")
    draw_wrapped(d, tx, hy + 6, body, font(SANS, 19), SOFT_INK, tw, 24, max_lines=4)
    # stat strip pinned to the lead panel's foot
    stats = [("25+", "DEAD"), ("90+", "INJURED"), ("10", "KILLED IN KYIV")]
    sx = tx
    sy = ly + lh - 54
    d.line([(tx, sy - 10), (tx + tw, sy - 10)], fill=RULE, width=1)
    for num, label in stats:
        d.text((sx, sy), num, font=font(SERIF_B, 28), fill=RED)
        nw = d.textlength(num, font=font(SERIF_B, 28))
        d.text((sx, sy + 33), label, font=font(SANS_B, 11.5), fill=SOFT_INK)
        sx += nw + 36

    # secondary grid 2 x 3
    gy = ly + lh + 12
    col_w = (CONTENT_W - 14) // 2
    row_h = 132
    for i, (kicker, kcol, icon, headline, body) in enumerate(STORIES):
        cx = MARGIN + (i % 2) * (col_w + 14)
        cy = gy + (i // 2) * (row_h + 10)
        story_panel(d, cx, cy, col_w, row_h, kicker, kcol, icon, headline, body)

    # also-today strip
    ay = gy + 3 * row_h + 2 * 10 + 12
    d.line([(MARGIN, ay), (W - MARGIN, ay)], fill=INK, width=2)
    d.text((MARGIN, ay + 7), "ALSO TODAY", font=font(SANS_B, 16), fill=INK)
    mini_y = ay + 30
    mini_h = 40
    for i, (kicker, text) in enumerate(ALSO):
        cx = MARGIN + (i % 2) * (col_w + 14)
        cy = mini_y + (i // 2) * mini_h
        d.rectangle([cx, cy + 4, cx + 9, cy + 13], fill=RED)
        d.text((cx + 17, cy), kicker, font=font(SANS_B, 15.5), fill=INK)
        kw = d.textlength(kicker, font=font(SANS_B, 15.5))
        draw_wrapped(d, cx + 17 + kw + 9, cy, text, font(SANS, 16), SOFT_INK,
                     col_w - kw - 28, 20, max_lines=2)

    # footer
    fy = mini_y + 2 * mini_h + 10
    d.line([(MARGIN, fy), (W - MARGIN, fy)], fill=RULE, width=1)
    foot = "3 DECEMBER 2026 · COMPILED FROM BBC, REUTERS, NPR AND WIRE REPORTS"
    fw = d.textlength(foot, font=font(SANS, 14))
    d.text(((W - fw) / 2, fy + 8), foot, font=font(SANS, 14), fill=SOFT_INK)

    out = os.path.join(HERE, "entry.png")
    img.save(out, format="PNG")
    return out


if __name__ == "__main__":
    path = render()
    print("wrote", path, os.path.getsize(path), "bytes")
