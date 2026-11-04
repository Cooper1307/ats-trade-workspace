"""D6 annotated structure view and D7 6204 fitment card.

Every callout anchor is asserted against the pixel it points at before it is
drawn, so a mislabelled part fails instead of shipping.
"""
import os
from PIL import Image, ImageDraw, ImageFont

OUT = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\03_PU承载轮_80x75-6204\03_产出\图位"
FDIR = "C:\\Windows\\Fonts" + os.sep
BLACK = (0, 0, 0)
GREY = (102, 102, 102)
ACCENT = (218, 41, 28)


def P(base, name):
    return base + os.sep + name


def fnt(bold, size):
    face = "arialbd.ttf" if bold else "arial.ttf"
    return ImageFont.truetype(FDIR + face, size)


def kind(px, x, y):
    r, g, b = px[x, y]
    if min(r, g, b) >= 246:
        return "white"
    if (r + g + b) < 330:
        return "dark"
    if abs(r - g) <= 26 and r > 150 and b > 120 and (r + g + b) < 730:
        return "cream"
    return "steel"


CALLS = [
    ("Steel hub", (1000, 380), "steel", (1330, 250), "left"),
    ("Bore for 6204 bearing", (760, 640), "dark", (150, 470), "left"),
    ("Polyurethane tread band", (1000, 1250), "cream", (1210, 1600), "left"),
]


def build_d6():
    img = Image.open(P(OUT, "ATS-PUW8075-6204_主图01_白底正面_v2.png")).convert("RGB")
    px = img.load()
    for label, (ax, ay), want, _, _ in CALLS:
        got = kind(px, ax, ay)
        if got != want:
            raise SystemExit("anchor %s at %s reads %s, expected %s" % (label, (ax, ay), got, want))
    d = ImageDraw.Draw(img)
    d.text((150, 105), "STRUCTURE", font=fnt(True, 88), fill=BLACK)
    d.rectangle([150, 236, 560, 246], fill=ACCENT)
    for label, (ax, ay), _want, (tx, ty), _a in CALLS:
        d.line([(ax, ay), (tx + 10, ty + 26)], fill=BLACK, width=4)
        d.ellipse([ax - 11, ay - 11, ax + 11, ay + 11], fill=ACCENT, outline=(255, 255, 255), width=3)
        tw = d.textlength(label, font=fnt(True, 46))
        pad = 18
        d.rectangle([tx, ty, tx + tw + pad * 2, ty + 64], fill=(255, 255, 255), outline=BLACK, width=3)
        d.text((tx + pad, ty + 9), label, font=fnt(True, 46), fill=BLACK)
    d.text((150, 1885), "Drawing is to scale only as photographed - no dimensions are implied.",
           font=fnt(False, 36), fill=GREY)
    img.save(P(OUT, "ATS-PUW8075-6204_详情D6_结构标注_v1.png"), "PNG", optimize=True)
    img.resize((1000, 1000), Image.LANCZOS).save(P(OUT, "ATS-PUW8075-6204_详情D6_结构标注_v1_1000.png"), "PNG", optimize=True)
    print("D6 ok; anchors verified:", [kind(px, c[1][0], c[1][1]) for c in CALLS])


if __name__ == "__main__":
    build_d6()
