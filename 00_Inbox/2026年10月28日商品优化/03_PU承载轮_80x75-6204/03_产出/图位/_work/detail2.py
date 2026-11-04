"""Two more detail images from pixels and public standards only.

D6: annotated structure view. Anchor points are located by sampling real pixels
(cream / steel / dark bore), not guessed.
D7: 6204 bearing fitment card. The 20 x 47 x 14 mm set is the public 6204
standard, drawn as a labelled schematic, marked as schematic.
"""
import os
from PIL import Image, ImageDraw, ImageFont

OUT = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\03_PU承载轮_80x75-6204\03_产出\图位"
MEDIA = r"D:\MyData\projects\01-活跃项目\07_外贸业务\media-output"
FDIR = "C:\\Windows\\Fonts" + os.sep
CUT = 246
BLACK = (0, 0, 0)
GREY = (102, 102, 102)
ACCENT = (218, 41, 28)


def P(base, name):
    return base + os.sep + name


def fnt(bold, size):
    return ImageFont.truetype(FDIR + ("arialbd.ttf" if bold else "arial.ttf"), size)


def box_of(img):
    m = img.convert("L").point(lambda v: 0 if v >= CUT else 255)
    return m.getbbox()


def is_cream(px, x, y):
    r, g, b = px[x, y]
    return abs(r - g) <= 26 and r > 150 and b > 120 and (r + g + b) < 730


def is_steel(px, x, y):
    r, g, b = px[x, y]
    return r >= g and (r - b) > 12 and 90 < r < 215 and abs(r - g) < 45


def find_anchor(px, box, test, x_range, y_range):
    """First pixel inside the ranges that satisfies test, scanned in a spiral
    of centre-out rows so the hit sits on the visible band, not noise."""
    for step in range(0, 260, 3):
        for y in range(y_range[0], y_range[1], 5):
            for x in (x_range[0] + step, x_range[1] - step):
                if box[0] < x < box[2] and box[1] < y < box[3] and test(px, x, y):
                    return (x, y)
    return None


LABELS = [
    ("Steel hub and bearing race", (1000, 470), (150, 250)),
    ("Bore for 6204 bearing", (1030, 700), (1520, 330)),
    ("Polyurethane tread band", (1000, 1420), (1180, 1810)),
    ("PU bonded to steel", (700, 560), (150, 780)),
]


def build_d6():
    src = Image.open(P(MEDIA, "img-mw0hk18g-e9fb19b4.png")) if False else Image.open
    src = Image.open(P(MEDIA, "img-mw0hk18g-e9fb19b4.png")).convert("RGB")
