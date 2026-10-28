#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
dwg_dxf_render.py — DWG/DXF 图纸渲染出图（PNG + 带真文字的 SVG）

为什么需要这个脚本：
  - LibreDWG 的 dwg2SVG 与 ezdxf 的 custom_svg/SVGBackend **都不渲染文字**
    （ezdxf 1.4.5 的 SVGRenderBackend 根本没有 draw_text 方法，dwg2SVG 直接
    打印 "MTEXT ignored"），出来的 SVG 只有几何没有字，**不可用作交付图**。
  - ezdxf 的 matplotlib 后端能正确渲染 MTEXT（含中文），但只直接出 PNG。
    本脚本用 matplotlib 后端渲染，再由 matplotlib 导出 SVG，文字以真正的
    <text> 元素落盘（svg.fonttype='none'），可搜索、可再编辑。

用法：
  python tools/dwg_dxf_render.py --dxf <file.dxf> --outdir <dir> [--dpi 300]
                                [--width-in 16] [--prefix 图纸名] [--fonttype none|path]
                                [--translate <map.json>]

翻译映射（--translate）：JSON 形如 {"原文": "译文"}，按 text_plain 精确匹配替换，
用于产出西语版/英语版图纸；未命中的原文原样保留。
"""
from __future__ import annotations

import argparse
import io
import json
import sys
from pathlib import Path

import ezdxf
from ezdxf import bbox
from ezdxf.addons.drawing import matplotlib as ezdxf_mpl

# 已在 LibreDWG 转换产物上实测：行尾是 \r\r\n，ezdxf 直接读会报结构错
LINE_ENDING_FIX = ((b"\r\r\n", b"\n"),)


def load_dxf(path: Path, encoding: str = "utf-8") -> ezdxf.document.Drawing:
    """读取 DXF。ezdxf 按 \\n 切行，行尾带 \\r 会让二进制组码（310）长度变奇数报错，
    因此统一把 CRLF / 双 CR 规整为 LF（写出时仍可保持标准 CRLF 给 CAD 用）。"""
    raw = path.read_bytes()
    for old, new in LINE_ENDING_FIX:
        raw = raw.replace(old, new)
    raw = raw.replace(b"\r\n", b"\n")
    return ezdxf.read(io.StringIO(raw.decode(encoding, errors="surrogateescape")))


def render(doc, out_path: Path, dpi: int, width_in: float,
           fonttype: str = "none") -> Path:
    """渲染模型空间到 out_path（按后缀决定 PNG / SVG）。"""
    import matplotlib
    matplotlib.use("Agg")

    if out_path.suffix.lower() == ".svg":
        # 文字保留为 <text> 元素：可搜索、可再编辑（依赖阅读端有中文字体）
        matplotlib.rcParams["svg.fonttype"] = fonttype

    ext = bbox.extents(doc.modelspace(), fast=True)
    if not ext.has_data:
        raise SystemExit("模型空间为空，无法渲染")
    w, h = ext.size[0], ext.size[1]
    aspect = (h / w) if w else 1.0
    # qsave 内部用 LayoutProperties 建立页面矩形→数据坐标映射，
    # 坐标范围由后端按实际图形自动对齐，手工设 xlim/ylim 会画成空白。
    ezdxf_mpl.qsave(doc.modelspace(), out_path, bg="#FFFFFF", dpi=dpi,
                    size_inches=(width_in, max(width_in * aspect, 0.5)))
    return out_path


def apply_translation(doc, mapping: dict[str, str]) -> int:
    """按 text_plain 精确匹配替换文字，返回替换条数。"""
    changed = 0
    for e in doc.modelspace():
        if e.dxftype() == "MTEXT":
            old = e.plain_text()
            if old in mapping:
                e.set_text(mapping[old])
                changed += 1
        elif e.dxftype() == "TEXT":
            old = e.dxf.get("text", "")
            if old in mapping:
                e.dxf.text = mapping[old]
                changed += 1
    return changed


def main() -> int:
    ap = argparse.ArgumentParser(description="DWG/DXF 图纸渲染出图")
    ap.add_argument("--dxf", required=True, help="ASCII DXF 路径")
    ap.add_argument("--outdir", required=True, help="输出目录")
    ap.add_argument("--prefix", default="图纸", help="输出文件名前缀")
    ap.add_argument("--dpi", type=int, default=300, help="PNG 分辨率")
    ap.add_argument("--width-in", type=float, default=16.0, help="出图宽度（英寸）")
    ap.add_argument("--fonttype", choices=["none", "path"], default="none",
                    help="SVG 文字处理：none=真文字元素，path=转曲（不依赖字体）")
    ap.add_argument("--translate", default=None, help="翻译映射 JSON（可选）")
    ap.add_argument("--png-only", action="store_true", help="只出 PNG")
    ap.add_argument("--svg-only", action="store_true", help="只出 SVG")
    ap.add_argument("--pdf", action="store_true", help="额外输出 PDF（打印/发买家最通用）")
    args = ap.parse_args()

    dxf_path = Path(args.dxf)
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    if not dxf_path.is_file():
        print(f"[error] DXF 不存在: {dxf_path}", file=sys.stderr)
        return 1

    doc = load_dxf(dxf_path)
    if args.translate:
        mapping = json.loads(Path(args.translate).read_text(encoding="utf-8"))
        n = apply_translation(doc, mapping)
        print(f"[i18n] 翻译替换 {n} 处")

    outputs = []
    if not args.svg_only:
        png = outdir / f"{args.prefix}.png"
        render(doc, png, args.dpi, args.width_in)
        outputs.append(png)
    if not args.png_only:
        svg_path = outdir / f"{args.prefix}.svg"
        render(doc, svg_path, args.dpi, args.width_in, args.fonttype)
        outputs.append(svg_path)
    if args.pdf:
        pdf_path = outdir / f"{args.prefix}.pdf"
        render(doc, pdf_path, args.dpi, args.width_in, args.fonttype)
        outputs.append(pdf_path)

    for p in outputs:
        print(f"[ok] {p} ({p.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
