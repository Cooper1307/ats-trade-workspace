#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""PDF 工程图纸脱敏工具 v3 —— D&S 16WHL001 → ATS-DW100-280（供应商版）。

分工：tools/redact_image_regions.py 管实拍图（只删不改）；本脚本管矢量 PDF 图纸的
单元格级脱敏 + 自有抬头回写。v3 相对 v2：回写改用 insert_text 单行精确控制
（insert_textbox 对旋转文本有 ~1.72 倍行高惩罚，字号会被压瘪），公式经实测校准：
  * rotate=270 文本从插入点沿 +y 流向；
  * 文本视觉中心(page-x) = 插入点.x + 0.38 * 字号；
  * 水平居中：插入点.y = 格心.y - 字长/2。

合规红线
  * 源文件只读；产物写入交付目录（覆盖）。
  * 只抹身份泄漏点；尺寸/公差/GD&T/工艺 Notes 一概不碰。
  * 公司法定名 ATS INTERNATIONAL TRADING，全文禁 CO./LTD.。
"""

from __future__ import annotations

import argparse
import os
import sys

import pymupdf

ROTATE = 270
CENTER_OFF = 0.38   # 视觉中心相对插入点的偏移系数（实测）

JOB = {
    "sheets": [
        {
            "page": 0,
            # (名称, 矩形, 涂白?) —— 白块内缩 1.5pt 于单元格；note1 只删文字不动线稿
            # 注意1：note1 原文第一行实测延伸至 page y≈464（显示向宽约 430pt），涂白须全覆盖
            # 注意2：notes 编号列在 page y 28-32.5（'1.' 与 note1 正文同 x 带），上沿须放到 27.5
            "text_only_rects": [("note1_block", [233.5, 27.5, 246.3, 470.0], False)],
            "fill_rects": [
                ("logo_cell",      [112.9, 490.6, 154.1, 574.4]),   # D&S logo 位图+CAR WASH SUPPLY 横幅（348x695 img）
                ("company_cell",   [133.0, 646.1, 153.2, 772.7]),   # D&S logo+抬头+地址+官网+邮箱
                ("approvals_name", [140.7, 595.7, 145.5, 618.2]),   # DRAWN 行 NAME 值格（JC）
                ("approvals_date", [140.7, 621.2, 145.5, 643.1]),   # DRAWN 行 DATE 值格（10/12/26）
                ("prop_head",      [105.7, 491.5, 111.0, 573.1]),   # 保密框标题带
                ("prop_body",      [71.1, 491.5, 102.7, 573.1]),    # 保密框正文带
                ("dwgno_value",    [79.5, 663.3, 91.5, 749.0]),     # DWG NO. 值条带（顶部标签不动）
            ],
            "redact_strings": ["16WHL001", "10/12/26", "JC", "261001"],
            # (key, text, font, size, cell=[x0,y0,x1,y1], dy=显示向垂直偏移[+为上],
            #  autofit=按格宽缩字号, wrap=换行宽度[None=不换行], block_center=多行块整体居中)
            "inserts": [
                {"key": "company", "text": "ATS INTERNATIONAL TRADING",
                 "font": "hebo", "size": 9.5, "cell": [131.5, 644.6, 154.7, 774.2],
                 "dy": 4.7, "autofit": True},
                {"key": "division", "text": "Custom Engineering & Machinery Division",
                 "font": "helv", "size": 6.5, "cell": [131.5, 644.6, 154.7, 774.2],
                 "dy": -3.9, "autofit": True},
                {"key": "contact_m", "text": "Mobile: +86 15282651307",
                 "font": "helv", "size": 5.5, "cell": [112.3, 490.0, 154.7, 574.6],
                 "dy": 3.45, "autofit": True},
                {"key": "contact_e", "text": "Email: cooper.c@atstrading.cn",
                 "font": "helv", "size": 5.5, "cell": [112.3, 490.0, 154.7, 574.6],
                 "dy": -3.45, "autofit": True},
                {"key": "drawn_name", "text": "Cooper Chen",
                 "font": "helv", "size": 3.4, "cell": [139.2, 594.2, 147.0, 619.7],
                 "dy": 0.0, "autofit": True},
                {"key": "drawn_date", "text": "2026-10-16",
                 "font": "helv", "size": 3.4, "cell": [139.2, 619.7, 147.0, 644.6],
                 "dy": 0.0, "autofit": True},
                {"key": "prop_head_t", "text": "PROPRIETARY & CONFIDENTIAL.",
                 "font": "hebo", "size": 5.5, "cell": [104.2, 490.0, 112.3, 574.6],
                 "dy": 0.0, "autofit": True},
                {"key": "prop_body_t", "text": "THE INFORMATION CONTAINED IN THIS DRAWING IS THE PROPERTY OF ATS INTERNATIONAL TRADING.",
                 "font": "helv", "size": 5.5, "cell": [69.6, 490.0, 104.2, 574.6],
                 "wrap": 82.0, "block_center": True},
                {"key": "dwgno", "text": "ATS-DW100-280",
                 "font": "hebo", "size": 10.0, "cell": [78.4, 661.8, 91.5, 750.5],
                 "dy": 0.0, "autofit": True},
                {"key": "rev_date", "text": "2026-10-16",
                 "font": "helv", "size": 3.4, "cell": [78.7, 222.6, 87.7, 248.5],
                 "dy": 0.0, "autofit": True},
                {"key": "rev_by", "text": "ATS",
                 "font": "helv", "size": 3.4, "cell": [78.7, 248.5, 87.7, 274.3],
                 "dy": 0.0, "autofit": True},
                {"key": "rev_ecn", "text": "A01",
                 "font": "helv", "size": 3.4, "cell": [78.7, 274.3, 87.7, 300.2],
                 "dy": 0.0, "autofit": True},
                # Note 1 重排：去 BY D&S，流式左对齐两行（行宽对齐原文 ~430pt）
                {"key": "note1", "text": "1. SOURCE LOCALLY: SUPPLIER TO SOURCE ALL MATERIAL AND MACHINE THE 316/316L SS CORE (SHEET 2). NO MATERIAL OR PARTS WILL BE FREE-ISSUED. QUOTE COMPLETE WHEEL DELIVERED.",
                 "font": "helv", "size": 5.4, "cell": [233.8, 36.0, 246.0, 466.0],
                 "wrap": 440.0, "max_lines": 2, "anchor_left": True, "block_center": True},
            ],
            "redraw": [
                [131.5, 644.6, 154.7, 774.2],   # 公司格外框
                [139.2, 594.2, 147.0, 619.7],   # DRAWN NAME 格外框
                [139.2, 619.7, 147.0, 644.6],   # DRAWN DATE 格外框
                [69.6, 490.0, 112.3, 574.6],    # 保密框外框
                [78.4, 661.8, 99.6, 750.5],     # DWG NO. 格外框
            ],
            "redraw_lines": [[104.2, 490.0, 574.6]],  # 保密框内标题/正文分隔线
        },
        {
            "page": 1,
            "text_only_rects": [],
            "fill_rects": [("dwgno_value_s2", [79.5, 663.3, 91.5, 749.0])],
            "redact_strings": ["16WHL001"],
            "inserts": [
                {"key": "dwgno_s2", "text": "ATS-DW100-280",
                 "font": "hebo", "size": 10.0, "cell": [78.4, 661.8, 91.5, 750.5],
                 "dy": 0.0, "autofit": True},
            ],
            "redraw": [[78.4, 661.8, 99.6, 750.5]],
            "redraw_lines": [],
        },
    ],
    "metadata": {
        "title": "ATS-DW100-280 - Carriage Drive Wheel",
        "author": "ATS INTERNATIONAL TRADING",
        "subject": "Carriage Drive Wheel Specification",
        "creator": "ATS Engineering & Machinery Division",
        "producer": "ATS INTERNATIONAL TRADING",
    },
}


def wrap_text(text: str, font: str, size: float, max_w: float) -> list[str]:
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if pymupdf.get_text_length(t, fontname=font, fontsize=size) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def insert_lines(page, ins: dict) -> None:
    """按单元格居中/左对齐插入（可多行块）。"""
    cx0, cy0, cx1, cy1 = ins["cell"]
    cxc, cyc = (cx0 + cx1) / 2, (cy0 + cy1) / 2
    font, size = ins["font"], ins["size"]
    text = ins["text"]
    wrap = ins.get("wrap")
    lines = wrap_text(text, font, size, wrap) if wrap else [text]
    if ins.get("max_lines") and len(lines) > ins["max_lines"]:
        # 行数超限：逐级缩字号直到压进限定行数
        while size > 2.0 and len(lines) > ins["max_lines"]:
            size = round(size - 0.1, 2)
            lines = wrap_text(text, font, size, wrap)
    if ins.get("autofit"):
        # 单行：按格宽缩字号
        avail = cy1 - cy0 - 2.0
        while size > 2.0 and pymupdf.get_text_length(lines[0], fontname=font,
                                                     fontsize=size) > avail:
            size -= 0.1
        size = round(size, 2)
        lines = [text]
    lead = size * 1.15
    n = len(lines)
    if ins.get("block_center"):
        block_h = n * lead
        top = cxc + block_h / 2          # 显示向顶部（page-x 较大处）
    else:
        top = cxc + ins.get("dy", 0.0) + size / 2
    for i, ln in enumerate(lines):
        line_cx = top - (i + 0.5) * lead
        L = pymupdf.get_text_length(ln, fontname=font, fontsize=size)
        py = (cy0 + 1.0) if ins.get("anchor_left") else (cyc - L / 2)
        px = line_cx - CENTER_OFF * size
        page.insert_text(pymupdf.Point(px, py), ln, fontsize=size,
                         fontname=font, rotate=ROTATE, color=(0, 0, 0))
    print(f"  [OK ] {ins['key']:12} size={size:4.1f} lines={n}  {text[:38]}")


def do_scan(doc, job) -> int:
    for sheet in job["sheets"]:
        page = doc[sheet["page"]]
        print(f"--- Sheet {sheet['page'] + 1} ---")
        for name, rect, _ in sheet["text_only_rects"]:
            hits = page.get_text("text", clip=pymupdf.Rect(rect)).strip().replace("\n", " ")[:70]
            print(f"  TEXT-ONLY {name:16} 将抹除: {hits!r}")
        for name, rect in sheet["fill_rects"]:
            hits = page.get_text("text", clip=pymupdf.Rect(rect)).strip().replace("\n", " ")[:70]
            print(f"  FILL      {name:16} 将抹除: {hits!r}")
        for s in sheet["redact_strings"]:
            for r in page.search_for(s):
                print(f"  STR {s!r:12} ({r.x0:6.1f},{r.y0:6.1f})-({r.x1:6.1f},{r.y1:6.1f})")
    return 0


def redact(doc, job, out_path: str) -> int:
    for sheet in job["sheets"]:
        page = doc[sheet["page"]]
        # 单次 apply（关键：本页为 /Rotate 270 旋转页，MuPDF 对同一页二次
        # apply_redactions 会损坏旋转文本——实测 DESCRIPTION 值被截断移位，
        # 故所有 annot 一次性提交、一次 apply）
        for name, rect, paint in sheet["text_only_rects"]:
            page.add_redact_annot(pymupdf.Rect(rect), fill=(1, 1, 1) if paint else False)
        for name, rect in sheet["fill_rects"]:
            page.add_redact_annot(pymupdf.Rect(rect), fill=(1, 1, 1))
        for s in sheet["redact_strings"]:
            for r in page.search_for(s):
                page.add_redact_annot(pymupdf.Rect(r.x0 - 0.5, r.y0 - 0.5,
                                                   r.x1 + 0.5, r.y1 + 0.5), fill=(1, 1, 1))
        page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_REMOVE,
                              graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)
        # 回写
        for ins in sheet["inserts"]:
            insert_lines(page, ins)
        # 重画受损边框（0.5pt 黑）
        for rect in sheet["redraw"]:
            page.draw_rect(pymupdf.Rect(rect), color=(0, 0, 0), width=0.5)
        for x, y0, y1 in sheet["redraw_lines"]:
            page.draw_line(pymupdf.Point(x, y0), pymupdf.Point(x, y1),
                           color=(0, 0, 0), width=0.5)
    doc.set_metadata(job["metadata"])
    try:
        doc.del_xml_metadata()
    except Exception:
        pass
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    doc.save(out_path, garbage=4, deflate=True, clean=True)
    print(f"[OK] {out_path}  ({os.path.getsize(out_path) // 1024} KB)")
    return 0


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="PDF 图纸单元格级脱敏 v3")
    ap.add_argument("--src", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--scan", action="store_true")
    args = ap.parse_args()
    doc = pymupdf.open(args.src)
    return do_scan(doc, JOB) if args.scan else redact(doc, JOB, args.out)


if __name__ == "__main__":
    raise SystemExit(main())
