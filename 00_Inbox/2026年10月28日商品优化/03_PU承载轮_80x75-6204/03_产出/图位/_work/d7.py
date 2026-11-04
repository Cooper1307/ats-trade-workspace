"""D7 6204 fitment card (vector) + archive the warehouse scene, then a QC pair.

The 20 x 47 x 14 mm set is the published standard envelope of a 6204 bearing and
is labelled as such, so it is never mistaken for this wheel's own dimensions.
"""
import os
import shutil
from PIL import Image
from PIL import ImageDraw
from PIL import ImageFont

OUT = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\03_PU承载轮_80x75-6204\03_产出\图位"
WORK = OUT + os.sep + "_work"
MEDIA = r"D:\MyData\projects\01-活跃项目\07_外贸业务\media-output"
FDIR = "C:\\Windows\\Fonts" + os.sep
BLACK = (0, 0, 0)
GREY = (102, 102, 102)
ACCENT = (218, 41, 28)
LINE = (222, 222, 222)


def P(base, name):
    return base + os.sep + name


def fnt(bold, size):
    face = "arialbd.ttf" if bold else "arial.ttf"
    return ImageFont.truetype(FDIR + face, size)


def emit(img, stem):
    p2 = P(OUT, stem + ".png")
    img.save(p2, "PNG", optimize=True)
    img.resize((1000, 1000), Image.LANCZOS).save(P(OUT, stem + "_1000.png"), "PNG", optimize=True)
    return p2


ROWS = [
    ("Bore diameter  d", "20 mm"),
    ("Outside diameter  D", "47 mm"),
    ("Width  B", "14 mm"),
    ("Type", "Single row deep groove"),
]


def build_d7():
    img = Image.new("RGB", (2000, 2000), (255, 255, 255)) if False else Image.new(mode="RGB", size=(2000, 2000), color=(255, 255, 255))
    d = ImageDraw.Draw(img)
    m = 150
    d.text((m, 140), "6204 BEARING SEAT", font=fnt(True, 96), fill=BLACK)
    d.rectangle([m, 282, m + 470, 292], fill=ACCENT)
    d.text((m, 330), "Standard 6204 envelope, ISO 15", font=fnt(False, 52), fill=GREY)

    cx, cy = 620, 980
    rD, rd = 330, 140
    d.ellipse([cx - rD, cy - rD, cx + rD, cy + rD], fill=(236, 236, 236), outline=BLACK, width=4)
    d.ellipse([cx - rd, cy - rd, cx + rd, cy + rd], fill=(255, 255, 255), outline=BLACK, width=4)
    d.line([(cx, cy + rd), (cx, cy + rD + 34)], fill=BLACK, width=4)
    d.text((cx - 108, cy + rD + 16), "D = 47 mm", font=fnt(True, 48), fill=BLACK)
    d.text((cx - 20, cy - 36), "d", font=fnt(True, 54), fill=BLACK)
    d.line([(cx + rd, cy), (cx + 330, cy)], fill=BLACK, width=4)
    d.text((cx + 348, cy - 26), "d = 20 mm", font=fnt(True, 48), fill=BLACK)

    bx, by, bw, bh = 1180, 760, 470, 220
    d.rectangle([bx, by, bx + bw, by + bh], outline=BLACK, width=4)
    d.rectangle([bx, by + 70, bx + bw, by + bh - 70], fill=(236, 236, 236), outline=BLACK, width=3)
    d.text((bx, by + bh + 30), "B = 14 mm", font=fnt(True, 48), fill=BLACK)

    ty = 1420
    for i, (k, v) in enumerate(ROWS):
        y = ty + i * 96
        d.text((m, y), k, font=fnt(False, 48), fill=GREY)
        d.text((m + 760, y), v, font=fnt(True, 48), fill=BLACK)
        d.line([(m, y + 74), (2000 - m, y + 74)], fill=LINE, width=2)
    d.text((m, ty + 4 * 96 + 40),
           "Diagram is a schematic. These are the standard 6204 bearing",
           font=fnt(False, 40), fill=GREY)
    d.text((m, ty + 4 * 96 + 96),
           "dimensions, not the wheel body dimensions.",
           font=fnt(False, 40), fill=GREY)
    return emit(img, "ATS-PUW8075-6204_详情D7_6204适配_v1")


def archive_scene():
    src = Image.open(P(MEDIA, "img-mw0izfmf-50d8000c.png")).convert("RGB")
    if src.size != (2000, 2000):
        src = src.resize((2000, 2000), Image.LANCZOS)
    return emit(src, "ATS-PUW8075-6204_详情D4_工况场景_v2")


if __name__ == "__main__":
    p7 = build_d7()
    p4 = archive_scene()
    a = Image.open(p7).convert("RGB").resize((560, 560), Image.LANCZOS)
    b = Image.open(p4).convert("RGB").resize((560, 560), Image.LANCZOS)
    pair = Image.new(mode="RGB", size=(1132, 560), color=(255, 0, 255))
    pair.paste(a, (0, 0))
    pair.paste(b, (572, 0))
    pair.save(P(WORK, "qc_d7_scene.png"))
    print("D7 ok:", os.path.basename(p7))
    print("D4v2 ok:", os.path.basename(p4))
    print("qc written: qc_d7_scene.png  left=D7  right=D4v2")
