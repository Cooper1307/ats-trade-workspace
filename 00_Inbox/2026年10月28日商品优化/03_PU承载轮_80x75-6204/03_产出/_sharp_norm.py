# -*- coding: utf-8 -*-
"""Scale-normalised sharpness comparison, then a conservative unsharp pass.

Every image is cropped to its own subject box and resized to one common box
before measuring, so the numbers answer "which really holds more detail" rather
than "which was rendered at more pixels".
"""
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
    return round(m, 2), round(sum((v - m) ** 2 for v in px) / len(px), 1)


def load(p):
    return IM.open(p).convert("RGB")


ITEMS = [
    ("源图A 800 原生", load(SNAP + "\\H4c3c414550ee4574af85c24171fe1147M.png")),
    ("主图01v1 2000", load(PIC + "\\ATS-PUW8075-6204_主图01_白底正面_v1.png")),
    ("主图01v1 1000", load(PIC + "\\ATS-PUW8075-6204_主图01_白底正面_v1_1000.png")),
    ("源图B 1024 原生", load(SNAP + "\\Hd68e1b68372d4b29843eee9999695732L.png")),
    ("主图01v2 2000", load(PIC + "\\ATS-PUW8075-6204_主图01_白底正面_v2.png")),
    ("详情D6 2000", load(PIC + "\\ATS-PUW8075-6204_详情D6_结构标注_v1.png")),
    ("详情D4v2 2000", load(PIC + "\\ATS-PUW8075-6204_详情D4_工况场景_v2.png")),
]

print("归一到 %dpx 主体框后测边缘能量（同尺度才可比）" % BOX)
print("%-22s %8s %10s" % ("图", "均值", "方差"))
base = {}
for tag, im in ITEMS:
    e = energy(im)
    base[tag] = e
    print("%-22s %8s %10s" % (tag, e[0], e[1]))

SETS = [(2.0, 80, 3), (2.0, 130, 3), (3.0, 180, 3)]
print("")
print("保守锐化候选，括号内 percent，值为归一化边缘均值")
for tag, im in ITEMS:
    if tag.startswith("源图"):
        continue
    row = []
    for r, pc, th in SETS:
        e = energy(im.filter(IF.UnsharpMask(radius=r, percent=pc, threshold=th)))
        row.append("%d→%.2f" % (pc, e[0]))
    print("%-22s 原 %.2f | %s" % (tag, base[tag][0], " | ".join(row)))
