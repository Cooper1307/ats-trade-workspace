#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""买家图纸脱敏（一次性 · 2026-11-12）。

源件：00_Inbox/20261112_Fabian_PortalDelPrado_CNC/02_素材/
      原件_CC_PortalDelPrado_销轴锥套三件_Fabián_20260721.pdf
      （哥伦比亚 Ascender / Fabián 发来的 CNC 销轴·锥套三件图，Fusion 360 出图）

用途：转国内 CNC 加工厂询价前，把买家身份与出图软件痕迹清干净，冠 ATS 抬头。

处置（只动身份层，尺寸/公差/线稿/零件名/出图日期一律不碰）：
  1. 擦除 Created by 值 "SUGHER"（制图人员）；
  2. 擦除 Approved by 值 "ASCENDER INGENIERIA Y ELEVADORES S.A.S"（买家抬头）；
  3. 擦除标题栏内 ASCENDER 齿轮 logo 位图（xref 37）；
  4. 回写：Created by = CooperChen（对应原制图人位）、
           Approved by = ATS INTERNATIONAL TRADING（对应原公司位）、
           原 logo 大方格 = 四行联系方式块；
  5. 清 PDF 元数据里的 Fusion Drawings / pdfplot18 / Sheet1。

红线：源文件只读；不编造尺寸、不编造图号、不动出图日期 7/21/2026。
"""
from __future__ import annotations

import datetime as _dt
import sys
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[2]
BATCH = ROOT / "00_Inbox" / "20261112_Fabian_PortalDelPrado_CNC"
SRC = BATCH / "02_素材" / "原件_CC_PortalDelPrado_销轴锥套三件_Fabián_20260721.pdf"
DST = BATCH / "03_产出" / "图纸_销轴锥套三件_CNC_ATS_20261112.pdf"

# 只擦这两块文字（含 0.5-1pt 余量；graphics=NONE 保住标题栏框线）
ERASE_TEXT = [
    ("created_by_value", (818.0, 692.0, 881.5, 709.0)),      # SUGHER
    ("approved_by_value", (991.0, 695.0, 1161.5, 708.5)),    # ASCENDER INGENIERIA Y ELEVADORES S.A.S
]
CELL_LOGO = (651.9, 708.8, 816.3, 813.7)   # 原 ASCENDER logo 大方格（实测格线）

ORG = "ATS INTERNATIONAL TRADING"
PERSON = "CooperChen"
PHONE = "+86 152 8265 1307"
MAIL = "cooper.c@atstrading.cn"

# 标题栏值区基线原点（源件实测）
POS_CREATED = (819.18, 704.54)    # 原 SUGHER 位
POS_APPROVED = (992.04, 704.54)   # 原 ASCENDER 位

BANNED = ["SUGHER", "ASCENDER", "INGENIERIA", "ELEVADORES",
          "Fusion", "pdfplot", "Sheet1"]

# 技术内容保全（图内文字用的是编码残缺的 StylusBT，抽取出来是乱码串，按原样比对）
KEEP_GARBLED = [
    "&(1752&20(5&,$/325$/'(/35$'2",   # CENTRO COMERCIAL PORTAL DEL PRADO
    "1.3$6$'25",                      # 1. PASADOR
    "2.\x03%8-(\x03&\xd0\x31,&\x32",  # 2. BUJE CÓNICO
    "3.\x0381,\xd0\x31\x03'(\x033,(=$6",  # 3. UNIÓN DE PIEZAS
]
KEEP_PLAIN = ["45.66mm", "50.66mm", "35mm", "15.68mm", "3.64mm",
              "19.5mm", "Ø20mm", "12.32mm", "7/21/2026", "1/1"]


def _center(page: pymupdf.Page, cx: float, y: float, text: str,
            size: float, font: str = "helv", max_w: float = 0) -> None:
    """按视觉宽度居中写入；超宽则等比缩字号（防贴格线/溢出）。"""
    w = pymupdf.get_text_length(text, fontname=font, fontsize=size)
    if max_w and w > max_w:
        size *= max_w / w
        w = pymupdf.get_text_length(text, fontname=font, fontsize=size)
    page.insert_text((cx - w / 2, y), text, fontname=font, fontsize=size,
                     color=(0, 0, 0))


def build() -> Path:
    if not SRC.exists():
        raise SystemExit(f"源件不存在：{SRC}")
    doc = pymupdf.open(SRC)
    page = doc[0]

    # 1) 文本擦除：只删字，不铺白、不动线稿
    for _name, rect in ERASE_TEXT:
        page.add_redact_annot(pymupdf.Rect(*rect), fill=False)
    page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE,
                          graphics=pymupdf.PDF_REDACT_LINE_ART_NONE,
                          text=pymupdf.PDF_REDACT_TEXT_REMOVE)

    # 2) 移除 logo 位图：单独一次 redaction。
    #    IMAGE_REMOVE 只删与方格相交的位图（其余 4 张在别处，不相交）；
    #    LINE_ART_NONE 保住框线；不用 delete_image（会留 1x1 透明占位对象）。
    page.add_redact_annot(pymupdf.Rect(*CELL_LOGO), fill=False)
    page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_REMOVE,
                          graphics=pymupdf.PDF_REDACT_LINE_ART_NONE,
                          text=pymupdf.PDF_REDACT_TEXT_REMOVE)

    # 3) 回写 ATS 身份（沿用原位字号层级：Created 9pt / Approved 10.2pt）
    page.insert_text(POS_CREATED, PERSON, fontname="helv", fontsize=9.0,
                     color=(0, 0, 0))
    page.insert_text(POS_APPROVED, ORG, fontname="helv", fontsize=10.2,
                     color=(0, 0, 0))

    # 原 logo 格：四行居中联系方式块
    x0, y0, x1, y1 = CELL_LOGO
    cx = (x0 + x1) / 2
    lines = [(ORG, 7.5, "hebo"), (PERSON, 9.5, "helv"),
             (PHONE, 9.5, "helv"), (MAIL, 9.5, "helv")]
    max_w = (x1 - x0) - 40.0
    block_h = 15.0 * len(lines)
    top = y0 + (y1 - y0 - block_h) / 2 + 11.0
    for i, (txt, size, font) in enumerate(lines):
        _center(page, cx, top + i * 15.0, txt, size, font, max_w=max_w)

    # 4) 元数据：抹掉出图软件与工作表名
    old = doc.metadata
    now = _dt.datetime.now()
    doc.set_metadata({
        "title": "ATS Technical Drawing",
        "author": ORG,
        "subject": "",
        "keywords": "",
        "creator": "ATS",
        "producer": "ATS",
        "creationDate": old.get("creationDate") or "",
        "modDate": now.strftime("D:%Y%m%d%H%M%S"),
    })

    DST.parent.mkdir(parents=True, exist_ok=True)
    doc.save(DST, garbage=4, deflate=True)
    doc.close()
    print(f"[write] {DST}  ({DST.stat().st_size/1024:.1f} KB)")
    return DST


def verify(path: Path) -> int:
    doc = pymupdf.open(path)
    page = doc[0]
    text = page.get_text()
    meta = doc.metadata
    blob = text + " " + " ".join(str(v) for v in meta.values())
    raw = path.read_bytes()
    fails = []

    for token in BANNED:
        if token.lower() in blob.lower():
            fails.append(f"文本/元数据残留：{token}")
        if token.encode() in raw:
            fails.append(f"字节级残留：{token}")

    for token in (ORG, PERSON, PHONE, MAIL):
        if token not in text:
            fails.append(f"回写缺失：{token}")

    for token in KEEP_PLAIN + KEEP_GARBLED:
        if token not in text:
            fails.append(f"技术内容丢失：{token!r}")

    if doc.page_count != 1:
        fails.append(f"页数异常：{doc.page_count}")
    if round(page.rect.width) != 1191 or round(page.rect.height) != 842:
        fails.append(f"页面尺寸变了：{page.rect}")

    visible = len(page.get_images(full=True))
    if visible != 4:
        fails.append(f"位图数量异常：{visible}（应为 4，源件 5 张含 logo）")

    print(f"[verify] pages={doc.page_count} visible_images={visible} "
          f"chars={len(text)} size={path.stat().st_size/1024:.1f}KB")
    print(f"[verify] meta={meta}")
    doc.close()
    if fails:
        print("[FAIL]")
        for f in fails:
            print("  -", f)
        return 1
    print("[PASS] 身份串清零（文本+元数据+原始字节）、ATS 抬头回写、技术内容完整")
    return 0


if __name__ == "__main__":
    sys.exit(verify(build()))
