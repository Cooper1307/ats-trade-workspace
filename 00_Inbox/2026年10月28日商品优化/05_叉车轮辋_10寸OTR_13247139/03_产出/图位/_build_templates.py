"""Build the three reusable layout templates for the forklift rim line.

T-SPEC  2000x1500  title + label/value rows
T-DIM   2000x1500  front elevation, dimension lines, unmeasured values left blank
T-DETAIL 2000x1500 three equal cells with one caption each

Only confirmed values are filled. Every unmeasured field stays an empty
placeholder, so nobody can read a guess off the image.
"""
import os
from PIL import Image, ImageDraw, ImageFont

BASE = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\05_叉车轮辋_10寸OTR_13247139\03_产出\图位"
TPL = BASE + os.sep + "版式模板"
DONE = BASE + os.sep + "03_成图"
for d in (TPL, DONE):
    os.makedirs(d, exist_ok=True)

FD = "C:\\Windows\\Fonts" + os.sep
BLACK = (17, 17, 17)
GREY = (120, 120, 120)
LINE = (208, 208, 208)
ACCENT = (218, 41, 28)
W, H = 2000, 1500
M = 150


def f(bold=False, size=48):
    return ImageFont.truetype(FD + ("arialbd.ttf" if bold else "arial.ttf"), size)


def canvas():
    img = Image.new("RGB", (W, H), (255, 255, 255))
    return img, ImageDraw.Draw(img)


def title(d, text, sub=None):
    d.text((M, 110), text, font=f(True, 92), fill=BLACK)
    d.rectangle([M, 246, M + 470, 256], fill=ACCENT)
    if sub:
        d.text((M, 292), sub, font=f(False, 44), fill=GREY)


def check(name, img):
    bb = img.convert("L").point(lambda v: 255 if v < 250 else 0).getbbox()
    print("%-26s %s  ink=%s" % (name, img.size, bb))
    return bb


def t_spec(rows, title_txt, sub, out):
    img, d = canvas()
    title(d, title_txt, sub)
    y = 430
    lab_x, val_x = M, M + 620
    for lab, val in rows:
        d.text((lab_x, y), lab, font=f(False, 46), fill=GREY)
        d.text((val_x, y - 3), val, font=f(True, 48), fill=BLACK)
        y += 96
        d.line([(lab_x, y - 24), (W - M, y - 24)], fill=LINE, width=2)
    img.save(out, "PNG", optimize=True)
    return check(os.path.basename(out), img)


def t_dim(out):
    img, d = canvas()
    title(d, "Dimensions", "Values shown only where measured. Blank = pending caliper.")
    cx, cy, r = 760, 780, 280
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=BLACK, width=5)
    d.ellipse([cx - 95, cy - 95, cx + 95, cy + 95], outline=BLACK, width=4)
    d.text((cx - 62, cy - 24), "bore", font=f(False, 36), fill=GREY)

    y = cy + r + 70
    d.line([(cx - r, y), (cx + r, y)], fill=BLACK, width=3)
    for sx in (cx - r, cx + r):
        d.line([(sx, y - 15), (sx, y + 15)], fill=BLACK, width=3)
    d.text((cx - 175, y + 24), "Overall dia.  [to measure]", font=f(False, 40), fill=BLACK)

    rx = cx + r + 70
    d.line([(rx, cy - r), (rx, cy + r)], fill=BLACK, width=3)
    for sy in (cy - r, cy + r):
        d.line([(rx - 16, sy), (rx + 16, sy)], fill=BLACK, width=3)
    d.text((rx + 34, cy - 46), "Rim width\n[to measure]", font=f(False, 40), fill=BLACK)

    d.text((M, 1300), "Confirmed: rim diameter 10 in, sizes 5.00-10 / 6.50-10.",
           font=f(False, 42), fill=BLACK)
    d.text((M, 1360), "Hole count, bolt circle and rim width are not measured, so no number is printed here.",
           font=f(False, 42), fill=BLACK)
    d.text((M, 1432), "Schematic outline only - not a production drawing. Add bolt holes only after the flange is photographed.",
           font=f(False, 36), fill=GREY)
    img.save(out, "PNG", optimize=True)
    return check(os.path.basename(out), img)


def t_detail(captions, out):
    img, d = canvas()
    title(d, "Details")
    top, bot = 400, 1230
    gap = 40
    cw = (W - 2 * M - 2 * gap) / 3
    for i, cap in enumerate(captions):
        x0 = int(M + i * (cw + gap))
        x1 = int(x0 + cw)
        d.rectangle([x0, top, x1, bot], outline=LINE, width=3)
        cx = (x0 + x1) // 2
        d.text((cx - 120, (top + bot) // 2 - 30), "PHOTO SLOT",
               font=f(True, 40), fill=(200, 200, 200))
        d.text((x0, bot + 40), cap, font=f(False, 42), fill=BLACK)
    d.text((M, H - 120), "Drop the photographed crop into each cell; keep all three at the same scale and light temperature.",
           font=f(False, 38), fill=GREY)
    img.save(out, "PNG", optimize=True)
    return check(os.path.basename(out), img)


RIM_ROWS = [
    ("Product", "Steel Forklift Rim"),
    ("Rim Diameter", "10 inch"),
    ("Rim Size", "5.00-10 / 6.50-10"),
    ("Material", "Steel"),
    ("Rated Load", "1000 kg per rim"),
    ("Sold As", "One piece"),
]

if __name__ == "__main__":
    t_spec(RIM_ROWS, "Specifications", None, DONE + os.sep + "D1_spec_2000x1500.png")
    t_spec(RIM_ROWS, "T-SPEC Layout", "Title + label / value rows. Swap rows and values per product.",
           TPL + os.sep + "T-SPEC_layout_2000x1500.png")
    t_dim(TPL + os.sep + "T-DIM_layout_2000x1500.png")
    t_detail(["Mounting face", "Weld and finish", "Bolt hole detail"],
             TPL + os.sep + "T-DETAIL_layout_2000x1500.png")
    print("sizes:")
    for folder in (TPL, DONE):
        for n in sorted(os.listdir(folder)):
            print("   ", folder.split(os.sep)[-1] + os.sep + n,
                  round(os.path.getsize(folder + os.sep + n) / 1048576.0, 2), "MB")
