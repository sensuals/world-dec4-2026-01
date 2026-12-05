#!/usr/bin/env python3
"""Draw Friday 4 December 2026 as a one-page world-news broadsheet.

Final edition v4, refreshed after the day ended everywhere: 37
dated stories, every one a 4 December result. Three hero panels
(US jobs, Kyiv mourning, Hormuz claim), a numbers strip, a UTC
timeline, 10 illustrated cards (#4-13) each with a
why-it-matters line, a pin map, 24 also-briefs and a date check
naming the 3 December stories left out. Every figure
is attributed in the image; one-sided claims say who claimed them.
Scenes are flat code-drawn metaphors, not photos.

Output: entry.png beside this file, 1024x1024 PNG.
Deterministic: fixed layout and data, no random, no network,
no clock.
"""

import io
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))

CREAM = (246, 240, 226)
NAVY = (18, 38, 63)
INK = (25, 25, 25)
RED = (166, 43, 37)
GREEN = (30, 122, 60)
AMBER = (183, 121, 31)
GOLD = (201, 154, 26)
TEAL = (23, 122, 116)
SKY = (140, 183, 219)
GRAY = (107, 114, 128)
LGRAY = (221, 216, 204)
WHITE = (255, 255, 255)
ORANGE = (219, 112, 38)
BROWN = (139, 94, 60)
LAND = (176, 196, 158)
MAPBG = (238, 232, 214)

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_BI = "/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def F(path, size):
    return ImageFont.truetype(path, int(size))


def wrap(draw, text, font, max_w):
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def center(draw, cx, y, text, font, fill):
    draw.text((cx - draw.textlength(text, font=font) / 2, y),
              text, font=font, fill=fill)


def fit_lines(draw, text, path, sizes, max_w, max_lines):
    """Largest size whose wrapped text fits max_lines; returns (font, lines)."""
    for size in sizes:
        font = F(path, size)
        lines = wrap(draw, text, font, max_w)
        if len(lines) <= max_lines:
            return font, lines, size
    font = F(path, sizes[-1])
    return font, wrap(draw, text, font, max_w)[:max_lines], sizes[-1]


def badge_right(draw, x_right, y, status):
    color = {"CONFIRMED": GREEN, "OFFICIAL": NAVY,
             "REPORTED": AMBER, "CLAIM": RED}[status]
    font = F(SANS_B, 10)
    w = draw.textlength(status, font=font) + 12
    draw.rounded_rectangle([x_right - w, y, x_right, y + 15],
                           radius=3, fill=color)
    draw.text((x_right - w + 6, y + 2), status, font=font, fill=WHITE)
    return w


def numcircle(draw, x, y, n, r=11):
    draw.ellipse([x, y, x + 2 * r, y + 2 * r], fill=NAVY,
                 outline=WHITE, width=1)
    font = F(SANS_B, 12 if n < 10 else 10)
    w = draw.textlength(str(n), font=font)
    draw.text((x + r - w / 2, y + r - 6), str(n), font=font, fill=WHITE)


def smoke(draw, cx, cy, s=1.0):
    for dx, dy, r in [(-10, 0, 9), (2, -6, 11), (13, -2, 8), (4, -13, 7)]:
        draw.ellipse([cx + (dx - r) * s, cy + (dy - r) * s,
                      cx + (dx + r) * s, cy + (dy + r) * s],
                     fill=(128, 133, 142))


def hero_scene(draw, box):
    """Snowy Kyiv skyline, half-mast flag, smoking mall roof."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(196, 214, 232))
    base = y1 - 14
    scale = (y1 - y0) / 93.0
    buildings = [(8, 34, 44), (48, 26, 64), (80, 38, 36), (124, 24, 68),
                 (154, 34, 48), (194, 28, 60), (228, 36, 40), (268, 24, 66)]
    for dx, bw, bh0 in buildings:
        bh = max(12, int(bh0 * scale))
        draw.rectangle([x0 + dx, base - bh, x0 + dx + bw, base],
                       fill=(30, 44, 70))
        draw.rectangle([x0 + dx, base - bh, x0 + dx + bw, base - bh + 4],
                       fill=WHITE)
        for wy in range(base - bh + 10, base - 8, 14):
            for wx in range(x0 + dx + 5, x0 + dx + bw - 5, 11):
                if (wx + wy) % 3:
                    draw.rectangle([wx, wy, wx + 4, wy + 5],
                                   fill=(255, 208, 110))
    draw.rectangle([x0, base, x1, y1], fill=WHITE)
    # mall block with smoking roof, right side
    mx0, mx1 = x0 + 196, x0 + 284
    draw.rectangle([mx0, base - 34, mx1, base], fill=(96, 78, 66))
    draw.rectangle([mx0 - 3, base - 40, mx1 + 3, base - 32], fill=(70, 56, 48))
    draw.rectangle([mx0 + 10, base - 24, mx0 + 34, base - 8], fill=(40, 34, 30))
    draw.rectangle([mx0 + 52, base - 24, mx0 + 76, base - 8], fill=(40, 34, 30))
    smoke(draw, mx0 + 44, max(y0 + 20, base - 52), s=0.9)
    # half-mast flag: blue over yellow, lowered on the pole
    px = x0 + 36
    draw.rectangle([px, y0 + 10, px + 3, base], fill=(60, 60, 66))
    draw.rectangle([px + 3, y0 + 30, px + 33, y0 + 40], fill=(36, 90, 170))
    draw.rectangle([px + 3, y0 + 40, px + 33, y0 + 50], fill=(240, 196, 40))
    draw.ellipse([px - 2, y0 + 6, px + 5, y0 + 13], fill=GOLD)
    # fixed snow dots
    for sx, sy in [(20, 18), (70, 10), (120, 22), (170, 12), (220, 20),
                   (262, 10), (96, 34), (240, 36), (150, 30)]:
        draw.ellipse([x0 + sx, y0 + sy, x0 + sx + 3, y0 + sy + 3], fill=WHITE)


TOLL = [("Kyiv, Dec 2", 9), ("Kyiv, Dec 3", 5), ("Kyiv, Fri eve", 2)]


def toll_bars(draw, x, y, w):
    draw.text((x, y), "KYIV DEAD BY DAY · 13 MOURNED FRIDAY",
              font=F(SANS_B, 12), fill=NAVY)
    y += 15
    label_w = 104
    bar_max = w - label_w - 26
    colors = [RED, ORANGE, NAVY]
    for i, (lab, val) in enumerate(TOLL):
        draw.text((x, y), lab, font=F(SANS_B, 10), fill=INK)
        bw = int(bar_max * val / 9)
        draw.rectangle([x + label_w, y + 1, x + label_w + bw, y + 9],
                       fill=colors[i])
        draw.text((x + label_w + bw + 4, y), str(val),
                  font=F(SANS_B, 10), fill=RED)
        y += 11
    draw.text((x, y + 1), "Dec 2-3: city prosecutor counts 14 dead, 88 hurt",
              font=F(SANS, 10), fill=GRAY)
    y += 12
    draw.text((x, y + 1), "Fri eve: 2 dead, 11+ hurt · officials via Reuters",
              font=F(SANS, 10), fill=GRAY)
    y += 12
    draw.text((x, y + 1), "UN: 33+ dead, 217 hurt, 3 cities, Dec 1-3",
              font=F(SANS_B, 10), fill=NAVY)
    return y + 12


def world_map(draw, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    draw.rectangle(box, fill=MAPBG)
    conts = [
        [(0.04, 0.22), (0.16, 0.12), (0.27, 0.16), (0.30, 0.30),
         (0.24, 0.42), (0.16, 0.40), (0.08, 0.34)],
        [(0.20, 0.50), (0.27, 0.48), (0.30, 0.62), (0.25, 0.82), (0.20, 0.70)],
        [(0.44, 0.20), (0.52, 0.14), (0.56, 0.24), (0.50, 0.32), (0.45, 0.30)],
        [(0.46, 0.36), (0.56, 0.34), (0.60, 0.50), (0.54, 0.72), (0.48, 0.60)],
        [(0.57, 0.16), (0.78, 0.12), (0.88, 0.22), (0.82, 0.38),
         (0.66, 0.40), (0.58, 0.30)],
        [(0.80, 0.58), (0.90, 0.56), (0.92, 0.68), (0.82, 0.70)],
    ]
    for c in conts:
        draw.polygon([(x0 + px * w, y0 + py * h) for px, py in c],
                     fill=LAND, outline=(140, 160, 125))
    # 1 Washington 2 Kyiv 3 Hormuz 4 Delhi 5 Melbourne 6 Seoul
    # 7 Maryland 8 Rome 9 Papua 10 Manila 11 Beijing 12 Sydney 13 Sarov
    pins = {1: (0.22, 0.32), 2: (0.53, 0.24), 3: (0.615, 0.375),
            4: (0.68, 0.42), 5: (0.855, 0.70), 6: (0.805, 0.325),
            7: (0.235, 0.345), 8: (0.50, 0.265), 9: (0.87, 0.50),
            10: (0.815, 0.45), 11: (0.79, 0.29), 12: (0.895, 0.66),
            13: (0.605, 0.20)}
    leaders = {7: (0.31, 0.47), 8: (0.43, 0.36), 5: (0.75, 0.78),
               13: (0.67, 0.09), 10: (0.86, 0.38)}
    for n in sorted(pins):
        px, py = pins[n]
        cx, cy = x0 + px * w, y0 + py * h
        if n in leaders:
            lx, ly = x0 + leaders[n][0] * w, y0 + leaders[n][1] * h
            draw.line([cx, cy, lx, ly], fill=RED, width=1)
            cx, cy = lx, ly
        r = 8
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED,
                     outline=WHITE, width=1)
        font = F(SANS_B, 9 if n < 10 else 8)
        tw = draw.textlength(str(n), font=font)
        draw.text((cx - tw / 2, cy - 5), str(n), font=font, fill=WHITE)


def scene(draw, box, kind):
    """One flat metaphor strip per card; big shapes, no text."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    sky = {"jobs": (232, 228, 214), "bank": (214, 226, 238),
           "hormuz": (250, 192, 112), "papua": (196, 220, 190),
           "train": (178, 205, 235), "stand": (230, 218, 196),
           "chip": (210, 218, 235), "scales": (224, 220, 232),
           "strike": (238, 226, 204), "heat": (252, 214, 150),
           "shield": (212, 228, 220), "factory": (222, 214, 206)}[kind]
    draw.rectangle(box, fill=sky)
    if kind == "seats":
        # hemicycle: three arcs of seats, one third teal
        cx, cy = x0 + w * 0.5, y0 + h * 0.92
        for row, rad in enumerate([30, 22, 14]):
            for i in range(13):
                ang = 3.14159 * (0.08 + 0.84 * i / 12)
                sx = cx + rad * 2.6 * (0.5 - i / 12) * 1.9
                sy = cy - rad * (0.35 + 0.55 * (1 - abs(i - 6) / 6))
                col = TEAL if i % 3 == 0 else NAVY
                if row == 2 and i % 3 == 1:
                    col = TEAL
                draw.rectangle([sx - 4, sy - 4, sx + 4, sy + 4], fill=col)
        draw.rectangle([x0 + w * 0.44, y0 + h * 0.62, x0 + w * 0.56,
                        y0 + h * 0.8], fill=BROWN)
    elif kind == "train":
        draw.rectangle([x0, y0 + h * 0.68, x1, y1], fill=(96, 120, 92))
        draw.line([x0 + 6, y0 + h * 0.78, x1 - 6, y0 + h * 0.78],
                  fill=(70, 70, 76), width=3)
        for i in range(9):
            tx = x0 + 12 + i * (w - 24) // 8
            draw.line([tx, y0 + h * 0.72, tx, y0 + h * 0.84],
                      fill=(70, 70, 76), width=2)
        draw.rectangle([x0 + w * 0.3, y0 + h * 0.34, x0 + w * 0.72,
                        y0 + h * 0.72], fill=(44, 54, 76))
        draw.polygon([(x0 + w * 0.72, y0 + h * 0.44), (x0 + w * 0.82, y0 + h * 0.72),
                      (x0 + w * 0.72, y0 + h * 0.72)], fill=(44, 54, 76))
        for i in range(4):
            draw.rectangle([x0 + w * (0.35 + i * 0.09), y0 + h * 0.44,
                            x0 + w * (0.40 + i * 0.09), y0 + h * 0.58],
                            fill=(255, 208, 110))
        draw.rectangle([x0 + w * 0.08, y0 + h * 0.2, x0 + w * 0.08 + 3,
                        y0 + h * 0.68], fill=WHITE)
        draw.rectangle([x0 + w * 0.08 + 3, y0 + h * 0.2, x0 + w * 0.2,
                        y0 + h * 0.4], fill=RED)
    elif kind == "hormuz":
        draw.rectangle([x0, y0 + h * 0.6, x1, y1], fill=(25, 80, 130))
        draw.polygon([(x0 + w * 0.08, y0 + h * 0.6), (x0 + w * 0.3, y0 + h * 0.28),
                      (x0 + w * 0.42, y0 + h * 0.6)], fill=(196, 168, 124))
        draw.polygon([(x0 + w * 0.72, y0 + h * 0.6), (x0 + w * 0.88, y0 + h * 0.34),
                      (x1 - 4, y0 + h * 0.6)], fill=(196, 168, 124))
        draw.rectangle([x0 + w * 0.42, y0 + h * 0.44, x0 + w * 0.68,
                        y0 + h * 0.6], fill=(45, 45, 55))
        draw.rectangle([x0 + w * 0.62, y0 + h * 0.28, x0 + w * 0.68,
                        y0 + h * 0.44], fill=(200, 60, 50))
        pts = [(x0 + w * 0.1, y0 + h * 0.18), (x0 + w * 0.3, y0 + h * 0.3),
               (x0 + w * 0.5, y0 + h * 0.38), (x0 + w * 0.72, y0 + h * 0.5)]
        draw.line(pts, fill=RED, width=3)
    elif kind == "tents":
        draw.rectangle([x0, y0 + h * 0.56, x1, y1], fill=(122, 102, 78))
        for i, tx in enumerate((0.1, 0.36, 0.62)):
            px = x0 + w * tx
            draw.polygon([(px, y0 + h * 0.62), (px + w * 0.11, y0 + h * 0.24),
                          (px + w * 0.22, y0 + h * 0.62)],
                         fill=(240, 235, 220) if i != 1 else (200, 215, 235))
        draw.ellipse([x0 + w * 0.8, y0 + h * 0.14, x0 + w * 0.94,
                      y0 + h * 0.56], fill=(70, 120, 160))
        for i in range(5):
            xx = x0 + 8 + i * w // 5
            draw.arc([xx, y0 + h * 0.72, xx + 32, y0 + h * 0.72 + 12],
                     180, 360, fill=WHITE, width=2)
    elif kind == "nepal":
        draw.polygon([(x0 + w * 0.06, y0 + h * 0.3), (x0 + w * 0.3, y0 + h * 0.14),
                      (x0 + w * 0.52, y0 + h * 0.3), (x0 + w * 0.44, y0 + h * 0.52),
                      (x0 + w * 0.16, y0 + h * 0.52)], fill=LAND,
                     outline=(120, 145, 110))
        draw.line([(x0 + w * 0.28, y0 + h * 0.2), (x0 + w * 0.24, y0 + h * 0.38),
                   (x0 + w * 0.32, y0 + h * 0.5)], fill=(40, 110, 170), width=3)
        draw.rectangle([x0 + w * 0.62, y0 + h * 0.16, x0 + w * 0.88,
                        y0 + h * 0.82], fill=WHITE, outline=NAVY, width=2)
        for i in range(3):
            ly = y0 + h * (0.3 + i * 0.14)
            draw.line([x0 + w * 0.67, ly, x0 + w * 0.83, ly], fill=GRAY, width=2)
        draw.ellipse([x0 + w * 0.74, y0 + h * 0.62, x0 + w * 0.82,
                      y0 + h * 0.78], outline=RED, width=2)
    elif kind == "chip":
        cx, cy = x0 + w * 0.42, y0 + h * 0.5
        draw.rectangle([cx - 26, cy - 13, cx + 26, cy + 13], fill=(36, 44, 64))
        draw.rectangle([cx - 12, cy - 6, cx + 12, cy + 6], fill=TEAL)
        for i in range(5):
            px = cx - 20 + i * 10
            draw.line([px, cy - 13, px, cy - 16], fill=(36, 44, 64), width=2)
            draw.line([px, cy + 13, px, cy + 16], fill=(36, 44, 64), width=2)
        draw.arc([x0 + w * 0.52, y0 + h * 0.06, x0 + w * 0.98, y0 + h * 0.8],
                 200, 330, fill=RED, width=3)
        draw.polygon([(x0 + w * 0.94, y0 + h * 0.3), (x0 + w * 0.99, y0 + h * 0.44),
                      (x0 + w * 0.9, y0 + h * 0.46)], fill=RED)
    elif kind == "bitcoin":
        cx, cy, r = x0 + w * 0.3, y0 + h * 0.52, 15
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(240, 180, 60),
                     outline=(180, 130, 30), width=2)
        draw.line([(cx - 4, cy - r), (cx + 2, cy - 4), (cx - 3, cy + 4),
                   (cx + 5, cy + r)], fill=(120, 80, 20), width=2)
        draw.rectangle([x0 + w * 0.52, y0 + h * 0.42, x0 + w * 0.64,
                        y0 + h * 0.78], fill=(90, 90, 98))
        draw.arc([x0 + w * 0.53, y0 + h * 0.14, x0 + w * 0.66, y0 + h * 0.5],
                 90, 300, fill=(90, 90, 98), width=3)
        pts = [(x0 + w * 0.7, y0 + h * 0.2), (x0 + w * 0.8, y0 + h * 0.4),
               (x0 + w * 0.9, y0 + h * 0.62)]
        draw.line(pts, fill=RED, width=3)
    elif kind == "pacific":
        draw.rectangle([x0, y0 + h * 0.3, x1, y1], fill=(250, 160, 90))
        draw.ellipse([x0 + w * 0.3, y0 + h * 0.36, x0 + w * 0.7,
                      y0 + h * 0.9], fill=(220, 80, 50))
        draw.ellipse([x0 + w * 0.42, y0 + h * 0.46, x0 + w * 0.6,
                      y0 + h * 0.76], fill=(190, 40, 36))
        draw.polygon([(x0 + w * 0.06, y0 + h * 0.36), (x0 + w * 0.2, y0 + h * 0.2),
                      (x0 + w * 0.26, y0 + h * 0.4)], fill=LAND)
        draw.polygon([(x0 + w * 0.78, y0 + h * 0.3), (x0 + w * 0.92, y0 + h * 0.22),
                      (x0 + w * 0.95, y0 + h * 0.44)], fill=LAND)
    elif kind == "chapel":
        cx = x0 + w * 0.3
        draw.rectangle([cx - 26, y0 + h * 0.34, cx + 26, y0 + h * 0.86],
                       fill=(226, 214, 192))
        draw.polygon([(cx - 30, y0 + h * 0.34), (cx, y0 + h * 0.14),
                      (cx + 30, y0 + h * 0.34)], fill=BROWN)
        draw.rectangle([cx - 2, y0 + h * 0.06, cx + 2, y0 + h * 0.2], fill=BROWN)
        draw.rectangle([cx - 7, y0 + h * 0.1, cx + 7, y0 + h * 0.13], fill=BROWN)
        draw.rectangle([x0 + w * 0.52, y0 + h * 0.18, x0 + w * 0.74,
                        y0 + h * 0.82], fill=WHITE, outline=NAVY, width=2)
        for i in range(3):
            ly = y0 + h * (0.32 + i * 0.14)
            draw.line([x0 + w * 0.57, ly, x0 + w * 0.69, ly], fill=GRAY, width=2)
        fx = x0 + w * 0.86
        draw.rectangle([fx - 3, y0 + h * 0.56, fx + 3, y0 + h * 0.84],
                       fill=(245, 240, 225))
        draw.polygon([(fx - 3, y0 + h * 0.56), (fx, y0 + h * 0.38),
                      (fx + 3, y0 + h * 0.56)], fill=(255, 195, 70))
    elif kind == "wealth":
        base = y0 + h * 0.86
        for i, bh in enumerate([8, 13, 19, 25]):
            bx = x0 + w * (0.12 + i * 0.16)
            draw.rectangle([bx, base - bh, bx + w * 0.11, base],
                           fill=[TEAL, TEAL, NAVY, RED][i])
        rx, ry = x0 + w * 0.82, y0 + h * 0.3
        draw.polygon([(rx, ry - 12), (rx + 7, ry + 6), (rx - 7, ry + 6)],
                     fill=RED)
        draw.polygon([(rx - 4, ry + 6), (rx, ry + 14), (rx + 4, ry + 6)],
                     fill=ORANGE)
        draw.line([x0 + w * 0.1, base, x0 + w * 0.92, base], fill=NAVY, width=2)
    elif kind == "guesthouse":
        draw.rectangle([x0 + w * 0.18, y0 + h * 0.4, x0 + w * 0.74,
                        y0 + h * 0.86], fill=(232, 224, 208))
        draw.polygon([(x0 + w * 0.14, y0 + h * 0.4), (x0 + w * 0.46, y0 + h * 0.2),
                      (x0 + w * 0.78, y0 + h * 0.4)], fill=BROWN)
        draw.polygon([(x0 + w * 0.44, y0 + h * 0.26), (x0 + w * 0.56, y0 + h * 0.32),
                      (x0 + w * 0.48, y0 + h * 0.38)], fill=(40, 34, 30))
        for wx in (0.26, 0.58):
            draw.rectangle([x0 + w * wx, y0 + h * 0.54, x0 + w * wx + 14,
                            y0 + h * 0.72], fill=(70, 90, 120))
        for i, dx in enumerate([0.3, 0.46, 0.62]):
            draw.polygon([(x0 + w * dx, y0 + h * 0.9), (x0 + w * dx + 10,
                           y0 + h * 0.82), (x0 + w * dx + 18, y0 + h * 0.9)],
                         fill=(120, 110, 100))
    elif kind == "flood":
        draw.rectangle([x0, y0 + h * 0.52, x1, y1], fill=(40, 110, 170))
        draw.rectangle([x0 + w * 0.1, y0 + h * 0.3, x0 + w * 0.4,
                        y0 + h * 0.52], fill=(90, 90, 98))
        draw.rectangle([x0 + w * 0.16, y0 + h * 0.16, x0 + w * 0.34,
                        y0 + h * 0.3], fill=(70, 70, 78))
        for i in range(3):
            bx = x0 + w * (0.56 + i * 0.13)
            draw.rectangle([bx, y0 + h * 0.22, bx + 4, y0 + h * 0.52],
                           fill=(230, 230, 235))
        draw.rectangle([x0 + w * 0.54, y0 + h * 0.16, x0 + w * 0.94,
                        y0 + h * 0.24], fill=RED)
        for i in range(5):
            xx = x0 + 8 + i * w // 5
            draw.arc([xx, y0 + h * 0.66, xx + 32, y0 + h * 0.66 + 12],
                     180, 360, fill=WHITE, width=2)
    elif kind == "jobs":
        base = y0 + h * 0.86
        for i, bh in enumerate([26, 21, 15, 8]):
            bx = x0 + w * (0.1 + i * 0.17)
            draw.rectangle([bx, base - bh, bx + w * 0.11, base],
                           fill=[TEAL, TEAL, GOLD, RED][i])
        draw.line([x0 + w * 0.08, base, x0 + w * 0.72, base], fill=NAVY, width=2)
        draw.line([(x0 + w * 0.12, y0 + h * 0.2), (x0 + w * 0.3, y0 + h * 0.34),
                   (x0 + w * 0.5, y0 + h * 0.52), (x0 + w * 0.66, y0 + h * 0.66)],
                  fill=RED, width=3)
        bx = x0 + w * 0.8
        draw.rectangle([bx - 12, y0 + h * 0.42, bx + 12, y0 + h * 0.74],
                       fill=BROWN)
        draw.rectangle([bx - 5, y0 + h * 0.34, bx + 5, y0 + h * 0.42],
                       outline=BROWN, width=2)
    elif kind == "bank":
        base = y0 + h * 0.88
        draw.polygon([(x0 + w * 0.12, y0 + h * 0.3), (x0 + w * 0.34, y0 + h * 0.14),
                      (x0 + w * 0.56, y0 + h * 0.3)], fill=NAVY)
        for i in range(4):
            cx = x0 + w * (0.16 + i * 0.1)
            draw.rectangle([cx, y0 + h * 0.32, cx + 6, base], fill=(230, 230, 235))
        draw.rectangle([x0 + w * 0.1, base, x0 + w * 0.58, base + 3], fill=NAVY)
        draw.line([(x0 + w * 0.64, y0 + h * 0.72), (x0 + w * 0.78, y0 + h * 0.5),
                   (x0 + w * 0.92, y0 + h * 0.26)], fill=RED, width=3)
        draw.polygon([(x0 + w * 0.92, y0 + h * 0.14), (x0 + w * 0.98, y0 + h * 0.3),
                      (x0 + w * 0.86, y0 + h * 0.3)], fill=RED)
    elif kind == "papua":
        draw.polygon([(x0, y0 + h * 0.7), (x0 + w * 0.3, y0 + h * 0.34),
                      (x0 + w * 0.55, y0 + h * 0.7)], fill=(90, 140, 90))
        draw.polygon([(x0 + w * 0.4, y0 + h * 0.7), (x0 + w * 0.68, y0 + h * 0.42),
                      (x1, y0 + h * 0.7)], fill=(110, 160, 105))
        draw.rectangle([x0, y0 + h * 0.7, x1, y1], fill=(150, 124, 90))
        for hx in (0.16, 0.44, 0.7):
            px = x0 + w * hx
            draw.rectangle([px, y0 + h * 0.62, px + 22, y0 + h * 0.84],
                           fill=(232, 220, 196))
            draw.polygon([(px - 3, y0 + h * 0.62), (px + 11, y0 + h * 0.5),
                          (px + 25, y0 + h * 0.62)], fill=BROWN)
        smoke(draw, x0 + w * 0.55, y0 + h * 0.4, s=0.8)
        draw.polygon([(x0 + w * 0.8, y0 + h * 0.5), (x0 + w * 0.84, y0 + h * 0.66),
                      (x0 + w * 0.88, y0 + h * 0.5), (x0 + w * 0.84, y0 + h * 0.58)],
                     fill=ORANGE)
    elif kind == "stand":
        draw.rectangle([x0 + w * 0.3, y0 + h * 0.52, x0 + w * 0.7, y0 + h * 0.88],
                       fill=BROWN)
        draw.rectangle([x0 + w * 0.26, y0 + h * 0.46, x0 + w * 0.74, y0 + h * 0.54],
                       fill=(110, 74, 48))
        draw.ellipse([x0 + w * 0.45, y0 + h * 0.2, x0 + w * 0.55, y0 + h * 0.36],
                     fill=(70, 60, 90))
        draw.polygon([(x0 + w * 0.4, y0 + h * 0.46), (x0 + w * 0.6, y0 + h * 0.46),
                      (x0 + w * 0.54, y0 + h * 0.34), (x0 + w * 0.46, y0 + h * 0.34)],
                     fill=(70, 60, 90))
        draw.line([(x0 + w * 0.58, y0 + h * 0.4), (x0 + w * 0.68, y0 + h * 0.24)],
                  fill=(70, 60, 90), width=4)
        draw.line([(x0 + w * 0.44, y0 + h * 0.44), (x0 + w * 0.36, y0 + h * 0.36)],
                  fill=(50, 50, 56), width=2)
        draw.ellipse([x0 + w * 0.33, y0 + h * 0.3, x0 + w * 0.39, y0 + h * 0.4],
                     fill=(50, 50, 56))
        draw.rectangle([x0 + w * 0.1, y0 + h * 0.62, x0 + w * 0.2, y0 + h * 0.86],
                       fill=WHITE, outline=NAVY, width=2)
        draw.line([x0 + w * 0.13, y0 + h * 0.7, x0 + w * 0.17, y0 + h * 0.7],
                  fill=GRAY, width=2)
        draw.line([x0 + w * 0.13, y0 + h * 0.76, x0 + w * 0.17, y0 + h * 0.76],
                  fill=GRAY, width=2)
    elif kind == "scales":
        cx = x0 + w * 0.42
        draw.rectangle([cx - 2, y0 + h * 0.18, cx + 2, y0 + h * 0.8], fill=NAVY)
        draw.line([cx - 34, y0 + h * 0.26, cx + 34, y0 + h * 0.34], fill=NAVY,
                  width=3)
        for sx, sy in [(cx - 34, y0 + h * 0.26), (cx + 34, y0 + h * 0.34)]:
            draw.line([sx, sy, sx - 9, sy + 12], fill=NAVY, width=1)
            draw.line([sx, sy, sx + 9, sy + 12], fill=NAVY, width=1)
            draw.arc([sx - 11, sy + 8, sx + 11, sy + 22], 0, 180, fill=GOLD,
                     width=3)
        draw.rectangle([cx - 14, y0 + h * 0.8, cx + 14, y0 + h * 0.86], fill=NAVY)
        gx = x0 + w * 0.78
        draw.rectangle([gx - 10, y0 + h * 0.3, gx + 10, y0 + h * 0.42], fill=BROWN)
        draw.line([(gx, y0 + h * 0.42), (gx + 12, y0 + h * 0.68)], fill=BROWN,
                  width=4)
        draw.rectangle([gx - 14, y0 + h * 0.74, gx + 22, y0 + h * 0.8], fill=BROWN)
    elif kind == "strike":
        draw.rectangle([x0, y0 + h * 0.72, x1, y1], fill=(150, 140, 120))
        draw.line([x0 + 6, y0 + h * 0.8, x1 - 6, y0 + h * 0.8],
                  fill=(70, 70, 76), width=3)
        for i in range(9):
            tx = x0 + 12 + i * (w - 24) // 8
            draw.line([tx, y0 + h * 0.75, tx, y0 + h * 0.85],
                      fill=(70, 70, 76), width=2)
        draw.rectangle([x0 + w * 0.06, y0 + h * 0.3, x0 + w * 0.06 + 3,
                        y0 + h * 0.72], fill=(70, 70, 76))
        draw.rectangle([x0 + w * 0.06 + 3, y0 + h * 0.3, x0 + w * 0.34,
                        y0 + h * 0.5], fill=RED)
        draw.rectangle([x0 + w * 0.62, y0 + h * 0.42, x0 + w * 0.86,
                        y0 + h * 0.72], fill=(44, 54, 76))
        draw.rectangle([x0 + w * 0.66, y0 + h * 0.5, x0 + w * 0.82,
                        y0 + h * 0.6], fill=(255, 208, 110))
        draw.line([(x0 + w * 0.6, y0 + h * 0.4), (x0 + w * 0.88, y0 + h * 0.74)],
                  fill=RED, width=3)
        draw.line([(x0 + w * 0.88, y0 + h * 0.4), (x0 + w * 0.6, y0 + h * 0.74)],
                  fill=RED, width=3)
    elif kind == "heat":
        sx, sy = x0 + w * 0.78, y0 + h * 0.3
        draw.ellipse([sx - 13, sy - 13, sx + 13, sy + 13], fill=(245, 170, 40))
        for dx, dy in [(0, -20), (14, -14), (20, 0), (14, 14), (0, 20),
                       (-14, 14), (-20, 0), (-14, -14)]:
            draw.line([(sx + dx * 0.75, sy + dy * 0.75), (sx + dx, sy + dy)],
                      fill=(245, 170, 40), width=2)
        tx = x0 + w * 0.3
        draw.rectangle([tx - 5, y0 + h * 0.14, tx + 5, y0 + h * 0.68],
                       fill=WHITE, outline=NAVY, width=2)
        draw.rectangle([tx - 3, y0 + h * 0.24, tx + 3, y0 + h * 0.68], fill=RED)
        draw.ellipse([tx - 10, y0 + h * 0.62, tx + 10, y0 + h * 0.86], fill=RED)
        for i in range(3):
            ty = y0 + h * (0.24 + i * 0.14)
            draw.line([tx + 6, ty, tx + 13, ty], fill=NAVY, width=2)
        draw.rectangle([x0, y0 + h * 0.88, x1, y1], fill=(230, 180, 110))
    elif kind == "shield":
        cx = x0 + w * 0.34
        draw.polygon([(cx, y0 + h * 0.14), (cx + 22, y0 + h * 0.24),
                      (cx + 22, y0 + h * 0.52), (cx, y0 + h * 0.84),
                      (cx - 22, y0 + h * 0.52), (cx - 22, y0 + h * 0.24)],
                     fill=TEAL, outline=NAVY, width=2)
        draw.line([(cx - 10, y0 + h * 0.46), (cx - 3, y0 + h * 0.56),
                   (cx + 12, y0 + h * 0.34)], fill=WHITE, width=3)
        draw.line([(cx - 16, y0 + h * 0.2), (cx + 14, y0 + h * 0.7)], fill=RED,
                  width=3)
        rx = x0 + w * 0.74
        draw.rectangle([rx - 20, y0 + h * 0.34, rx + 20, y0 + h * 0.7], fill=NAVY)
        draw.rectangle([rx - 16, y0 + h * 0.42, rx + 16, y0 + h * 0.5],
                       fill=(255, 208, 110))
        draw.rectangle([rx - 16, y0 + h * 0.56, rx + 4, y0 + h * 0.62],
                       fill=WHITE)
        draw.arc([rx - 9, y0 + h * 0.16, rx + 9, y0 + h * 0.38], 180, 360,
                 fill=NAVY, width=3)
    elif kind == "factory":
        base = y0 + h * 0.86
        draw.rectangle([x0 + w * 0.14, y0 + h * 0.5, x0 + w * 0.62, base],
                       fill=(120, 116, 120))
        draw.rectangle([x0 + w * 0.2, y0 + h * 0.26, x0 + w * 0.3, y0 + h * 0.5],
                       fill=(100, 96, 100))
        draw.rectangle([x0 + w * 0.42, y0 + h * 0.34, x0 + w * 0.5, y0 + h * 0.5],
                       fill=(100, 96, 100))
        smoke(draw, x0 + w * 0.25, y0 + h * 0.18, s=0.8)
        for wx in (0.2, 0.34, 0.48):
            draw.rectangle([x0 + w * wx, y0 + h * 0.6, x0 + w * wx + 10,
                            y0 + h * 0.72], fill=(255, 208, 110))
        cx, cy, r = x0 + w * 0.8, y0 + h * 0.52, 15
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(230, 190, 40),
                     width=3)
        draw.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(230, 190, 40))
        for ang in (90, 210, 330):
            import math
            ex = cx + 11 * math.cos(math.radians(ang))
            ey = cy - 11 * math.sin(math.radians(ang))
            draw.ellipse([ex - 4, ey - 4, ex + 4, ey + 4], fill=(230, 190, 40))
        draw.line([(cx - r, cy + r), (cx + r, cy - r)], fill=RED, width=3)


# (n, status, scene, kicker, headline, detail, source_line)
CARDS = [
    (2, "OFFICIAL", "jobs", "NORTH AMERICA · ECONOMY",
     "US loses 6,000 jobs as hiring stalls",
     "Forecast +86,000; jobless rate 4.0%. 178,000 left workforce; Sep-Oct cut 78,000.",
     "4 Dec 13:30 UTC · BLS · Reuters"),
    (3, "OFFICIAL", "bank", "SOUTH ASIA · ECONOMY",
     "India surprises with a half-point rate hike",
     "Repo rate 6.00%, vote 5-1; inflation above 6% ceiling. FY27 growth seen 7.5%.",
     "4 Dec 04:30 UTC · RBI · Reuters"),
    (4, "CLAIM", "hormuz", "GULF · ENERGY",
     "Iran says three more tankers hit sea mines",
     "No ships named; Reuters cannot verify. Brent settles $91.63, down $1.31.",
     "4 Dec · IRGC via Reuters"),
    (5, "REPORTED", "papua", "OCEANIA · UNREST",
     "Papua riots kill 62, police say",
     "69 hurt, 11,111 displaced since Dec 1; Wamena 39 dead. Toll not verified.",
     "4 Dec · Reuters · police"),
    (6, "CONFIRMED", "train", "EAST ASIA · DIPLOMACY",
     "Kim returns home, hails China ties reaching new stage",
     "First state visit in over four decades; no deal announced. Home at dawn Fri 4 Dec.",
     "4 Dec · Reuters · KCNA"),
    (7, "CONFIRMED", "stand", "SOUTHEAST ASIA · POLITICS",
     "Duterte testifies eight hours at her own trial",
     "Defence rests; verdict could come Dec 17. P817.87M alleged; she cites P86.67M.",
     "4 Dec · Reuters · UNTV"),
    (8, "CONFIRMED", "chip", "NORTH AMERICA · MARKETS",
     "AI stocks drag Nasdaq down 2.4%",
     "Nvidia -7.81% to $138.81; late 10-Q cites material weaknesses. Bitcoin under $50k.",
     "4 Dec close · AP · WSJ"),
    (9, "CONFIRMED", "scales", "NORTH AMERICA · JUSTICE",
     "Bolton gets six months in prison",
     "$2.25M fine, pension forfeit; surrenders Feb 8, 2027. Prosecutors sought 5 years.",
     "4 Dec · CNN · USA TODAY"),
    (10, "CONFIRMED", "strike", "SOUTH EUROPE · LABOUR",
     "24-hour general strike stops Italy's trains",
     "Trains halted to 21:00, flights all day. Rallies in 11 cities over living costs.",
     "4 Dec · unions · ANSA"),
    (11, "CONFIRMED", "heat", "OCEANIA · WEATHER",
     "Sydney swelters past 41C under total fire ban",
     "Western suburbs 40-41.7C; CBD near 40C. First heatwave of the summer.",
     "4 Dec · Reuters · AFP"),
    (12, "OFFICIAL", "shield", "OCEANIA · BUSINESS",
     "Woolworths hit by 14M-record breach, court loss",
     "Database held 14M records; affected count still assessed. Prices ruled misleading.",
     "4 Dec · Woolworths ASX · ACCC"),
    (13, "OFFICIAL", "factory", "EAST EUROPE · SECURITY",
     "Blast kills five at Russia's nuclear centre",
     "Gunpowder charge self-detonated Thu night, officials said Fri. No radiation leaked.",
     "4 Dec · Rosatom · AP"),
]

ALSO = [
    (14, "Mercosur: Lula warns 'red line' as Milei takes chair", "Reuters"),
    (15, "Kospi sinks 5.01%; Nikkei below 60,000", "AP"),
    (16, "Paris: 40 nations vow shadow-fleet clampdown", "AP"),
    (17, "Saudis down Houthi missile, second night running", "SPA"),
    (18, "Gonzalez lands in Caracas after 27 months exile", "AP"),
    (19, "Gaza storm damages 71 schools, 534 classroom tents", "Anadolu"),
    (20, "Hong Kong: life terms for Abby Choi murder trio", "Reuters"),
    (21, "Chess Game 9 drawn; Sindarov leads Gukesh 5.5-3.5", "FIDE"),
    (22, "SpaceX CHORUS lifts off 12:55 UTC; spy launch scrubbed", "SpaceX"),
    (23, "F1 Abu Dhabi: Norris tops FP2, Verstappen FP1", "FIA"),
    (24, "Trump on Epstein bill: 'not sent to me yet'", "Reuters"),
    (25, "Nepal hands over first 13 DNA matches; 3,915 dead", "AFP"),
    (26, "Gambia vote eve: Barrow seeks third term Saturday", "Xinhua"),
    (27, "DR Congo Ebola toll: 12,550 cases, 6,209 deaths to Dec 2", "WHO"),
    (28, "Ukraine drones hit Nizhnekamsk zone; mayor confirms", "Kyiv Indep."),
    (29, "NZ recounts begin; coalition 65 of 130, one short", "RNZ"),
    (30, "Singapore-Malaysia leaders open Ipoh retreat", "PMO Singapore"),
    (31, "Yen beyond 160 after Katayama-Bessent call", "Reuters"),
    (32, "Hanukkah first candle lit at sundown", "Hebcal"),
    (33, "Canada adds 23,900 jobs; jobless rate 6.4%", "StatsCan"),
    (34, "Chiefs beat Rams 17-10 on Thursday night", "AP"),
    (35, "TSMC adds $100B; Arizona commitment $365B", "Reuters"),
    (36, "SK Hynix scraps $45B New York chip factory", "Reuters"),
    (37, "Pennsylvania measles hits 1,804; NY reports death", "Reuters"),
]

DATE_CHECK = ("Left out, not 4 Dec: India quota vote 3 Dec · "
              "Huang Senate hearing 3 Dec · Bitcoin plunge 3 Dec · "
              "WMO El Nino update 3 Dec · Vatican report 3 Dec · "
              "UBS billionaires 3 Dec · Obolon mall strike 3 Dec "
              "(mourned Fri) · Mauritania boat sank 1-2 Dec · "
              "Buffett death 1 Dec. Sarov blast Thu night, "
              "announced Fri; Gonzalez landed 01:16 UTC Fri.")


COND_B = "/usr/share/fonts/truetype/noto/NotoSans-ExtraCondensedBold.ttf"


def cond_font(size):
    try:
        return ImageFont.truetype(COND_B, int(size))
    except OSError:
        return F(SANS_B, int(size * 0.72))


def build():
    img = Image.new("RGB", (1024, 1024), CREAM)
    d = ImageDraw.Draw(img)
    # masthead strip
    d.rectangle([0, 0, 1024, 26], fill=NAVY)
    d.text((10, 5), "THE WORLD IN ONE DAY", font=F(SANS_B, 13), fill=WHITE)
    claim = "37 DATED STORIES · 6 CONTINENTS · TIMES UTC"
    d.text((1014 - d.textlength(claim, font=F(SANS_B, 12)), 6), claim,
           font=F(SANS_B, 12), fill=WHITE)
    center(d, 512, 28, "Friday 4 December 2026", F(SERIF_B, 52), NAVY)
    sub = "U.S. sheds 6,000 jobs · Kyiv mourns 13 · Iran claims mine hits · Bolton gets 6 months"
    center(d, 512, 80, sub, F(SERIF_BI, 16.5), RED)
    # numbers tiles
    tiles = [("-6,000", "U.S. Nov payrolls"), ("13", "Kyiv dead mourned"),
             ("6.00%", "India repo, +0.50 pt"), ("-5.01%", "Kospi, AI selloff"),
             ("41.7°C", "Sydney west peak"), ("6 mos", "Bolton prison term")]
    d.rectangle([8, 100, 118, 148], fill=NAVY)
    d.text((14, 106), "FRIDAY", font=F(SANS_B, 13), fill=GOLD)
    d.text((14, 122), "IN NUMBERS", font=F(SANS_B, 13), fill=GOLD)
    tx = 122
    for big, lab in tiles:
        d.rectangle([tx, 100, tx + 146, 148], fill=WHITE, outline=LGRAY, width=1)
        d.text((tx + 8, 104), big, font=F(SANS_B, 24), fill=RED)
        d.text((tx + 8, 133), lab, font=F(SANS, 10.5), fill=INK)
        tx += 150
    # Friday timeline in UTC
    d.rectangle([8, 152, 1016, 172], fill=NAVY)
    d.text((14, 156), "FRIDAY IN UTC", font=F(SANS_B, 11), fill=GOLD)
    events = ["01:16 Gonzalez lands", "04:30 RBI to 6%",
              "06:30 Kospi -5.01%", "12:55 CHORUS liftoff",
              "13:30 US jobs -6,000", "14:00 Chess Game 9",
              "18:24 Kyiv ballistic alert"]
    for size in (11, 10.5, 10, 9.5):
        font = F(SANS_B, size)
        total = sum(d.textlength(e, font=font) for e in events) + 12 * 6
        if 140 + total <= 1010:
            break
    x = 140
    for ev in events:
        d.text((x, 157), ev, font=font, fill=WHITE)
        x += d.textlength(ev, font=font) + 12
    # three heroes
    heroes = [
        (1, "OFFICIAL", "jobs", "UNITED STATES · ECONOMY",
         "U.S. unexpectedly sheds 6,000 jobs",
         "Payrolls -6,000 vs +86,000 forecast; jobless 4.0%; Sep-Oct cut 78,000.",
         "Last major jobs data before the Fed's Dec 9 rate decision.",
         "BLS · Reuters"),
        (2, "CONFIRMED", "kyiv", "UKRAINE · WAR",
         "Kyiv holds day of mourning for 13 killed",
         "Flags half-mast. Dead by day: Dec 2: 9, Dec 3: 5, Fri eve: 2.",
         "UN counts 33+ dead, 217 hurt in three cities Dec 1-3.",
         "Kyiv officials · Reuters · UN"),
        (3, "CLAIM", "hormuz", "IRAN · STRAIT OF HORMUZ",
         "Iran says 3 tankers hit sea mines",
         "IRGC claim, unverified; no ship named. Brent settles $91.63.",
         "About a fifth of the world's oil passed through this strait.",
         "IRGC via Reuters"),
    ]
    for i, (n, status, kind, kicker, head, detail, why, src) in enumerate(heroes):
        hx = 8 + i * 340
        hy, hw, hh = 176, 332, 186
        d.rectangle([hx, hy, hx + hw, hy + hh], fill=WHITE, outline=NAVY, width=2)
        if kind == "kyiv":
            hero_scene(d, (hx + 1, hy + 1, hx + hw - 1, hy + 62))
        else:
            scene(d, (hx + 1, hy + 1, hx + hw - 1, hy + 62), kind)
        if kind == "jobs":
            d.text((hx + hw - 118, hy + 12), "-6,000", font=F(SANS_B, 28), fill=RED)
        numcircle(d, hx + 6, hy + 6, n, r=12)
        badge_right(d, hx + hw - 6, hy + 6, status)
        d.text((hx + 10, hy + 66), kicker, font=F(SANS_B, 11), fill=RED)
        font, lines, size = fit_lines(d, head, SANS_B, (23, 22, 21, 20), hw - 20, 2)
        y = hy + 80
        for ln in lines:
            d.text((hx + 10, y), ln, font=font, fill=INK)
            y += size + 1
        y += 2
        for ln in wrap(d, detail, F(SANS, 11.5), hw - 20)[:2]:
            d.text((hx + 10, y), ln, font=F(SANS, 11.5), fill=INK)
            y += 13
        d.rectangle([hx + 10, hy + hh - 42, hx + hw - 10, hy + hh - 20],
                    fill=(252, 240, 238))
        d.rectangle([hx + 10, hy + hh - 42, hx + 13, hy + hh - 20], fill=RED)
        wl = wrap(d, "WHY IT MATTERS  " + why, F(SANS, 10.5), hw - 28)[:2]
        wy = hy + hh - 40
        for ln in wl:
            d.text((hx + 18, wy), ln, font=F(SANS, 10.5), fill=INK)
            wy += 11
        d.text((hx + 10, hy + hh - 15), src, font=F(SANS_B, 10.5), fill=GRAY)
    # ten cards
    cards = [
        (4, "OFFICIAL", "bank", "INDIA · ECONOMY",
         "India raises key rate half a point to 6%",
         "Repo 6.00%, vote 5-1; inflation above 6% ceiling.",
         "Loans cost more for 1.4bn people; growth outlook 7.5%.",
         "RBI · Reuters"),
        (5, "OFFICIAL", "shield", "AUSTRALIA · CYBER",
         "Woolworths database of 14M records hacked",
         "Names, birthdates, contacts exposed; no card data taken.",
         "Affected count still assessed; prices also ruled misleading.",
         "Woolworths ASX · ACCC"),
        (6, "CONFIRMED", "chip", "MARKETS · AI SELLOFF",
         "AI selloff hits Seoul and Wall Street",
         "Kospi -5.01%, Nasdaq -2.4%; Nvidia $138.81, -7.81%.",
         "OpenAI revenue miss and Nvidia's late 10-Q spook investors.",
         "AP · WSJ"),
        (7, "CONFIRMED", "scales", "UNITED STATES · JUSTICE",
         "Bolton sentenced to 6 months in prison",
         "$2.25M fine, pension forfeit; surrenders Feb 2027.",
         "Prosecutors sought 5 years for mishandling classified notes.",
         "CNN · USA TODAY"),
        (8, "CONFIRMED", "strike", "ITALY · LABOUR",
         "24-hour strike disrupts trains and flights",
         "Grassroots unions walk out; rallies in 11 cities.",
         "Unions test the government over living costs.",
         "unions · ANSA"),
        (9, "REPORTED", "papua", "INDONESIA · UNREST",
         "Papua unrest death toll rises to 62",
         "Police: 69 hurt, 11,111 displaced since Dec 1.",
         "Wamena accounts for 39 dead; toll not verified.",
         "Reuters · police"),
        (10, "CONFIRMED", "stand", "PHILIPPINES · POLITICS",
         "VP Sara Duterte takes the stand",
         "Testifies 8 hours on Day 49; defence rests.",
         "Verdict could come Dec 17; needs 14 of 20 judges.",
         "Reuters · UNTV"),
        (11, "CONFIRMED", "train", "NORTH KOREA · CHINA",
         "Kim back home by train at dawn",
         "First state visit to China in over four decades.",
         "Closer Beijing-Pyongyang axis; no deal announced.",
         "KCNA · Reuters"),
        (12, "CONFIRMED", "heat", "AUSTRALIA · WEATHER",
         "Sydney heat breaks December records",
         "Western suburbs 40-41.7°C; total fire bans in force.",
         "First heatwave of summer opens fire season early.",
         "Reuters · AFP"),
        (13, "OFFICIAL", "factory", "RUSSIA · SECURITY",
         "Blast kills five at nuclear centre",
         "Gunpowder charge self-detonated Thu night.",
         "Officials said Fri: no radiation leaked.",
         "Rosatom · AP"),
    ]
    cols_x = [8, 212, 416, 620, 824]
    rows_y = [368, 546]
    cw, chh = 192, 172
    for i, (n, status, kind, kicker, head, detail, why, src) in enumerate(cards):
        cx = cols_x[i % 5]
        cy = rows_y[i // 5]
        d.rectangle([cx, cy, cx + cw, cy + chh], fill=WHITE, outline=NAVY, width=1)
        scene(d, (cx + 1, cy + 1, cx + cw - 1, cy + 50), kind)
        numcircle(d, cx + 5, cy + 5, n, r=11)
        badge_right(d, cx + cw - 5, cy + 5, status)
        d.text((cx + 7, cy + 53), kicker, font=F(SANS_B, 9.5), fill=RED)
        y = cy + 65
        size = 19
        while size > 15:
            lines = wrap(d, head, cond_font(size), cw - 14)
            if len(lines) <= 2:
                break
            size -= 1
        for ln in wrap(d, head, cond_font(size), cw - 14)[:2]:
            d.text((cx + 7, y), ln, font=cond_font(size), fill=INK)
            y += size + 1
        y += 2
        for ln in wrap(d, detail, F(SANS, 10), cw - 14)[:2]:
            d.text((cx + 7, y), ln, font=F(SANS, 10), fill=INK)
            y += 11
        d.text((cx + 7, cy + chh - 42), "WHY IT MATTERS", font=F(SANS_B, 9), fill=NAVY)
        wy = cy + chh - 31
        for ln in wrap(d, why, F(SANS, 10), cw - 14)[:2]:
            d.text((cx + 7, wy), ln, font=F(SANS, 10), fill=INK)
            wy += 11
        d.text((cx + 7, cy + chh - 13), src, font=F(SANS, 9.5), fill=GRAY)
    # bottom: map + also briefs
    by = 724
    d.rectangle([8, by, 308, by + 222], fill=WHITE, outline=NAVY, width=2)
    d.text((16, by + 6), "WHERE IT HAPPENED · PINS 1-13", font=F(SANS_B, 12), fill=NAVY)
    world_map(d, (16, by + 26, 300, by + 162))
    legend = ["1 Washington  2 Kyiv  3 Hormuz  4 Delhi",
              "5 Melbourne  6 Seoul  7 Maryland  8 Rome",
              "9 Papua  10 Manila  11 Beijing  12 Sydney  13 Sarov"]
    ly = by + 168
    for ln in legend:
        d.text((16, ly), ln, font=F(SANS_B, 10.5), fill=INK)
        ly += 12
    d.text((16, ly + 2), "13 mapped stories · 6 continents", font=F(SANS, 10), fill=GRAY)
    d.rectangle([316, by, 1016, by + 222], fill=WHITE, outline=NAVY, width=2)
    d.text((326, by + 6), "ALSO ON FRIDAY 4 DECEMBER · 24 MORE VERIFIED STORIES",
           font=F(SANS_B, 13), fill=NAVY)
    briefs = [
        ("CANADA", "Adds 23,900 jobs; jobless 6.4%", "StatsCan"),
        ("BRAZIL", "Mercosur: Lula warns 'red line' at summit", "Reuters"),
        ("PARIS", "40 nations agree to tighten curbs on shadow fleet", "AP"),
        ("SAUDI", "Air defences down Houthi missile, second night", "SPA"),
        ("VENEZUELA", "Gonzalez lands in Caracas after 27 months exile", "AP"),
        ("GAZA", "Storm damages 71 schools, 534 tents", "Anadolu"),
        ("HONG KONG", "Life terms for Abby Choi murder trio", "Reuters"),
        ("CHESS", "Game 9 drawn; Sindarov leads Gukesh 5.5-3.5", "FIDE"),
        ("SPACE", "CHORUS up 12:55 UTC; spy launch scrubbed", "SpaceX"),
        ("F1", "Norris tops Abu Dhabi FP2 in 1:25.178", "FIA"),
        ("EPSTEIN", "Trump: bill 'has not been sent to me yet'", "Reuters"),
        ("NEPAL", "13 DNA matches handed over; 3,915 dead", "AFP"),
        ("GAMBIA", "Vote eve: Barrow seeks third term Saturday", "Xinhua"),
        ("CONGO", "Ebola toll 12,550 cases, 6,209 deaths to Dec 2", "WHO"),
        ("U.S. CHIPS", "TSMC adds $100B; Arizona commitment $365B", "Reuters"),
        ("NZ", "Recounts begin; coalition 65/130, one short", "RNZ"),
        ("UKRAINE", "Drones hit Nizhnekamsk zone; mayor confirms", "Kyiv Indep."),
        ("UKRAINE", "Power grid hit 40+ times; Dnipro cuts power", "Shmyhal"),
        ("INDIA", "Women's quota sent to states; no ratification yet", "Rijiju"),
        ("YEN", "Beyond 160 after Katayama-Bessent call", "Reuters"),
        ("SINGAPORE", "Malaysia leaders open Ipoh retreat", "PMO"),
        ("SK HYNIX", "Scraps $45B New York chip factory plan", "Reuters"),
        ("MEASLES", "Pennsylvania hits 1,804; NY reports death", "Reuters"),
        ("HANUKKAH", "First candle lit at sundown Friday", "Hebcal"),
    ]
    col_x = [326, 676]
    col_w = 330
    for ci in range(2):
        y = by + 28
        for lead, txt, outlet in briefs[ci * 12:(ci + 1) * 12]:
            d.text((col_x[ci], y), lead, font=F(SANS_B, 11), fill=RED)
            lw = d.textlength(lead + "  ", font=F(SANS_B, 11))
            body = txt
            size = 11
            while (lw + d.textlength(body, font=F(SANS, size))
                   + d.textlength("(" + outlet + ")", font=F(SANS, size)) + 8 > col_w
                   and " " in body):
                body = body.rsplit(" ", 1)[0]
            d.text((col_x[ci] + lw, y), body, font=F(SANS, size), fill=INK)
            ow = d.textlength("(" + outlet + ")", font=F(SANS, size))
            d.text((col_x[ci] + col_w - ow, y), "(" + outlet + ")",
                   font=F(SANS, size), fill=GRAY)
            y += 17
    # date check
    dy = 952
    d.rectangle([8, dy, 1016, dy + 44], fill=(252, 240, 238), outline=RED, width=1)
    d.rectangle([8, dy, 110, dy + 44], fill=RED)
    d.text((16, dy + 15), "DATE CHECK", font=F(SANS_B, 12), fill=WHITE)
    lines = wrap(d, DATE_CHECK, F(SANS, 10.5), 1016 - 118 - 8)[:3]
    ly = dy + 3
    for ln in lines:
        d.text((118, ly), ln, font=F(SANS, 10.5), fill=INK)
        ly += 13
    d.rectangle([0, 1000, 1024, 1024], fill=NAVY)
    foot = ("OFFICIAL official source · CONFIRMED 2+ outlets · "
            "REPORTED single strong source · CLAIM one side, "
            "unverified · times UTC · scenes are drawings, not photos")
    center(d, 512, 1006, foot, F(SANS_B, 10.5), WHITE)
    return img



def save_entry(img):
    """Write entry.png: palette-256 when it stays sharp and small.

    Both encodings are built in memory from the same pixels, so
    the choice is deterministic. The craft tests locked
    palette-256 (median-cut, no dither) as the primary format
    for this flat palette; the full PNG is the fallback if the
    palette file ever exceeds the 350 KB target.
    """
    full_buf = io.BytesIO()
    img.save(full_buf, "PNG", optimize=True, compress_level=9)
    quant = img.quantize(colors=256, method=Image.MEDIANCUT,
                         dither=Image.NONE)
    pal_buf = io.BytesIO()
    quant.save(pal_buf, "PNG", optimize=True, compress_level=9)
    full = full_buf.getvalue()
    pal = pal_buf.getvalue()
    if len(pal) <= 350000:
        data, fmt = pal, "palette-256"
    else:
        data, fmt = full, "full"
    out = os.path.join(HERE, "entry.png")
    with open(out, "wb") as f:
        f.write(data)
    print(out, fmt, len(data), "full", len(full), "palette", len(pal))
    return out


def main():
    save_entry(build())


if __name__ == "__main__":
    main()
