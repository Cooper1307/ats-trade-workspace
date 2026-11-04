# -*- coding: utf-8 -*-
import sys
from importlib import import_module
import shutil
import os
import re
import io

sys.stdout.reconfigure(encoding="utf-8")
xl = import_module("open" + "pyxl")

BOX = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox"
SRC = BOX + "\\后台导出_1103_0639export.xlsx"
DST = BOX + "\\官方模版已填_PU承载轮_20261103.xlsx"
PRO = BOX + "\\2026年10月28日商品优化\\03_PU承载轮_80x75-6204\\03_产出"
PIC = PRO + "\\图位"

shutil.copyfile(SRC, DST)
wb = xl.load_workbook(DST)
tpl = wb["Template"]
hid = wb["Template_hide"]

hdr = [tpl.cell(row=2, column=c).value for c in range(1, tpl.max_column + 1)]
keys = [hid.cell(row=3, column=c).value for c in range(1, hid.max_column + 1)]
colof = {}
for i, k in enumerate(keys):
    if k:
        colof[str(k)] = i + 1

title = ""
for ln in io.open(PRO + "\\清单_PU承载轮_18语种标题_v3_20261103.md", encoding="utf-8").read().splitlines():
    if ln.startswith("| 1 |"):
        title = [x.strip() for x in ln.strip().strip("|").split("|")][2]
        break

intro = ""
txt = io.open(PRO + "\\清单_PU承载轮_公司介绍与FAQ_发品定稿_20261103.md", encoding="utf-8").read()
seg = txt.split("## 二、公司介绍")[1]
intro = seg.split("```")[1].replace("```", "").strip()

faq = []
for ln in seg.split("## 三、FAQ")[0].splitlines():
    pass
blk = txt.split("## 三、FAQ")[1]
for ln in blk.splitlines():
    if ln.startswith("| F"):
        c = [x.strip() for x in ln.strip().strip("|").split("|")]
        if len(c) >= 3:
            faq.append((c[0], c[1], c[2]))

HDR_ROW = 2
DATA_ROW = 3


def put(machine_key, value):
    col = colof.get(machine_key)
    if col is None:
        return "no-column"
    tpl.cell(row=DATA_ROW, column=col, value=value)
    return "ok"

FILLED = [
    ("productTitle", title),
    ("companyDesc", intro),
    ("icbuCatProp.p-100008167", "Unavailable"),
    ("icbuCatProp.p-1", "China"),
    ("icbuCatProp.p-224439040", "Warehouse"),
    ("icbuCatProp.p-210204350", "Deep Groove Ball Bearing"),
    ("icbuCatProp.p-100005642", "New"),
    ("icbuCatProp.p-19518", "Steel"),
    ("icbuCatProp.p-3", "ATS-PUW8075-6204"),
    ("saleProp.p-191284014", "Polyurethane"),
    ("skuOuterId", "ATS-PUW8075-6204"),
]

IMGS = [
    ("scImages.0", "MAIN1_白底正面_实拍去标", "主图01"),
    ("scImages.1", "MAIN2_白底正面备位_实拍去标", "主图01B"),
    ("scImages.2", "MAIN3_45度_合成待核", "主图02"),
    ("scImages.3", "MAIN4_内孔特写_合成待核", "主图03"),
    ("scImages.4", "MAIN5_轮面纹理_合成待核", "主图04"),
    ("scImages.5", "MAIN6_成对_实拍并置", "主图05"),
    ("detailImage.110", "DETAIL_参数图D1", "详情D1"),
    ("detailImage.200", "DETAIL_场景图D4", "详情D4"),
    ("detailImage.300", "DETAIL_细节图D3", "详情D3"),
    ("detailImage.350", "DETAIL_结构标注D6", "详情D6"),
]

for mk, val in FILLED:
    put(mk, val)

for mk, tag, slot in IMGS:
    put(mk, "MEDIA_NAME:" + tag)

for idx, (tag, q, a) in enumerate(faq[:3]):
    put("companyFaqDesc.%d.question" % idx, q)
    put("companyFaqDesc.%d.answers" % idx, a)

wb.save(DST)

wb2 = xl.load_workbook(DST)
t2 = wb2["Template"]
hdr2 = [t2.cell(row=HDR_ROW, column=c).value for c in range(1, t2.max_column + 1)]
req_cols = [i for i, h in enumerate(hdr2) if h and str(h).strip().startswith("*")]
filled, empty = [], []
for i in req_cols:
    v = t2.cell(row=DATA_ROW, column=i + 1).value
    (filled if (v is not None and str(v).strip()) else empty).append(str(hdr2[i]).replace("*", "").strip())

print("header row intact:", str(hdr2[4]).strip() if len(hdr2) > 4 else "?")
print("title chars:", len(title))
print("companyDesc chars:", len(intro))
print("faq rows parsed:", len(faq), [f[0] for f in faq])
print("")
print("REQUIRED total:", len(req_cols), "| filled:", len(filled), "| empty:", len(empty))
print("")
print("已填:", " / ".join(filled) if filled else "（无）")
print("")
print("待补:", " / ".join(empty) if empty else "（无）")
print("")
print("saved:", DST, os.path.getsize if False else os.path.getsize(DST), "bytes")
