#!/usr/bin/env python3
"""Draw Friday 4 December 2026 as a one-page world-news broadsheet.

46 dated stories from the 4 December 2026 news bank: a Kyiv hero
panel with a toll-by-place diagram, a pin map, 12 illustrated
cards (#2-13), a 33-story also-list (#14-46), a UTC timeline, a
numbers strip and a date check naming what was left out. Every
figure is attributed in the image; one-sided claims say who
claimed them. Scenes are flat code-drawn metaphors, not photos.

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
    buildings = [(8, 34, 44), (48, 26, 64), (80, 38, 36), (124, 24, 68),
                 (154, 34, 48), (194, 28, 60), (228, 36, 40), (268, 24, 66)]
    for dx, bw, bh in buildings:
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
    smoke(draw, mx0 + 44, base - 52, s=0.9)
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


TOLL = [("Kyiv", 9), ("Kharkiv", 6), ("Zaporizhzhia", 6),
        ("Kyiv oblast", 4), ("Odesa", 3), ("Poltava+Donetsk", 2)]


def toll_bars(draw, x, y, w):
    draw.text((x, y), "30 DEAD IN 24 HOURS · 140+ WOUNDED",
              font=F(SANS_B, 12), fill=NAVY)
    y += 15
    label_w = 104
    bar_max = w - label_w - 26
    colors = [RED, ORANGE, ORANGE, GOLD, GOLD, TEAL]
    for i, (lab, val) in enumerate(TOLL):
        draw.text((x, y), lab, font=F(SANS_B, 10), fill=INK)
        bw = int(bar_max * val / 9)
        draw.rectangle([x + label_w, y + 1, x + label_w + bw, y + 9],
                       fill=colors[i])
        draw.text((x + label_w + bw + 4, y), str(val),
                  font=F(SANS_B, 10), fill=RED)
        y += 11
    draw.text((x, y + 1), "9+6+6+4+3+2 = 30 · Ukrainian officials",
              font=F(SANS, 10), fill=GRAY)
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
    # 1 Kyiv 2 Delhi 3 Beijing 4 Hormuz 5 Gaza 6 Kathmandu
    # 7 Washington 8 Markets 9 Pacific 10 Vatican 11 Zurich
    # 12 Nyala 13 California
    pins = {1: (0.53, 0.24), 2: (0.68, 0.42), 3: (0.79, 0.29),
            4: (0.615, 0.375), 5: (0.575, 0.34), 6: (0.71, 0.40),
            7: (0.22, 0.32), 8: (0.20, 0.38), 9: (0.96, 0.42),
            10: (0.50, 0.26), 11: (0.48, 0.22), 12: (0.54, 0.52),
            13: (0.07, 0.30)}
    leaders = {1: (0.60, 0.12), 5: (0.52, 0.44), 6: (0.76, 0.50),
               10: (0.42, 0.34), 11: (0.40, 0.12), 8: (0.14, 0.48)}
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
    sky = {"seats": (228, 231, 238), "train": (178, 205, 235),
           "hormuz": (250, 192, 112), "tents": (150, 178, 212),
           "nepal": (196, 224, 238), "chip": (210, 218, 235),
           "bitcoin": (236, 224, 198), "pacific": (250, 214, 170),
           "chapel": (224, 216, 200), "wealth": (206, 226, 214),
           "guesthouse": (214, 198, 178), "flood": (158, 192, 222)}[kind]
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


# (n, status, scene, kicker, headline, detail, source_line)
CARDS = [
    (2, "CONFIRMED", "seats", "SOUTH ASIA · POLITICS",
     "India parliament passes women's quota linked to delimitation",
     "Upper house 177-65; states must ratify next. Cap 850; 33% quota; target 2029.",
     "Reported 4 Dec · Hindu BusinessLine · TBS"),
    (3, "CONFIRMED", "train", "EAST ASIA · DIPLOMACY",
     "Kim returns home, hails China ties reaching new stage",
     "First state visit in over four decades; no deal announced. Home at dawn Fri 4 Dec.",
     "4 Dec · Reuters · KCNA"),
    (4, "CONFIRMED", "hormuz", "GULF · ENERGY",
     "Brent settles $92.94; Iran mine claims unproven",
     "US stocks outweigh Hormuz fears; one LNG strike verified. WTI $84.36.",
     "4 Dec · Reuters · UKMTO"),
    (5, "CONFIRMED", "tents", "LEVANT · HUMANITARIAN",
     "Gaza pond threatens overflow as storm floods tents",
     "4,902 families hit; Gaza officials count 20,000 tents flooded. 1.36M in tents.",
     "4 Dec · CARE · OCHA"),
    (6, "OFFICIAL", "nepal", "SOUTH ASIA · DISASTER",
     "Nepal declares 3,915 missing flood victims dead",
     "August glacier flood; families can claim death certificates. 112 identified.",
     "4 Dec · AP · Reuters"),
    (7, "CONFIRMED", "chip", "NORTH AMERICA · TECHNOLOGY",
     "Senators grill Nvidia chief over chips reaching China",
     "Huang concedes smuggling; Lutnick subpoena set for Dec 17. Nvidia -0.76%.",
     "4 Dec · USA TODAY"),
    (8, "CONFIRMED", "bitcoin", "GLOBAL · CRYPTO",
     "Bitcoin sinks below $51,000 as encryption fears trigger selloff",
     "Lowest since 2024; $1.8B liquidations in a day. 90.2% were long positions.",
     "4 Dec · CoinDesk"),
    (9, "OFFICIAL", "pacific", "GLOBAL · CLIMATE",
     "WMO warns strongest El Niño since 1950",
     "WMO update Dec 3; peaks Dec-Jan, lasts into 2027. SST +3.6°C.",
     "WMO update Dec 3 · WMO · Reuters"),
    (10, "CONFIRMED", "chapel", "SOUTH EUROPE · RELIGION",
     "Vatican finds many nuns, friars abused by superiors",
     "24,000 reports last year; victims cite gaslighting. Report runs 192 pages.",
     "4 Dec · AP · CNN"),
    (11, "OFFICIAL", "wealth", "GLOBAL · WEALTH",
     "Billionaires pass 3,000 as wealth hits record $19.7T",
     "UBS counts 3,302; moonshot bets hold $5.6T. Wealth up about 25%.",
     "4 Dec · UBS · AP"),
    (12, "OFFICIAL", "guesthouse", "EAST AFRICA · SECURITY",
     "Drone hits UN guesthouse in Nyala; staff unharmed",
     "Guterres demands accountability; attacker unidentified. Nobody hurt.",
     "4 Dec · UN News · CARE"),
    (13, "CONFIRMED", "flood", "NORTH AMERICA · DISASTER",
     "Record storm floods California, Tijuana; rescues continue",
     "Three dead; border crossing flooded, Arizona creeks rise. 250+ evacuated.",
     "Search continues Dec 3 · AP"),
]

ALSO = [
    (14, "Germany summons Russian envoy, pledges IRIS-T missiles", "Reuters"),
    (15, "Zelensky presses Washington to speed Patriot interceptors",
     "Earth Daily Record"),
    (16, "Ukraine hits distant Taneco refinery; Moscow claims 918 drones", "AFP"),
    (17, "Intercepted Houthi missile debris wounds four in Riyadh", "SPA/AFP"),
    (18, "Gaza ambulance generator fails, halting oxygen production",
     "Quds News"),
    (19, "UAE quits Sudan Quad; Khartoum welcomes exit", "Reuters"),
    (20, "Dangote explores 700,000-bpd Egyptian refinery", "OPIS"),
    (21, "Trump signs permitting overhaul to speed energy construction",
     "Reuters"),
    (22, "Congress sends Epstein files bill to Trump; decision pending", "CNN"),
    (23, "US jobless claims drop to 181,000, lowest since 1969", "DOL"),
    (24, "Stocks end mixed; Nasdaq rises, Dow slips Thursday", "AP"),
    (25, "Buffett tributes pour in; Berkshire shares stay calm", "Berkshire"),
    (26, "Baseball lockout hits day two; no talks scheduled", "USA TODAY"),
    (27, "Justices split on AR-15 bans; ruling due 2027", "AP"),
    (28, "Pennsylvania measles hits 1,771 cases, 46 counties", "PA DOH"),
    (29, "Canada passes fast-track projects bill 169-153", "Canadian Press"),
    (30, "Canada confirms cyberattack compromised 125,000 files", "Ottawa says"),
    (31, "Mercosur summit opens as Brazil threatens solo Canada deal", "Reuters"),
    (32, "Brazil economy shrinks 0.4%, first contraction since 2021", "IBGE"),
    (33, "Poll: Sheinbaum leads Latin America approval at 63.8%", "AtlasIntel"),
    (34, "Papua riots: toll disputed, Paniai finds 11 dead", "AP/Reuters"),
    (35, "Hasina postpones Bangladesh return, targets year-end", "Reuters"),
    (36, "Singapore, Malaysia leaders open Ipoh retreat Friday", "PMO Singapore"),
    (37, "Japan, Philippines, Australia deepen defense ties", "DND"),
    (38, "Philippine debt hits record P19.95 trillion", "Bureau of the Treasury"),
    (39, "ADB approves $500 million Uzbekistan climate package", "ADB"),
    (40, "New Zealand parliament deadlocks 65-65, recounts loom",
     "Electoral Commission"),
    (41, "Tech giants urge immediate shift to post-quantum encryption",
     "MacRumors"),
    (42, "Japan warns bold action as yen hovers beyond 160", "Reuters"),
    (43, "FDA approves first targeted therapy for brain lymphoma", "FDA"),
    (44, "Sindarov holds draw, leads Gukesh 5-3 in Geneva", "Chess.com"),
    (45, "Four Indian women take silver as gold eludes India", "ANI"),
    (46, "Trump calls Nobel chair ouster political control", "Reuters"),
]

DATE_CHECK = ("Left out, not 4 Dec: Copernicus 2C record 2 Dec · "
              "Aleutian M7.4 29 Nov · Gaia DR4 2 Dec · Buffett death 1 Dec · "
              "Mauritania boat 2 Dec · Ebola first doses 1 Dec · "
              "Dončić 45-pt game 2 Dec. Not yet: Epstein signature, "
              "US payrolls result, Duterte testimony, SpaceX liftoffs. "
              "Dec 3 evening UTC is Dec 4 in Asia.")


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
    d.text((10, 5), "THE WORLD ON ONE PAGE", font=F(SANS_B, 13), fill=WHITE)
    claim = "46 DATED STORIES · 16 REGIONS · 24 FIELDS"
    d.text((1014 - d.textlength(claim, font=F(SANS_B, 12)), 6), claim,
           font=F(SANS_B, 12), fill=WHITE)
    # title + subhead
    title = "Friday 4 December 2026"
    center(d, 512, 30, title, F(SERIF_B, 54), NAVY)
    sub = "Kyiv mourns · India quota passes · Kim returns home"
    center(d, 512, 84, sub, F(SERIF_BI, 18), RED)
    # Friday timeline in UTC
    d.rectangle([8, 104, 1016, 126], fill=NAVY)
    d.text((14, 109), "FRIDAY IN UTC", font=F(SANS_B, 12), fill=GOLD)
    events = ["00:10 Zelensky plea", "01:15 Chiefs-Rams kickoff",
              "02:00 Duterte testifies", "09:30 F1 practice",
              "13:30 US jobs report", "14:00 Chess Game 9",
              "20:02 SpaceX spy launch"]
    for size in (11, 10.5, 10, 9.5, 9):
        font = F(SANS_B, size)
        total = sum(d.textlength(e, font=font) for e in events) + 12 * 6
        if 150 + total <= 1010:
            break
    x = 150
    for ev in events:
        d.text((x, 110), ev, font=font, fill=WHITE)
        x += d.textlength(ev, font=font) + 12
    # numbers strip
    d.rectangle([8, 129, 1016, 147], fill=WHITE, outline=LGRAY, width=1)
    nums = ("30 Ukraine toll · 177-65 India vote · $92.94 Brent · "
            "3,915 Nepal declared dead · 3,302 billionaires · "
            "181k US jobless claims")
    center(d, 512, 133, nums, F(SANS_B, 12), RED)
    # hero #1
    hx0, hy0, hx1, hy1 = 8, 151, 716, 353
    d.rectangle([hx0, hy0, hx1, hy1], fill=WHITE, outline=NAVY, width=2)
    hero_scene(d, (hx0 + 1, hy0 + 1, hx0 + 293, hy0 + 93))
    toll_bars(d, hx0 + 10, hy0 + 99, 282)
    numcircle(d, hx0 + 8, hy0 + 8, 1, r=13)
    tx = hx0 + 304
    tw = hx1 - tx - 10
    d.text((tx, hy0 + 8), "KYIV · EAST EUROPE · CONFLICT",
           font=F(SANS_B, 12), fill=RED)
    badge_right(d, hx1 - 8, hy0 + 7, "CONFIRMED")
    font, lines, size = fit_lines(
        d, "Kyiv mourns Friday as Ukraine toll reaches 30",
        SANS_B, (27, 26, 25, 24), tw, 2)
    y = hy0 + 26
    for ln in lines:
        d.text((tx, y), ln, font=font, fill=INK)
        y += size + 2
    y += 1
    for ln in wrap(d, "Obolon mall strike kills 4; German embassy damaged",
                   F(SANS_B, 13), tw)[:2]:
        d.text((tx, y), ln, font=F(SANS_B, 13), fill=RED)
        y += 15
    y += 3
    d.text((tx, y), "WHY IT MATTERS", font=F(SANS_B, 12), fill=NAVY)
    y += 15
    why = ("Third day of strikes on the capital. Germany summons "
           "Russia's envoy and pledges IRIS-T missiles.")
    for ln in wrap(d, why, F(SANS, 12.5), tw)[:3]:
        d.text((tx, y), ln, font=F(SANS, 12.5), fill=INK)
        y += 14
    d.text((tx, hy1 - 18), "Fri 4 Dec · Reuters · Independent · BBC",
           font=F(SANS_B, 12), fill=GRAY)
    # map
    mx0, my0, mx1, my1 = 724, 151, 1016, 353
    d.rectangle([mx0, my0, mx1, my1], fill=WHITE, outline=NAVY, width=2)
    d.text((mx0 + 8, my0 + 6), "WHERE IT HAPPENED",
           font=F(SANS_B, 13), fill=NAVY)
    d.text((mx1 - 108, my0 + 7), "pins = story numbers",
           font=F(SANS, 10), fill=GRAY)
    world_map(d, (mx0 + 8, my0 + 26, mx1 - 8, my0 + 146))
    legend = ["1 Kyiv  2 Delhi  3 Beijing  4 Hormuz  5 Gaza",
              "6 Kathmandu  7 Washington  8 Markets  9 Pacific",
              "10 Vatican  11 Zurich  12 Nyala  13 California"]
    ly = my0 + 150
    for ln in legend:
        d.text((mx0 + 8, ly), ln, font=F(SANS_B, 11), fill=INK)
        ly += 13
    d.text((mx0 + 8, ly + 1), "13 mapped stories · 16 regions in all",
           font=F(SANS, 10), fill=GRAY)
    # cards 2-13
    cols_x = [8, 262, 516, 770]
    rows_y = [359, 505, 651]
    cw, chh = 246, 140
    for i, (n, status, kind, kicker, head, detail, src) in enumerate(CARDS):
        cx = cols_x[i % 4]
        cy = rows_y[i // 4]
        d.rectangle([cx, cy, cx + cw, cy + chh], fill=WHITE,
                    outline=NAVY, width=1)
        scene(d, (cx + 1, cy + 1, cx + cw - 1, cy + 35), kind)
        numcircle(d, cx + 5, cy + 5, n, r=11)
        badge_right(d, cx + cw - 5, cy + 5, status)
        d.text((cx + 7, cy + 37), kicker, font=F(SANS_B, 10), fill=RED)
        y = cy + 48
        size = 21
        while size > 17:
            lines = wrap(d, head, cond_font(size), cw - 14)
            if len(lines) <= 2:
                break
            size -= 1
        lines = wrap(d, head, cond_font(size), cw - 14)[:2]
        for ln in lines:
            d.text((cx + 7, y), ln, font=cond_font(size), fill=INK)
            y += size + 1
        y += 2
        for ln in wrap(d, detail, F(SANS_B, 11), cw - 14)[:3]:
            if y > cy + 116:
                break
            d.text((cx + 7, y), ln, font=F(SANS_B, 11), fill=RED)
            y += 11.5
        d.text((cx + 7, cy + chh - 13), src, font=F(SANS, 10.5), fill=GRAY)
    # also-list 14-46
    ay = 797
    d.text((8, ay), "ALSO REPORTED 4 DECEMBER", font=F(SANS_B, 14), fill=NAVY)
    d.text((340, ay + 1), "33 more dated stories, each with its outlet",
           font=F(SANS, 12), fill=GRAY)
    ay += 18
    col_x = [8, 348, 688]
    col_w = 328
    for ci in range(3):
        y = ay
        for n, txt, outlet in ALSO[ci * 11:(ci + 1) * 11]:
            d.text((col_x[ci], y), str(n), font=F(SANS_B, 12), fill=RED)
            out_txt = "(" + outlet + ")"
            size = 12
            for cand in (12, 11, 10.5, 10, 9.5, 9, 8.5, 8):
                size = cand
                need = (d.textlength(txt, font=F(SANS, cand))
                        + d.textlength(out_txt, font=F(SANS, cand)) + 30)
                if need <= col_w:
                    break
            body = txt
            while (d.textlength(body, font=F(SANS, size))
                   + d.textlength(out_txt, font=F(SANS, size)) + 30 > col_w
                   and " " in body):
                body = body.rsplit(" ", 1)[0]
            d.text((col_x[ci] + 24, y), body, font=F(SANS, size), fill=INK)
            ow = d.textlength(out_txt, font=F(SANS, size))
            d.text((col_x[ci] + col_w - ow, y), out_txt,
                   font=F(SANS, size), fill=GRAY)
            y += 13.4
    # date check
    dy = 966
    d.rectangle([8, dy, 1016, dy + 30], fill=(252, 240, 238),
                outline=RED, width=1)
    d.rectangle([8, dy, 110, dy + 30], fill=RED)
    d.text((16, dy + 8), "DATE CHECK", font=F(SANS_B, 12), fill=WHITE)
    lines = wrap(d, DATE_CHECK, F(SANS, 11), 1016 - 118 - 8)[:2]
    ly = dy + 3
    for ln in lines:
        d.text((118, ly), ln, font=F(SANS, 11), fill=INK)
        ly += 13
    # footer legend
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
