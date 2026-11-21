#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""工厂打样版 → 中文标注版（一次性 · 2026-11-12）。

源件：00_Inbox/20261112_ATS_CNC打样图纸_工厂版/
      ATS_CNC_销轴锥套三件_打样图纸_20261112.pdf（已过门禁的工厂版）
成品：同目录 ATS_CNC_销轴锥套三件_打样图纸_中文版_20261112.pdf

只做一件事：把图面三处西语零件名（StylusBT 自定义编码，文本层为乱码）
按坐标物理擦除后回填中文 + 英文术语对照，便于国内工厂核对。

 1. PASADOR           → 1. 销轴 PIN
 2. BUJE CÓNICO       → 2. 锥套 TAPER BUSH
 3. UNIÓN DE PIEZAS   → 3. 装配件 ASSEMBLY

不动：尺寸/公差/线稿/3D 视图/图框编号、标题栏国际通用英文标签、
      ATS 法定英文名与 Cooper 联系方式、出图日期、买家项目名（已擦除状态）。
不新增：图号、标题、材质、数量、任何技术承诺。
"""
from __future__ import annotations

import sys
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "00_Inbox" / "20261112_ATS_CNC打样图纸_工厂版"
SRC = OUT_DIR / "ATS_CNC_销轴锥套三件_打样图纸_20261112.pdf"
DST = OUT_DIR / "ATS_CNC_销轴锥套三件_打样图纸_中文版_20261112.pdf"
FONT = r"C:\Windows\Fonts\simhei.ttf"
FONT_NAME = "cnhei"

# (标签, 原文 bbox, 中文回填文本)；bbox 取自源件 get_text("blocks") 实测
ITEMS = [
    ("item1", (91.7, 121.6, 206.5, 142.7), "1. 销轴 PIN"),
    ("item2", (95.9, 330.4, 256.8, 351.5), "2. 锥套 TAPER BUSH"),
    ("item3", (93.0, 563.1, 287.8, 584.1), "3. 装配件 ASSEMBLY"),
]
FONT_SIZE = 19.0

BANNED = ["portal", "prado", "fabian", "ascender", "sugher", "centro comercial"]
KEEP = ["45.66mm", "50.66mm", "35mm", "15.68mm", "3.64mm",
        "Ø20mm", "12.32mm", "Ø14.44mm", "Ø16mm", "1/1"]
ATS_FIELDS = ["ATS INTERNATIONAL TRADING", "CooperChen",
              "+86 152 8265 1307", "cooper.c@atstrading.cn"]
CN_PROBES = ["销轴", "锥套", "装配件", "PIN", "TAPER BUSH", "ASSEMBLY"]


def build() -> Path:
    if not SRC.is_file():
        raise SystemExit(f"源件不存在：{SRC}")
    if not Path(FONT).is_file():
        raise SystemExit(f"中文字体不存在：{FONT}")

    doc = pymupdf.open(SRC)
    page = doc[0]

    # 1) 三处西语标签按坐标物理擦除（矢量文字，graphics/line-art 全保）
    for _, (x0, y0, x1, y1), _ in ITEMS:
        r = pymupdf.Rect(x0 - 3, y0 - 3, min(x1 + 12, 320), y1 + 3)
        page.add_redact_annot(r, fill=False)
    page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE,
                          graphics=pymupdf.PDF_REDACT_LINE_ART_NONE,
                          text=pymupdf.PDF_REDACT_TEXT_REMOVE)

    # 2) 嵌入中文字体并回填
    page.insert_font(fontname=FONT_NAME, fontfile=FONT)
    for _, (x0, y0, x1, y1), label in ITEMS:
        baseline = y1 - 4.5
        page.insert_text((x0, baseline), label, fontname=FONT_NAME,
                         fontsize=FONT_SIZE, color=(0, 0, 0))

    meta = doc.metadata
    meta["title"] = "ATS Custom CNC Parts Drawing (CN)"
    meta["author"] = "ATS INTERNATIONAL TRADING"
    doc.set_metadata(meta)

    doc.save(DST, garbage=4, deflate=True)
    doc.close()
    print(f"[write] {DST.name} ({DST.stat().st_size/1024:.1f} KB)")
    return DST


def verify(path: Path) -> int:
    doc = pymupdf.open(path)
    page = doc[0]
    text = page.get_text()
    blob = " ".join([text, str(path), " ".join(str(v) for v in doc.metadata.values())])
    low = blob.lower()
    fails = []

    for token in BANNED:
        if token in low:
            fails.append(f"残留买家标识：{token}")
    for token in KEEP:
        if token not in text:
            fails.append(f"技术内容丢失：{token}")
    for token in ATS_FIELDS:
        if token not in text:
            fails.append(f"ATS 冠名缺失：{token}")
    for token in CN_PROBES:
        if token not in text:
            fails.append(f"中文/术语对照缺失：{token}")

    # 三处回填区确实不再有原来的乱码西语标签
    for name, (x0, y0, x1, y1), _ in ITEMS:
        area = pymupdf.Rect(x0 - 5, y0 - 5, min(x1 + 15, 330), y1 + 5)
        chunk = page.get_text("text", clip=area)
        if "1.3$6$'25" in chunk or "%8-(" in chunk or "81,Ð1" in chunk:
            fails.append(f"{name} 原西语标签未擦净")

    if doc.page_count != 1:
        fails.append(f"页数异常：{doc.page_count}")
    visible = [x for x in page.get_images(full=True) if page.get_image_rects(x[0])]
    if len(visible) != 4:
        fails.append(f"可见位图异常：{len(visible)}（期望 4 张产品视图）")
    if len(page.get_drawings()) < 700:
        fails.append("线稿丢失")

    print(f"[verify] pages={doc.page_count} visible_images={len(visible)} "
          f"drawings={len(page.get_drawings())} chars={len(text)}")
    print("[cn labels]", [p for p in CN_PROBES if p in text])
    if fails:
        print("[FAIL]")
        for f in fails:
            print("  -", f)
        return 1
    print("[PASS] 中文标注在位、买家标识清零、技术内容完整")
    return 0


if __name__ == "__main__":
    sys.exit(verify(build()))
