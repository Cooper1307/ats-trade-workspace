"""Enlarge the M5 pair composite and measure bore/OD identity per render.

The steel run across the centre row, divided by the wheel height, is the
bore-to-outer-diameter ratio. It holds across camera angle along that axis, so
it separates "same part, new angle" from "different part".
"""
import os
from PIL import Image

OUT = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\03_PU承载轮_80x75-6204\03_产出\图位"
MEDIA = r"D:\MyData\projects\01-活跃项目\07_外贸业务\media-output"
CUT = 246
join = os.path.join


def bbox(img):
    m = img.convert("L").point(lambda v: 0 if v >= CUT else 255)
    return m.getbbox()


def bore_ratio(img):
    """Widest non-cream run on the centre row, over subject height."""
    b = bbox(img)
    y = (b[1] + b[3]) // 2
    px = img.load()
    runs = []
    cur = 0
    for x in range(b[0], b[2]):
        r, g, bl = px[x, y]
        cream = abs(r - g) <= 26 and r > 150 and bl > 120
        if not cream:
            cur += 1
        else:
            if cur:
                runs.append(cur)
            cur = 0
    if cur:
        runs.append(cur)
    if not runs:
        return None
    return round(max(runs) / float(b[3] - b[1]), 4)


def rebuild_pair():
    a = Image.open(join(MEDIA, "img-mw0hk148-b830eb11.png")).convert("RGB")
    b = Image.open(join(MEDIA, "img-mw0hk18g-e9fb19b4.png")).convert("RGB")
    canvas = Image.new("RGB", (2000, 2000), (255, 255, 255))
    target = 830
    places = [(120, 620), (1050, 560)]
    for im, (px, py) in zip((a, b), places):
        sb = bbox(im)
        crop = im.crop((sb[0] - 10, sb[1] - 10, sb[2] + 10, sb[3] + 10))
        s = target / float(max(crop.width, crop.height))
        nw, nh = int(round(crop.width * s)), int(round(crop.height * s))
        canvas.paste(crop.resize((nw, nh), Image.LANCZOS), (px, py))
    p2 = join(OUT, "ATS-PUW8075-6204_主图05_成对_v1.png")
    canvas.save(p2, "PNG", optimize=True)
    canvas.resize((1000, 1000), Image.LANCZOS).save(
        join(OUT, "ATS-PUW8075-6204_主图05_成对_v1_1000.png"), "PNG", optimize=True)
    print("M5 rebuilt subject_px=", target, "files ok")


def report():
    names = [
        ("M1 v1", "ATS-PUW8075-6204_主图01_白底正面_v1.png"),
        ("M1 v2", "ATS-PUW8075-6204_主图01_白底正面_v2.png"),
        ("M2 45", "ATS-PUW8075-6204_主图02_45度_v1.png"),
        ("M3 bore", "ATS-PUW8075-6204_主图03_内孔_v1.png"),
    ]
    for label, f in names:
        im = Image.open(join(OUT, f)).convert("RGB")
        b = bbox(im)
        print("%-8s bore/OD=%.4f  bbox=%s  aspect=%.4f" % (
            label, bore_ratio(im), b, (b[2] - b[0]) / float(b[3] - b[1])))


rebuild_pair()
report()
