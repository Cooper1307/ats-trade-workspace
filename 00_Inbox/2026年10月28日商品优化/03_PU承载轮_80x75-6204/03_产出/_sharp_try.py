# -*- coding: utf-8 -*-
import sys, os
from importlib import import_module

sys.stdout.reconfigure(encoding="utf-8")
IM = import_module("PIL.Image")
IF = import_module("PIL.ImageFilter")

PRO = "D:\\MyData\\projects\\01-活跃项目\\07_外贸业务\\00_Inbox\\2026年10月28日商品优化\\03_PU承载轮_80x75-6204\\03_产出"
PIC = PRO + "\\图位"
NAME = "ATS-PUW8075-6204_详情D3_细节_v1.png"


def edge_stats(im):
    g = im.convert("L")
    w, h = g.size
    core = g.crop((int(w * 0.3), int(h * 0.3), int(w * 0.7), int(h * 0.7)))
    px = list(core.filter(IF.FIND_EDGES()).get_flattened_data())
    mean = sum(px) / len(px)
    var = sum((v - mean) ** 2 for v in px) / len(px)
    return round(mean, 2), round(var, 1)


src = IM.open(PIC + "\\" + NAME).convert("RGB")
before = edge_stats(src)

cand = []
for radius in (2.0, 3.0):
    for percent in (80, 130, 180):
        for thr in (2, 3):
            out = src.filter(IF.UnsharpMask(radius=radius, percent=percent, threshold=thr))
            cand.append(((radius, percent, thr), edge_stats(out), out))

cand.sort(key=lambda c: -c[1][0])
print("before:", before)
print("")
print("%-18s %-16s %s" % ("r/percent/thr", "边缘均值 方差", "增益"))
for p, st, _ in cand:
    gain = round((st[0] - before[0]) / before[0] * 100, 1)
    print("%-18s %-16s %+5.1f%%" % (str(p), str(st), gain))

safe = None
for p, st, img in cand:
    if p[2] >= 3 and p[1] <= 180:
        safe = (p, st, img)
        break
p, st, img = safe
out_name = PIC + "\\" + NAME.replace("_v1.png", "_v1_锐化.png")
img.save(out_name, "PNG", optimize=True)
small = img.resize((1000, 1000), IM.LANCZOS)
small.save(PIC + "\\" + NAME.replace("_v1.png", "_v1_锐化_1000.png"), "PNG", optimize=True)

crop = (int(src.width * 0.42), int(src.height * 0.20), int(src.width * 0.72), int(src.height * 0.52))
a = src.crop(crop).resize((700, 746))
b = img.crop(crop).resize((700, 746))
pair = IM.new("RGB", (1412, 746), (255, 0, 255))
pair.paste(a, (0, 0))
pair.paste(b, (712, 0))
pair.save(PRO + "\\_sharp_pair_D3.png")
print("")
print("chosen:", p, "after:", st, "saved:", os.path.basename(out_name))

