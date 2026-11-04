# -*- coding: utf-8 -*-
"""Rank all delivered slots by scale-normalised detail, 2000 and 1000 together."""
import sys, os
from importlib import import_module

sys.stdout.reconfigure(encoding="utf-8")
IM = import_module("PIL.Image")
IF = import_module("PIL.ImageFilter")

PRO = "D:\\MyData\\projects\\01-活跃项目\\07_外贸业务\\00_Inbox\\2026年10月28日商品优化\\03_PU承载轮_80x75-6204\\03_产出"
PIC = PRO + "\\图位"
SNAP = ("D:\\MyData\\projects\\01-活跃项目\\07_外贸业务\\00_Inbox\\2026年10月28日商品优化"
        "\\03_PU承载轮_80x75-6204\\01_快照\\记录_PU承载轮_采集发布页_20261103_files")
BOX = 700


def subject(im):
    g = im.convert("L")
    b = g.point(lambda v: 0 if v >= 246 else 255).getbbox()
    if not b:
        b = (0, 0, g.size[0], g.size[1])
    return im.crop(b)


def energy(im):
    core = subject(im).resize((BOX, BOX), IM.LANCZOS).convert("L")
    core = core.crop((int(BOX * .3), int(BOX * .3), int(BOX * .7), int(BOX * .7)))
    px = list(core.filter(IF.FIND_EDGES()).get_flattened_data())
    m = sum(px) / len(px)
    return round(m, 2)


rows = []
for name in sorted(os.listdir(PIC)):
    if not name.endswith(".png"):
        continue
    if name.startswith("ATS-") and "_1000" not in name and "锐" not in name:
        p = PIC + "\\" + name
        im = IM.open(p).convert("RGB")
        tag = name.replace("ATS-PUW8075-6204_", "").replace(".png", "")
        rows.append((tag, im.size[0], energy(im), im))

refs = [("源图A 800 原生", SNAP + "\\H4c3c414550ee4574af85c24171fe1147M.png"),
        ("源图B 1024 原生", SNAP + "\\Hd68e1b68372d4b29843eee9999695732L.png"),
        ("源图C 1024 地面", SNAP + "\\He238e2f7e3f241d7862f61eff84fad49c.png")]

print("=== 归一化边缘均值（越高越有细节）===")
out = []
for tag, w, e, im in rows:
    out.append((e, tag, w))
for tag, p in refs:
    out.append((energy(IM.open(p).convert("RGB")), tag, IM.open(p).size[0]))

for e, tag, w in sorted(out):
    print("%6.2f  %-34s %dpx" % (e, tag, w))

print("")
print("=== 最软 3 张：轻度锐化能否救 ===")
for e, tag, w in sorted(out)[:3]:
    if not tag.startswith("ATS-"):
        continue
    im = IM.open(PIC + "\\" + tag + ".png").convert("RGB")
    mild = im.filter(IF.UnsharpMask(radius=2.0, percent=80, threshold=3))
    print("%-34s %.2f → %.2f (%+.1f%%)" % (tag, e, energy(mild), (energy(mild) - e) / e * 100))
