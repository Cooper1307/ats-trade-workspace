#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""买家来图 → 第三方工厂打样版（一次性 · 2026-11-12）。

依据 asset-desensitization-preflight §4：对内转发买家来图，物理裁掉
「能反查买家」的项目名/地标，只留 ATS 冠名与技术内容。

源件：00_Inbox/20261112_Fabian_PortalDelPrado_CNC/03_产出/
      图纸_PortalDelPrado_销轴锥套三件_CNC_20261112.pdf（已脱敏身份层的 ATS 版）
成品：00_Inbox/20261112_ATS_CNC打样图纸_工厂版/ATS_CNC_销轴锥套三件_打样图纸_20261112.pdf

处置（只删，不新增任何技术数据/图号/日期）：
  1. 大标题 CENTRO COMERCIAL PORTAL DEL PRADO（StylusBT 37.9pt）物理擦除；
  2. 标题栏 Title 格 CC PORTAL DEL PRADO（ArialMT 16.7pt）物理擦除；
  3. 输出路径与文件名完全中性，不含 Fabian / Portal / Prado；
  4. 元数据保留 ATS 冠名，清 title 内可能的项目名。

保留：全部尺寸公差、线稿、3D 视图、西语零件名（通用机械术语，非买家身份）、
      ATS 抬头与 Cooper 联系方式（委托方，便于工厂对接工艺）、
      原始 creationDate（不伪造）。
"""
from __future__ import annotations

import sys
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[2]
SRC = (ROOT / "00_Inbox" / "20261112_Fabian_PortalDelPrado_CNC" / "03_产出"
       / "图纸_PortalDelPrado_销轴锥套三件_CNC_20261112.pdf")
OUT_DIR = ROOT / "00_Inbox" / "20261112_ATS_CNC打样图纸_工厂版"
DST = OUT_DIR / "ATS_CNC_销轴锥套三件_打样图纸_20261112.pdf"

# 需物理擦除的矩形（文字 bbox + 小余量；都是矢量文字，不是位图水印）
# 大标题 bbox (271.2,52.8,978.4,90.7)；Title 值 bbox (819.2,754.0,985.7,770.7)
ERASE = [
    ("project_title_banner", (265.0, 48.0, 985.0, 96.0)),
    ("titleblock_title_value", (815.0, 750.5, 990.0, 774.0)),
]

# 工厂版仍不得出现的买家标识（含大小写变体）
BANNED = ["portal", "prado", "fabian", "ascender", "sugher",
          "centro comercial", "cc portal"]
# 技术内容保全探针（源件文本层可抽取的部分）
KEEP = ["45.66mm", "50.66mm", "35mm", "15.68mm", "3.64mm",
        "Ø20mm", "12.32mm", "Ø14.44mm", "Ø16mm"]
ATS_FIELDS = ["ATS INTERNATIONAL TRADING", "CooperChen",
              "+86 152 8265 1307", "cooper.c@atstrading.cn"]


def build() -> Path:
    if not SRC.is_file():
        raise SystemExit(f"源件不存在：{SRC}")
    doc = pymupdf.open(SRC)
    page = doc[0]
    before_chars = len(page.get_text())

    for name, rect in ERASE:
        page.add_redact_annot(pymupdf.Rect(*rect), fill=False)
    page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE,
                          graphics=pymupdf.PDF_REDACT_LINE_ART_NONE,
                          text=pymupdf.PDF_REDACT_TEXT_REMOVE)

    meta = doc.metadata
    meta["title"] = "ATS Custom CNC Parts Drawing"
    meta["author"] = "ATS INTERNATIONAL TRADING"
    meta["creator"] = "ATS"
    meta["producer"] = "ATS"
    doc.set_metadata(meta)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    doc.save(DST, garbage=4, deflate=True)
    doc.close()
    print(f"[write] {DST} ({DST.stat().st_size/1024:.1f} KB) "
          f"before_chars={before_chars}")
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
    if doc.page_count != 1:
        fails.append(f"页数异常：{doc.page_count}")
    visible = [x for x in page.get_images(full=True) if page.get_image_rects(x[0])]
    if len(visible) != 4:
        fails.append(f"可见位图异常：{len(visible)}（期望 4 张产品视图）")
    if page.get_drawings() == []:
        fails.append("线稿丢失")

    print(f"[verify] pages={doc.page_count} visible_images={len(visible)} "
          f"drawings={len(page.get_drawings())} chars={len(text)}")
    if fails:
        print("[FAIL]")
        for f in fails:
            print("  -", f)
        return 1
    print("[PASS] 买家项目名清零、技术内容完整、ATS 冠名在位")
    return 0


if __name__ == "__main__":
    sys.exit(verify(build()))
