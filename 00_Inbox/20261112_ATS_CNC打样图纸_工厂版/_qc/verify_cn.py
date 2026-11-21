# -*- coding: utf-8 -*-
"""中文标注版全量终检（只读）。"""
import json
import os

import pymupdf

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(BASE, "ATS_CNC_销轴锥套三件_打样图纸_中文版_20261112.pdf")
QC = os.path.join(BASE, "_qc")
REG = os.path.join(os.path.dirname(BASE),
                   "20261112_Fabian_PortalDelPrado_CNC", "00_变更登记.md")

d = pymupdf.open(P)
pg = d[0]
text = pg.get_text()
blob = " ".join([text, P, " ".join(str(v) for v in d.metadata.values())]).lower()
ok = []


def chk(name, cond):
    ok.append(bool(cond))
    print(("PASS" if cond else "FAIL"), name)


chk("中文版存在", os.path.exists(P))
chk("体积 <500KB", os.path.getsize(P) < 500 * 1024)
chk("中文 3 词 + 英文对照",
    all(x in text for x in ["销轴", "锥套", "装配件", "PIN", "TAPER BUSH", "ASSEMBLY"]))
chk("买家标识清零",
    not any(x in blob for x in ["portal", "prado", "fabian", "ascender", "sugher", "centro comercial"]))
chk("西语原标签擦净",
    not any(x in text for x in ["3$6$'25", "%8-(", "81,Ð1"]))
chk("尺寸保全",
    all(x in text for x in ["45.66mm", "50.66mm", "Ø20mm", "12.32mm", "Ø14.44mm", "15.68mm"]))
chk("ATS 4 字段",
    all(x in text for x in ["ATS INTERNATIONAL TRADING", "CooperChen",
                           "+86 152 8265 1307", "cooper.c@atstrading.cn"]))
chk("线稿完整", len(pg.get_drawings()) >= 800)
chk("4 张视图 / 单页",
    len([x for x in pg.get_images(full=True) if pg.get_image_rects(x[0])]) == 4
    and len(d) == 1)
chk("门禁报告 exit0", json.load(open(os.path.join(QC, "_lint_report_cn.json"), encoding="utf-8"))["pass"])
chk("目检留证",
    os.path.exists(os.path.join(QC, "factory_cn_full.png"))
    and os.path.exists(os.path.join(QC, "cn_label_2.png")))
chk("发放说明登记中文版",
    "_中文版_20261112.pdf" in open(os.path.join(QC, "00_发放说明.md"), encoding="utf-8").read())
chk("批次登记 §八", "## 八、派生：中文标注版" in open(REG, encoding="utf-8").read())
chk("无临时残留", not any("tmp" in f.lower() and f.endswith(".pdf") for f in os.listdir(BASE)))

print()
print("TOTAL", sum(ok), "/", len(ok))
