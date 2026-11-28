#!/usr/bin/env python3
"""Render the news-image-20261128 broadsheet (entry.png) in-session.

Run:  python3 draw.py   -> writes entry.png (1024x1024, <=1 MiB), deterministic.
All 40 stories were re-verified live in-session on 29 Nov 2026: only events
that happened, or were first reported, on Saturday 28 November 2026 are in.
Stories first reported on 24-27 Nov (Russia $609bn budget, Argentina money
printing, Belgium Google data centre, Myanmar ICJ rejection, Niger attack,
Kenya Mackenzie verdict, EU summit collapse, Nvidia Blackwell report, Puerto
Rico protest, Brazil/Macron meat row, Venezuela repeal, N. Korea nukes,
FCC/SpaceX, LA schools, OpenAI countersuit, Kuwait strike, Karachi toll,
Aramco Jazan, NZ parliament, Pacific Archer) were EXCLUDED.
"""
from PIL import Image, ImageDraw, ImageFont
import os

W, H = 1024, 1024
PAPER = (247, 243, 234)
INK = (24, 24, 24)
MUTED = (96, 90, 78)
RED = (168, 35, 28)
RULE = (178, 168, 148)
CARD = (255, 253, 247)
CARD_LINE = (205, 196, 178)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def serif_b(s):
    return font("DejaVuSerif-Bold.ttf", s)


def serif(s):
    return font("DejaVuSerif.ttf", s)


def sans_b(s):
    return font("DejaVuSans-Bold.ttf", s)


def sans(s):
    return font("DejaVuSans.ttf", s)


REGION_COLORS = {
    "Balkans": (122, 31, 31),
    "W. Europe": (31, 78, 121),
    "E. Europe": (90, 45, 120),
    "Middle East": (139, 69, 19),
    "N. America": (0, 90, 90),
    "C. America": (0, 110, 70),
    "S. America": (160, 110, 10),
    "E. Asia": (46, 107, 52),
    "S. Asia": (150, 60, 90),
    "C. Asia": (110, 60, 140),
    "Africa": (140, 47, 57),
    "Oceania": (14, 107, 122),
}

OVERFLOWS = []


def wrap(d, text, fnt, max_w):
    """Greedy word wrap; returns list of lines."""
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_lines(d, x, y, lines, fnt, fill, leading, max_lines=None, tag=""):
    """Draw lines; record overflow if more lines than allowed."""
    if max_lines is not None and len(lines) > max_lines:
        OVERFLOWS.append("%s: %d lines > %d: %s" % (tag, len(lines), max_lines, " / ".join(lines)))
        lines = lines[:max_lines]
    for i, ln in enumerate(lines):
        d.text((x, y + i * leading), ln, font=fnt, fill=fill)
    return y + len(lines) * leading


def tile(d, x, y, s, bg, glyph):
    d.rounded_rectangle([x, y, x + s, y + s], radius=max(3, s // 7), fill=bg)
    glyph(d, x, y, s)


def _c(cx, cy, r):
    return (cx - r, cy - r, cx + r, cy + r)


def icon_protest(d, x, y, s):
    c = (255, 255, 255)
    u = s / 10.0
    for i, cx in enumerate((3.0, 5.0, 7.0)):
        d.ellipse(_c(x + cx * u, y + 3.6 * u, 1.1 * u), fill=c)
        d.pieslice([x + (cx - 1.5) * u, y + 5.0 * u, x + (cx + 1.5) * u, y + 8.6 * u], 180, 360, fill=c)
    d.line([(x + 8.6 * u, y + 1.2 * u), (x + 8.6 * u, y + 5.2 * u)], fill=c, width=max(1, int(u * 0.5)))
    d.polygon([(x + 8.6 * u, y + 1.2 * u), (x + 10.0 * u, y + 2.0 * u), (x + 8.6 * u, y + 2.8 * u)], fill=c)


def icon_blast(d, x, y, s):
    c = (255, 255, 255)
    u = s / 10.0
    cx, cy = x + 5 * u, y + 5 * u
    pts = []
    for i in range(16):
        r = 4.2 * u if i % 2 == 0 else 1.9 * u
        a = 3.14159 * i / 8.0 - 3.14159 / 2
        pts.append((cx + r * __import__("math").cos(a), cy + r * __import__("math").sin(a)))
    d.polygon(pts, fill=c)
    d.ellipse(_c(cx, cy, 1.1 * u), fill=(255, 220, 80))


def icon_ballot(d, x, y, s):
    c = (255, 255, 255)
    u = s / 10.0
    d.rectangle([x + 2.2 * u, y + 2.6 * u, x + 7.8 * u, y + 8.4 * u], outline=c, width=max(1, int(u * 0.45)))
    d.line([(x + 3.2 * u, y + 5.4 * u), (x + 4.8 * u, y + 7.0 * u), (x + 7.6 * u, y + 3.4 * u)],
           fill=c, width=max(1, int(u * 0.6)))


def icon_ship(d, x, y, s):
    c = (255, 255, 255)
    u = s / 10.0
    d.polygon([(x + 1.6 * u, y + 5.4 * u), (x + 8.4 * u, y + 5.4 * u), (x + 7.4 * u, y + 7.6 * u),
               (x + 2.6 * u, y + 7.6 * u)], fill=c)
    d.rectangle([x + 3.0 * u, y + 3.2 * u, x + 5.0 * u, y + 5.2 * u], fill=c)
    d.rectangle([x + 5.4 * u, y + 4.0 * u, x + 6.8 * u, y + 5.2 * u], fill=c)
    d.line([(x + 6.2 * u, y + 2.0 * u), (x + 6.2 * u, y + 4.0 * u)], fill=c, width=max(1, int(u * 0.4)))
    d.arc([x + 1.4 * u, y + 8.0 * u, x + 8.6 * u, y + 9.4 * u], 0, 180, fill=c, width=max(1, int(u * 0.4)))


def icon_missile(d, x, y, s):
    c = (255, 255, 255)
    u = s / 10.0
    d.polygon([(x + 5.0 * u, y + 1.0 * u), (x + 6.6 * u, y + 5.6 * u), (x + 5.0 * u, y + 4.6 * u),
               (x + 3.4 * u, y + 5.6 * u)], fill=c)
    d.polygon([(x + 3.4 * u, y + 5.6 * u), (x + 5.0 * u, y + 4.6 * u), (x + 4.2 * u, y + 7.2 * u)], fill=(255, 200, 60))
    d.polygon([(x + 6.6 * u, y + 5.6 * u), (x + 5.0 * u, y + 4.6 * u), (x + 5.8 * u, y + 7.2 * u)], fill=(255, 200, 60))
    d.polygon([(x + 4.4 * u, y + 7.2 * u), (x + 5.6 * u, y + 7.2 * u), (x + 5.0 * u, y + 9.2 * u)], fill=(255, 140, 40))


def icon_bank(d, x, y, s):
    c = (255, 255, 255)
    u = s / 10.0
    d.polygon([(x + 1.4 * u, y + 3.4 * u), (x + 5.0 * u, y + 1.2 * u), (x + 8.6 * u, y + 3.4 * u)], fill=c)
    for cx in (2.4, 5.0, 7.6):
        d.rectangle([x + (cx - 0.55) * u, y + 4.0 * u, x + (cx + 0.55) * u, y + 7.6 * u], fill=c)
    d.rectangle([x + 1.4 * u, y + 8.0 * u, x + 8.6 * u, y + 8.8 * u], fill=c)


def icon_quake(d, x, y, s):
    c = (255, 255, 255)
    u = s / 10.0
    d.line([(x + 1.0 * u, y + 8.2 * u), (x + 9.0 * u, y + 8.2 * u)], fill=c, width=max(1, int(u * 0.5)))
    d.line([(x + 2.4 * u, y + 8.2 * u), (x + 3.6 * u, y + 5.6 * u), (x + 4.6 * u, y + 7.0 * u),
            (x + 5.8 * u, y + 4.2 * u), (x + 7.0 * u, y + 6.4 * u), (x + 7.8 * u, y + 8.2 * u)],
           fill=c, width=max(1, int(u * 0.55)))
    d.polygon([(x + 5.0 * u, y + 0.8 * u), (x + 6.4 * u, y + 3.0 * u), (x + 3.6 * u, y + 3.0 * u)], fill=(255, 200, 60))


def icon_hack(d, x, y, s):
    c = (255, 255, 255)
    u = s / 10.0
    d.rectangle([x + 1.4 * u, y + 2.2 * u, x + 8.6 * u, y + 7.0 * u], outline=c, width=max(1, int(u * 0.45)))
    d.line([(x + 5.0 * u, y + 7.0 * u), (x + 5.0 * u, y + 8.4 * u)], fill=c, width=max(1, int(u * 0.45)))
    d.line([(x + 3.4 * u, y + 8.4 * u), (x + 6.6 * u, y + 8.4 * u)], fill=c, width=max(1, int(u * 0.45)))
    d.polygon([(x + 5.6 * u, y + 3.0 * u), (x + 4.2 * u, y + 5.6 * u), (x + 5.2 * u, y + 5.6 * u),
               (x + 4.4 * u, y + 7.6 * u), (x + 6.4 * u, y + 4.8 * u), (x + 5.4 * u, y + 4.8 * u)], fill=(255, 200, 60))


def icon_cross(d, x, y, s):
    c = (255, 255, 255)
    u = s / 10.0
    d.ellipse(_c(x + 5 * u, y + 5 * u, 3.9 * u), outline=c, width=max(1, int(u * 0.5)))
    d.rectangle([x + 4.2 * u, y + 2.8 * u, x + 5.8 * u, y + 7.2 * u], fill=c)
    d.rectangle([x + 2.8 * u, y + 4.2 * u, x + 7.2 * u, y + 5.8 * u], fill=c)


def icon_boat(d, x, y, s):
    c = (255, 255, 255)
    u = s / 10.0
    d.polygon([(x + 1.6 * u, y + 5.0 * u), (x + 8.4 * u, y + 5.0 * u), (x + 7.2 * u, y + 7.2 * u),
               (x + 2.8 * u, y + 7.2 * u)], fill=c)
    d.line([(x + 5.0 * u, y + 1.6 * u), (x + 5.0 * u, y + 5.0 * u)], fill=c, width=max(1, int(u * 0.4)))
    d.polygon([(x + 5.0 * u, y + 1.8 * u), (x + 7.6 * u, y + 3.6 * u), (x + 5.0 * u, y + 3.6 * u)], fill=c)
    for yy in (8.2, 9.0):
        d.arc([x + 1.2 * u, y + yy * u, x + 4.0 * u, y + (yy + 1.2) * u], 0, 180, fill=c, width=max(1, int(u * 0.4)))
        d.arc([x + 5.6 * u, y + yy * u, x + 8.8 * u, y + (yy + 1.2) * u], 0, 180, fill=c, width=max(1, int(u * 0.4)))


def icon_scales(d, x, y, s):
    c = (255, 255, 255)
    u = s / 10.0
    d.line([(x + 5.0 * u, y + 1.6 * u), (x + 5.0 * u, y + 8.4 * u)], fill=c, width=max(1, int(u * 0.5)))
    d.line([(x + 2.2 * u, y + 2.6 * u), (x + 7.8 * u, y + 2.6 * u)], fill=c, width=max(1, int(u * 0.5)))
    d.line([(x + 1.4 * u, y + 8.4 * u), (x + 8.6 * u, y + 8.4 * u)], fill=c, width=max(1, int(u * 0.5)))
    for cx in (2.2, 7.8):
        d.line([(x + cx * u, y + 2.6 * u), (x + (cx - 1.2) * u, y + 5.2 * u)], fill=c, width=max(1, int(u * 0.4)))
        d.line([(x + cx * u, y + 2.6 * u), (x + (cx + 1.2) * u, y + 5.2 * u)], fill=c, width=max(1, int(u * 0.4)))
        d.pieslice([x + (cx - 1.2) * u, y + 5.2 * u, x + (cx + 1.2) * u, y + 6.8 * u], 0, 180, fill=c)


def icon_chart(d, x, y, s):
    c = (255, 255, 255)
    u = s / 10.0
    d.line([(x + 1.6 * u, y + 8.4 * u), (x + 1.6 * u, y + 1.8 * u)], fill=c, width=max(1, int(u * 0.45)))
    d.line([(x + 1.6 * u, y + 8.4 * u), (x + 8.8 * u, y + 8.4 * u)], fill=c, width=max(1, int(u * 0.45)))
    d.line([(x + 2.2 * u, y + 6.8 * u), (x + 4.0 * u, y + 5.0 * u), (x + 5.4 * u, y + 6.0 * u),
            (x + 8.0 * u, y + 2.6 * u)], fill=c, width=max(1, int(u * 0.55)))
    d.polygon([(x + 8.0 * u, y + 2.6 * u), (x + 6.6 * u, y + 2.8 * u), (x + 8.0 * u, y + 4.2 * u)], fill=c)


def icon_storm(d, x, y, s):
    c = (255, 255, 255)
    u = s / 10.0
    d.ellipse(_c(x + 3.4 * u, y + 3.6 * u, 1.9 * u), fill=c)
    d.ellipse(_c(x + 6.0 * u, y + 3.0 * u, 2.3 * u), fill=c)
    d.ellipse(_c(x + 6.6 * u, y + 4.6 * u, 1.6 * u), fill=c)
    d.rectangle([x + 1.8 * u, y + 4.6 * u, x + 8.2 * u, y + 5.6 * u], fill=c)
    d.polygon([(x + 5.4 * u, y + 5.6 * u), (x + 4.0 * u, y + 8.2 * u), (x + 5.0 * u, y + 8.2 * u),
               (x + 4.4 * u, y + 9.6 * u), (x + 6.4 * u, y + 6.6 * u), (x + 5.4 * u, y + 6.6 * u)], fill=(255, 200, 60))


def icon_flood(d, x, y, s):
    c = (255, 255, 255)
    u = s / 10.0
    for yy in (3.0, 5.2, 7.4):
        pts = []
        for i in range(9):
            px = x + (1.2 + i * 0.95) * u
            py = y + (yy + (0.5 if i % 2 == 0 else -0.5)) * u
            pts.append((px, py))
        d.line(pts, fill=c, width=max(1, int(u * 0.55)))


def icon_syringe(d, x, y, s):
    c = (255, 255, 255)
    u = s / 10.0
    d.line([(x + 2.0 * u, y + 8.0 * u), (x + 6.6 * u, y + 3.4 * u)], fill=c, width=max(1, int(u * 0.9)))
    d.line([(x + 6.6 * u, y + 3.4 * u), (x + 8.8 * u, y + 1.2 * u)], fill=c, width=max(1, int(u * 0.35)))
    d.line([(x + 1.2 * u, y + 6.4 * u), (x + 2.6 * u, y + 7.8 * u)], fill=c, width=max(1, int(u * 0.55)))
    d.line([(x + 2.8 * u, y + 8.6 * u), (x + 4.2 * u, y + 7.2 * u)], fill=c, width=max(1, int(u * 0.55)))


def icon_parliament(d, x, y, s):
    c = (255, 255, 255)
    u = s / 10.0
    d.pieslice([x + 3.2 * u, y + 0.8 * u, x + 6.8 * u, y + 4.4 * u], 180, 360, fill=c)
    d.rectangle([x + 1.6 * u, y + 4.2 * u, x + 8.4 * u, y + 5.0 * u], fill=c)
    for cx in (2.6, 5.0, 7.4):
        d.rectangle([x + (cx - 0.5) * u, y + 5.4 * u, x + (cx + 0.5) * u, y + 8.0 * u], fill=c)
    d.rectangle([x + 1.6 * u, y + 8.2 * u, x + 8.4 * u, y + 9.0 * u], fill=c)


def icon_drone(d, x, y, s):
    c = (255, 255, 255)
    u = s / 10.0
    d.rectangle([x + 3.8 * u, y + 3.8 * u, x + 6.2 * u, y + 6.2 * u], fill=c)
    for cx, cy in ((2.2, 2.2), (7.8, 2.2), (2.2, 7.8), (7.8, 7.8)):
        d.ellipse(_c(x + cx * u, y + cy * u, 1.3 * u), outline=c, width=max(1, int(u * 0.4)))
        d.line([(x + 3.8 * u, y + 5.0 * u), (x + cx * u, y + cy * u)], fill=c, width=max(1, int(u * 0.35)))


def icon_gavel(d, x, y, s):
    c = (255, 255, 255)
    u = s / 10.0
    d.line([(x + 2.0 * u, y + 8.6 * u), (x + 8.0 * u, y + 2.6 * u)], fill=c, width=max(1, int(u * 0.7)))
    d.rectangle([x + 5.6 * u, y + 0.8 * u, x + 8.6 * u, y + 3.2 * u], fill=c)
    d.line([(x + 2.4 * u, y + 8.8 * u), (x + 5.4 * u, y + 8.8 * u)], fill=c, width=max(1, int(u * 0.5)))


def icon_tank(d, x, y, s):
    c = (255, 255, 255)
    u = s / 10.0
    d.rectangle([x + 1.6 * u, y + 5.2 * u, x + 8.4 * u, y + 7.2 * u], fill=c)
    d.rectangle([x + 4.2 * u, y + 3.2 * u, x + 6.4 * u, y + 5.2 * u], fill=c)
    d.line([(x + 6.4 * u, y + 4.0 * u), (x + 9.0 * u, y + 4.0 * u)], fill=c, width=max(1, int(u * 0.5)))
    for cx in (2.8, 4.6, 6.4, 7.6):
        d.ellipse(_c(x + cx * u, y + 7.8 * u, 0.7 * u), fill=c)


def icon_fuel(d, x, y, s):
    c = (255, 255, 255)
    u = s / 10.0
    d.polygon([(x + 5.0 * u, y + 1.0 * u), (x + 7.6 * u, y + 5.0 * u), (x + 7.6 * u, y + 6.6 * u),
               (x + 2.4 * u, y + 6.6 * u), (x + 2.4 * u, y + 5.0 * u)], fill=c)
    d.pieslice([x + 2.4 * u, y + 5.4 * u, x + 7.6 * u, y + 9.0 * u], 0, 180, fill=c)


def icon_flags(d, x, y, s):
    c = (255, 255, 255)
    u = s / 10.0
    d.line([(x + 3.0 * u, y + 1.4 * u), (x + 3.0 * u, y + 8.8 * u)], fill=c, width=max(1, int(u * 0.45)))
    d.line([(x + 6.8 * u, y + 2.4 * u), (x + 6.8 * u, y + 8.8 * u)], fill=c, width=max(1, int(u * 0.45)))
    d.polygon([(x + 3.0 * u, y + 1.4 * u), (x + 5.8 * u, y + 2.2 * u), (x + 3.0 * u, y + 3.2 * u)], fill=c)
    d.polygon([(x + 6.8 * u, y + 2.4 * u), (x + 4.2 * u, y + 3.2 * u), (x + 6.8 * u, y + 4.2 * u)], fill=(255, 200, 60))


def icon_wheat(d, x, y, s):
    c = (255, 255, 255)
    u = s / 10.0
    d.line([(x + 5.0 * u, y + 9.2 * u), (x + 5.0 * u, y + 2.0 * u)], fill=c, width=max(1, int(u * 0.5)))
    for yy in (2.6, 4.2, 5.8):
        d.ellipse([x + 3.2 * u, y + yy * u, x + 4.8 * u, y + (yy + 1.6) * u], fill=c)
        d.ellipse([x + 5.2 * u, y + yy * u, x + 6.8 * u, y + (yy + 1.6) * u], fill=c)


def icon_megaphone(d, x, y, s):
    c = (255, 255, 255)
    u = s / 10.0
    d.polygon([(x + 1.6 * u, y + 4.0 * u), (x + 6.2 * u, y + 2.0 * u), (x + 6.2 * u, y + 8.0 * u),
               (x + 1.6 * u, y + 6.0 * u)], fill=c)
    d.rectangle([x + 6.2 * u, y + 1.2 * u, x + 7.4 * u, y + 8.8 * u], fill=c)
    d.line([(x + 8.4 * u, y + 2.6 * u), (x + 8.4 * u, y + 7.4 * u)], fill=c, width=max(1, int(u * 0.45)))


def icon_plane(d, x, y, s):
    c = (255, 255, 255)
    u = s / 10.0
    d.polygon([(x + 1.2 * u, y + 5.0 * u), (x + 8.6 * u, y + 4.0 * u), (x + 8.6 * u, y + 5.4 * u),
               (x + 5.6 * u, y + 5.6 * u), (x + 4.6 * u, y + 7.6 * u), (x + 3.6 * u, y + 5.6 * u),
               (x + 1.2 * u, y + 5.6 * u)], fill=c)
    d.polygon([(x + 4.4 * u, y + 4.6 * u), (x + 5.6 * u, y + 2.4 * u), (x + 6.4 * u, y + 4.4 * u)], fill=c)


def icon_warning(d, x, y, s):
    c = (255, 255, 255)
    u = s / 10.0
    d.polygon([(x + 5.0 * u, y + 1.0 * u), (x + 9.2 * u, y + 8.6 * u), (x + 0.8 * u, y + 8.6 * u)], fill=c)
    d.rectangle([x + 4.6 * u, y + 3.6 * u, x + 5.4 * u, y + 6.4 * u], fill=(168, 35, 28))
    d.ellipse(_c(x + 5.0 * u, y + 7.4 * u, 0.5 * u), fill=(168, 35, 28))


def icon_heli(d, x, y, s):
    c = (255, 255, 255)
    u = s / 10.0
    d.line([(x + 1.0 * u, y + 2.4 * u), (x + 9.0 * u, y + 2.4 * u)], fill=c, width=max(1, int(u * 0.45)))
    d.line([(x + 5.0 * u, y + 2.4 * u), (x + 5.0 * u, y + 4.0 * u)], fill=c, width=max(1, int(u * 0.45)))
    d.ellipse([x + 2.6 * u, y + 4.0 * u, x + 7.4 * u, y + 6.6 * u], fill=c)
    d.line([(x + 7.4 * u, y + 5.2 * u), (x + 9.0 * u, y + 5.2 * u)], fill=c, width=max(1, int(u * 0.4)))
    d.line([(x + 3.4 * u, y + 6.6 * u), (x + 3.4 * u, y + 8.2 * u)], fill=c, width=max(1, int(u * 0.45)))
    d.line([(x + 6.6 * u, y + 6.6 * u), (x + 6.6 * u, y + 8.2 * u)], fill=c, width=max(1, int(u * 0.45)))


ICONS = {
    "protest": icon_protest, "blast": icon_blast, "ballot": icon_ballot,
    "ship": icon_ship, "missile": icon_missile, "bank": icon_bank,
    "quake": icon_quake, "hack": icon_hack, "cross": icon_cross,
    "boat": icon_boat, "scales": icon_scales, "chart": icon_chart,
    "storm": icon_storm, "flood": icon_flood, "syringe": icon_syringe,
    "parliament": icon_parliament, "drone": icon_drone, "gavel": icon_gavel,
    "tank": icon_tank, "fuel": icon_fuel, "flags": icon_flags,
    "wheat": icon_wheat, "megaphone": icon_megaphone, "plane": icon_plane,
    "warning": icon_warning, "heli": icon_heli,
}


# ---------------------------------------------------------------- stories
# (headline, sub, region, field, icon) — all verified live 29 Nov 2026 as
# events of, or first reported on, Saturday 28 November 2026.
LEADS = [
    ("TIRANA ERUPTS",
     "Independence Day protest turns violent — tear gas and water cannon as "
     "thousands demand PM Rama quits; 30 hurt",
     "Balkans", "Politics", "protest"),
    ("BLAST AT KUNAR SCHOOL",
     "Seven pupils killed and about 99 hurt as an explosives depot blows up "
     "beside a school in Asadabad",
     "S. Asia", "Disaster", "blast"),
    ("TAIWAN VOTES",
     "Local polls across 22 cities — and a vote on nuclear power — as China "
     "sends warplanes and warships",
     "E. Asia", "Elections", "ballot"),
]

STRIP = [
    ("Zelenskyy: Libya strike was not coordinated",
     "Kyiv confirms the Benghazi sea-drone attack went ahead without its European allies",
     "E. Europe", "Conflict", "ship"),
    ("US calls Iran's Hormuz claims 'made-up lies'",
     "Tehran vows to keep the Strait shut after the tanker seizures",
     "Middle East", "Conflict", "missile"),
    ("Spain votes tomorrow in snap election",
     "Conservatives lead the polls; Vox close behind; housing tops the agenda",
     "W. Europe", "Elections", "ballot"),
    ("Biggest US bank failure in two years",
     "United Fidelity shut; its branches reopen as First Citizens on Saturday",
     "N. America", "Economy", "bank"),
    ("Magnitude 6.7 quake strikes Kamchatka",
     "Deep tremor 62 km from Yelizovo; no damage reported",
     "E. Asia", "Disaster", "quake"),
]

GRID = [
    ("Israel admits strike killed 2 MSF workers",
     "Two clinic watchmen dead; MSF Gaza toll: 17",
     "Middle East", "Conflict", "cross"),
    ("14 migrants found dead off Canary Islands",
     "Boat of ~100 rescued near El Hierro",
     "W. Europe", "Migration", "boat"),
    ("Houthi missile at Riyadh intercepted",
     "Third weapon aimed at Riyadh in 72 hrs",
     "Middle East", "Conflict", "missile"),
    ("Russia says it downed 1,246 drones overnight",
     "400+ aimed at Moscow; Kyiv claims a hit",
     "E. Europe", "Conflict", "drone"),
    ("Canada's top court upholds Bill 21",
     "Quebec's symbols ban mostly stands",
     "N. America", "Law", "scales"),
    ("Pirates seize cargo ship off Yemen",
     "Boarded at dawn; crew safe in the end",
     "Middle East", "Security", "ship"),
    ("Peru helicopter crash kills eight",
     "VRAEM rescue mission; pilot sole survivor",
     "S. America", "Disaster", "heli"),
    ("Labor loses Victoria after 12 years",
     "Premier concedes; Jess Wilson to lead",
     "Oceania", "Elections", "ballot"),
    ("Bundestag passes record €556bn budget",
     "€210bn borrowed; €12bn for Ukraine",
     "W. Europe", "Economy", "bank"),
    ("Wall Street's best week in a year",
     "S&P 500 up 1.6% in the holiday week",
     "N. America", "Markets", "chart"),
    ("Zelenskyy rebukes Trump over 'my friend' Putin",
     "Trump defends remark, pressed Putin",
     "N. America", "Diplomacy", "flags"),
    ("El Niño floods hit Peru and Ecuador",
     "Heavy rains flood cities across the Andes",
     "S. America", "Environment", "flood"),
    ("UN envoy reaches Mexico after Costa Rica bar",
     "Held at San José airport, then flown out Sat.",
     "C. America", "Diplomacy", "plane"),
    ("Africa's first mRNA Ebola trial begins",
     "Uganda trials Bundibugyo Ebola vaccine",
     "Africa", "Health", "syringe"),
    ("India proposes freezing Lok Sabha seats to 2051",
     "Seat share locked to 2051",
     "S. Asia", "Politics", "parliament"),
    ("US repels Iran-linked drones at UK air base",
     "Drones downed over a British base",
     "W. Europe", "Defence", "drone"),
    ("Storm aftermath: thousands still in the dark",
     "Crews work on after 900,000 lost power",
     "N. America", "Disaster", "storm"),
    ("Lebanon faces vacuum as UN force prepares exit",
     "UNIFIL exit nears; PM seeks extension",
     "Middle East", "Diplomacy", "flags"),
    ("Israeli strikes kill 10 in Gaza",
     "Separate strikes hit the Strip on Saturday",
     "Middle East", "Conflict", "blast"),
    ("US Senate targets Chinese fraud centres",
     "Bill targets the scam compounds",
     "N. America", "Law", "gavel"),
    ("Rheinmetall to supply 66 combat vehicles",
     "German arms maker wins a Romanian order",
     "W. Europe", "Defence", "tank"),
    ("Russia extends jet-fuel export ban",
     "Ban runs through March 2027",
     "E. Europe", "Energy", "fuel"),
    ("Kyiv targets last EU accession chapters",
     "Two clusters eyed for closing in December",
     "E. Europe", "Diplomacy", "flags"),
    ("UN warns hunger will rise in the Middle East",
     "Violence, prices and aid cuts converge",
     "Middle East", "Health", "wheat"),
    ("Kazakh blogger jailed for 10 years",
     "Anti-corruption campaigner sentenced",
     "C. Asia", "Law", "gavel"),
    ("Erdoğan to meet Greek PM in Istanbul",
     "Leaders plan talks in the Turkish city",
     "W. Europe", "Diplomacy", "flags"),
    ("Dhaka vows to arrest ex-PM Hasina",
     "Authorities pledge action against ex-leader",
     "S. Asia", "Politics", "megaphone"),
    ("Six held over Warsaw monument attack",
     "Polish police suspect a Russian intel role",
     "E. Europe", "Security", "warning"),
    ("'Mushroom killer' takes case to top court",
     "Patterson appeals to Australia's top court",
     "Oceania", "Law", "scales"),
    ("US drafts 'black-level' cyberattack plan",
     "Plan for a catastrophic US cyberattack",
     "N. America", "Cyber", "hack"),
    ("Spain to remove wrecked tanker 'right away'",
     "Oil-spill fears after a stricken ship",
     "W. Europe", "Environment", "ship"),
    ("Home violence kills twice as many women",
     "Hacked official data lays bare the toll",
     "E. Europe", "Society", "warning"),
]

ALL = LEADS + STRIP + GRID


def counts():
    regions = sorted({s[2] for s in ALL})
    fields = sorted({s[3] for s in ALL})
    return len(ALL), regions, fields


# ---------------------------------------------------------------- layout
def render(path):
    n, regions, fields = counts()
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 26  # margin

    # --- masthead
    y = 20
    kicker = "THE WORLD IN ONE DAY  •  EVERY STORY OF SATURDAY"
    d.text((mx, y), kicker, font=sans_b(13), fill=RED)
    d.text((W - mx - d.textlength("28 NOVEMBER 2026", font=sans_b(13)), y),
           "28 NOVEMBER 2026", font=sans_b(13), fill=RED)
    y += 18
    d.line([(mx, y), (W - mx, y)], fill=INK, width=3)
    y += 6
    d.text((mx, y), "Saturday 28 November 2026", font=serif_b(38), fill=INK)
    y += 42
    sub = "%d stories  •  %d regions  •  %d fields  —  from Tirana to Taipei" % (
        n, len(regions), len(fields))
    d.text((mx, y), sub, font=sans(15), fill=MUTED)
    y += 22
    d.line([(mx, y), (W - mx, y)], fill=RED, width=2)
    y += 8

    # --- lead row: 3 big cards
    lead_h = 150
    gap = 10
    cw = (W - 2 * mx - 2 * gap) // 3
    for i, (head, sub2, region, field, icon) in enumerate(LEADS):
        x = mx + i * (cw + gap)
        col = REGION_COLORS[region]
        d.rounded_rectangle([x, y, x + cw, y + lead_h], radius=8, fill=CARD, outline=CARD_LINE, width=1)
        d.rounded_rectangle([x, y, x + cw, y + 26], radius=8, fill=col)
        d.rectangle([x, y + 13, x + cw, y + 26], fill=col)
        d.text((x + 10, y + 5), "%s  •  %s" % (region.upper(), field.upper()),
               font=sans_b(11), fill=(255, 255, 255))
        iy = y + 34
        tile(d, x + 10, iy, 52, col, ICONS[icon])
        tx = x + 72
        tw = cw - 82
        lines = wrap(d, head, serif_b(21), tw)
        draw_lines(d, tx, iy + 2, lines, serif_b(21), INK, 24, max_lines=2, tag="lead:" + head)
        sy = y + 92
        slines = wrap(d, sub2, sans(13), cw - 20)
        draw_lines(d, x + 10, sy, slines, sans(13), (52, 48, 40), 16, max_lines=3, tag="lead-sub:" + head)
    y += lead_h + 8

    # --- strip: 5 columns, headline only (subs did not fit the 78px card)
    strip_h = 94
    scw = (W - 2 * mx - 4 * gap) // 5
    d.text((mx, y), "ALSO TODAY", font=sans_b(12), fill=RED)
    y += 16
    for i, (head, sub2, region, field, icon) in enumerate(STRIP):
        x = mx + i * (scw + gap)
        col = REGION_COLORS[region]
        d.rounded_rectangle([x, y, x + scw, y + strip_h - 16], radius=6, fill=CARD, outline=CARD_LINE, width=1)
        tile(d, x + 8, y + 6, 22, col, ICONS[icon])
        d.text((x + 36, y + 10), region.upper(), font=sans_b(10), fill=col)
        lines = wrap(d, head, sans_b(13), scw - 16)
        draw_lines(d, x + 8, y + 32, lines, sans_b(13), INK, 15, max_lines=3, tag="strip:" + head)
    y += strip_h

    # --- grid: 4 cols x 8 rows; card fits icon(22) + headline(2 lines) + sub(1 line)
    cols, rows = 4, 8
    gx, gy = mx, y + 6
    gw = (W - 2 * mx - (cols - 1) * gap) // cols
    gh = (H - 30 - gy - (rows - 1) * 5) // rows
    for idx, (head, sub2, region, field, icon) in enumerate(GRID):
        r, c = divmod(idx, cols)
        x = gx + c * (gw + gap)
        yy = gy + r * (gh + 5)
        col = REGION_COLORS[region]
        d.rounded_rectangle([x, yy, x + gw, yy + gh], radius=5, fill=CARD, outline=CARD_LINE, width=1)
        tile(d, x + 5, yy + 5, 22, col, ICONS[icon])
        d.text((x + 32, yy + 9), region.upper(), font=sans_b(9), fill=col)
        lines = wrap(d, head, sans_b(13), gw - 10)
        ly = yy + 29
        draw_lines(d, x + 5, ly, lines, sans_b(13), INK, 14, max_lines=2, tag="grid:" + head)
        slines = wrap(d, sub2, sans(10), gw - 10)
        draw_lines(d, x + 5, ly + min(len(lines), 2) * 14 + 2, slines, sans(10), MUTED, 12,
                   max_lines=1, tag="grid-sub:" + head)

    # --- footer
    fy = H - 24
    d.line([(mx, fy - 5), (W - mx, fy - 5)], fill=RULE, width=1)
    foot = ("All events of Saturday 28 November 2026  •  Sources: AP, Reuters, BBC, AFP, EFE  •  "
            "Drawn in code — no photographs")
    d.text((mx, fy), foot, font=sans(10), fill=MUTED)

    img.save(path, format="PNG", optimize=True)
    return n, len(regions), len(fields)


if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    n, nr, nf = render(out)
    print("stories=%d regions=%d fields=%d" % (n, nr, nf))
    print("overflows=%d" % len(OVERFLOWS))
    for o in OVERFLOWS:
        print("OVERFLOW:", o)
