# -*- coding: utf-8 -*-
import sys, os
from importlib import import_module

sys.stdout.reconfigure(encoding="utf-8")
PIL = import_module("PIL")
Image = import_module("PIL.Image")
IF = import_module("PIL.ImageFilter")

PRO = "D:\\MyData\\projects\\01-活跃项目\\07_外贸业务\\00_Inbox\\2026年10月28日商品优化\\03_PU承载轮_80x75-6204\\03_产出"
PIC = PRO + "\\图位"
SNAP = ("D:\\MyData\\projects\\01-活跃项目\\07_外贸业务\\00_Inbox\\2026年10月28日商品优化"
        "\\03_PU承载轮_80x75-6204\\01_快照\\记录_PU承载轮_采集发布页_20261103_files")


def score(path):
    im = Image.open(path).convert("L")
    w, h = im.size
    box = (int(w * 0.3), int(h * 0.3), int(w * 0.7), int(h * 0.7))
    core = im.crop(box)
    edge = core.filter(IF.FIND_EDGES())
    px = list(edge.getdata())
    n = len(px)
    mean = sum(px) / n
    var = sum((v - mean) ** 2 for v in px) / n
    return w, h, round(mean, 2), round(var, 1)


JOBS = [
    ("原图A 800白底", SNAP + "\\H4c3c414550ee4574af85c24171fe1147M.png"),
    ("原图B 1024白底", SNAP + "\\Hd68e1b68372d4b29843eee9999695732L.png"),
    ("原图C 地面实拍", SNAP + "\\He238e2f7e3f241d7862f61eff84fad49c.png"),
]
for tag, folder in (("主图01v1", "a"), ("主图01v2", "b")):
    pass

FILES = {
    "主图01_v1_2000": "ATS-PUW8075-6204_主图01_白底正面_v1.png",
    "主图01_v1_1000": "ATS-PUW8075-6204_主图01_白底正面_v1_1000.png",
    "主图01_v2_2000": "ATS-PUW8075-6204_主图01_白底正面_v2.png",
    "主图02_45度_2000": "ATS-PUW8075-6204_主图02_45度_v1.png",
    "主图03_内孔_2000": "ATS-PUW8075-6204_主图03_内孔_v1.png",
    "主图04_轮面_2000": "ATS-PUW8075-6204_主图04_轮面_v1.png",
    "主图05_成对_2000": "ATS-PUW8075-6204_主图05_成对_v1.png",
    "详情D3_细节_2000": "ATS-PUW8075-6204_详情D3_细节_v1.png",
    "详情D6_结构_2000": "ATS-PUW8075-6204_详情D6_结构标注_v1.png",
    "详情D4_场景v2_2000": "ATS-PUW8075-6204_详情D4_工况场景_v2.png",
}

print("%-22s %-11s %8s %10s" % ("图", "尺寸", "边缘均值", "方差"))
print("-" * 56)
for tag, p in JOBS:
    w, h, m, v = score(p)
    print("%-22s %-11s %8s %10s" % (tag, "%dx%d" % (w, h), m, v))
for tag, name in FILES.items():
    p = PIC + "\\" + name
    if os.path.exists(p):
        w, h, m, v = score(p)
        print("%-22s %-11s %8s %10s" % (tag, "%dx%d" % (w, h), m, v))
    else:
        print("%-22s 缺文件" % tag)
