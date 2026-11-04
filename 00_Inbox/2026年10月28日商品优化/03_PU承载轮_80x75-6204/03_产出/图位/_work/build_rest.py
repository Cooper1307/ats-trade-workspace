"""Deterministic slots: M5 pair composite, D1 specification sheet, D3 detail crop.

No image model here, so the wheel pixels from the de-branded photographs are
copied unchanged. Only placement, scaling and vector text are generated.
"""
import os
from PIL import Image, ImageDraw, ImageFont

WORK = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\03_PU承载轮_80x75-6204\03_产出\图位\_work"
OUT = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\03_PU承载轮_80x75-6204\03_产出\图位"
MEDIA = r"D:\MyData\projects\01-活跃项目\07_外贸业务\media-output"
CUT = 246
F = "C:\\Windows\\Fonts\\"
join = os.path.join


def white_canvas():
    return Image.new("RGB", (2000, 2000), (255, 255, 255))


def subject_box(img):
    m = img.convert("L").point(lambda v: 0 if v >= CUT else 255)
    return m.getbbox()


def font(bold, size):
    return ImageFont.truetype(F + ("arialbd.ttf" if bold else "arial.ttf"), size)


def save_pair(img, stem):
    p2 = join(OUT, stem + ".png")
    img.save(p2, "PNG", optimize=True)
    small = img.resize((1000, 1000), Image.LANCZOS)
    p1 = join(OUT, stem + "_1000.png")
    small.save(p1, "PNG", optimize=True)
    print("%s  2000=%.2fMB  1000=%.2fMB  corner=%s" % (
        stem, os.path.getsize(p2) / 1048576.0, os.path.getsize(p1) / 1048576.0,
        img.getpixel((3, 3))))


def m5_pair():
    a = Image.open(os.path.join(MEDIA, "img-mw0hk148-b830eb11.png")).convert("RGB")
    b = Image.open(os.path.join(MEDIA, "img-mw0hk18g-e9fb19b4.png")).convert("RGB")
    canvas = white_canvas()
    target = 780
    places = [(150, 560), (1070, 660)]
    for im, (px, py) in zip((a, b), places):
        box = subject_box(im)
        crop = im.crop((box[0] - 12, box[1] - 12, box[2] + 12, box[3] + 12))
        scale = target / float(max(crop.width, crop.height))
        nw, nh = int(round(crop.width * scale)), int(round(crop.height * scale))
        canvas.paste(crop.resize((nw, nh), Image.LANCZOS), (px, py))
    save_pair(canvas, "ATS-PUW8075-6204_主图05_成对_v1")


def d3_detail():
    a = Image.open(os.path.join(MEDIA, "img-mw0hk18g-e9fb19b4.png")).convert("RGB")
    box = subject_box(a)
    cx = (box[0] + box[2]) // 2
    cy = (box[1] + box[3]) // 2
    side = 430
    crop = a.crop((cx - side, cy - side, cx + side, cy + side))
    save_pair(crop.resize((2000, 2000), Image.LANCZOS), "ATS-PUW8075-6204_详情D3_细节_v1")
    return crop.size



ROWS = [
    ("Product", "Polyurethane Load Wheel"),
    ("Part code", "ATS-PUW8075-6204"),
    ("Tread", "Polyurethane"),
    ("Inner hub", "Steel, bonded to tread"),
    ("Bearing seat", "6204 (20 x 47 x 14 mm)"),
    ("Outer diameter", "To be measured"),
    ("Width", "To be measured"),
    ("Application", "Electric pallet trucks / stackers"),
]


def d1_spec():
    img = white_canvas()
    d = ImageDraw.Draw(img)
    m = 140
    accent = (218, 41, 28)
    black = (0, 0, 0)
    grey = (102, 102, 102)
    d.text((m, 150), "SPECIFICATIONS", font=font(True, 96), fill=black)
    d.rectangle([m, 292, m + 430, 302], fill=accent)
    top = 420
    row = 148
    col = m + 640
    for i, (k, v) in enumerate(ROWS):
        y = top + i * row
        d.text((m, y), k, font=font(True, 54), fill=grey)
        d.text((col, y), v, font=font(False, 54), fill=black)
        d.line([(m, y + 104), (2000 - m, y + 104)], fill=(222, 222, 222), width=2)
    d.text((m, top + len(ROWS) * row + 40),
           "Blank values are pending caliper measurement.",
           font=font(False, 44), fill=grey)
    d.text((m, top + len(ROWS) * row + 108),
           "ATS International Trading  -  Part ATS-PUW8075-6204",
           font=font(False, 44), fill=grey)
    save_pair(img, "ATS-PUW8075-6204_详情D1_参数图_v1")


def m2_m3_m4_d4():
    jobs = [
        ("ATS-PUW8075-6204_主图02_45度_v1", "img-mw0i88ar-ef475c29.png"),
        ("ATS-PUW8075-6204_主图03_内孔_v1", "img-mw0i8h9s-53b353c9.png"),
        ("ATS-PUW8075-6204_主图04_轮面_v1", "img-mw0i8lx3-215a8c54.png"),
        ("ATS-PUW8075-6204_详情D4_场景_v1", "img-mw0i8oo6-c627b7f8.png"),
    ]
    for stem, fname in jobs:
        img = Image.open(join(MEDIA, fname)).convert("RGB")
        if img.size != (2000, 2000):
            img = img.resize((2000, 2000), Image.LANCZOS)
        save_pair(img, stem)


def main():
    m5_pair()
    d3_detail()
    d1_spec()
    m2_m3_m4_d4()


if __name__ == "__main__":
    main()
