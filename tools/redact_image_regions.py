#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""通用图像区域脱敏工具 —— 只删不改。

用途
    外贸单据 / 材质证明书（MTC）实拍图的保密处理：抹除上游源头厂家身份信息
    （需方厂名、其采购合同号等），使抬头、牌号、规格、力学性能数据、质检红章等
    其余内容 100% 原样保留。

合规红线（务必遵守）
    * 仅做「信息删除」。绝不在图上写入任何替代主体名称 —— 那构成伪造第三方单证。
    * 源文件只读：不改名、不移动、不覆盖；产物一律写入新目录。

两个模式
    1) 探针：python tools/redact_image_regions.py --src <图> --scan --row Y0,Y1
             打印该文本行内部的横向墨迹簇（用于精确给出簇索引，避免抹到标签）
    2) 脱敏：python tools/redact_image_regions.py --src <图> --out-dir <目录> [--preset 名 | --config json]
             执行抹除 → 输出 QC 放大对比图 → 导出高清 JPG + A4 单页 PDF

区域配置：可用绝对 box，也可用 cluster_index + row 让工具运行时自动定位。
"""

from __future__ import annotations

import argparse
import json
import os
import random
import sys
from typing import Any

from PIL import Image

# ---------------------------------------------------------------- 常量

INK_THRESHOLD = 145      # 灰度低于此值判定为墨迹
MERGE_GAP = 8            # 横向空白小于该像素数的相邻墨迹合并为同一簇
DEFAULT_PAD = 5          # 抹除框四周安全边（覆盖汉字笔画残影与抗锯齿边缘）
DEFAULT_FEATHER = 3      # 抹除块四周羽化像素（消除矩形接缝）
SAMPLE_BAND = 6          # 上下取样的纸面带高（用于贴合实拍件的光照渐变）
DEFAULT_JITTER = 1       # 填充抖动幅度（实拍件有噪声，纯色块反而突兀）

# 本批巴西 APF Minas 项目的沙钢淮钢 40Cr 货叉扁钢 MTC 实拍图（1706×1279）
# 坐标为 --scan 墨迹簇定位 + 放大图目检校准后的绝对像素框（不含 pad，工具会再加安全边）。
# 原则：保留左侧中文标签（需方 / 合同号），只抹取值，避免整行留白显得刻意。
PRESETS: dict[str, dict[str, Any]] = {
    "apf-forks-mtc": {
        "regions": [
            {"key": "buyer_name", "label": "需方·厂名", "enabled": True,
             "box": [254, 183, 470, 210]},
            {"key": "contract_no", "label": "合同号", "enabled": True,
             "box": [636, 195, 723, 215]},
            {"key": "delivery_no", "label": "发货单号", "enabled": False,
             "box": [148, 1110, 249, 1136]},
            {"key": "serial_no", "label": "流水号", "enabled": False,
             "box": [1345, 1100, 1560, 1143]},
        ]
    }
}


# ---------------------------------------------------------------- 工具函数

def _echo(text: str) -> None:
    print(text, flush=True)


def scan_clusters(
    img: Image.Image,
    y0: int, y1: int,
    x0: int, x1: int,
    threshold: int = INK_THRESHOLD,
    merge_gap: int = MERGE_GAP,
) -> list[tuple[int, int]]:
    """在给定横向带内按列统计墨迹，以空白列切分出文本簇。返回 [(x_start, x_end), ...]"""
    gray = img.convert("L")
    px = gray.load()
    clusters: list[tuple[int, int]] = []
    cur: list[int] | None = None
    gap = 0
    for x in range(x0, x1):
        ink = 0
        for y in range(y0, y1):
            if px[x, y] < threshold:
                ink += 1
        if ink:
            if cur is None:
                cur = [x, x]
            else:
                cur[1] = x
            gap = 0
        elif cur is not None:
            gap += 1
            if gap >= merge_gap:
                clusters.append((cur[0], cur[1]))
                cur = None
                gap = 0
    if cur is not None:
        clusters.append((cur[0], cur[1]))
    return clusters


def row_ink_band(
    img: Image.Image, x0: int, x1: int, y0: int, y1: int, threshold: int = INK_THRESHOLD
) -> tuple[int | None, int | None]:
    """返回 [y0, y1) 内、给定 x 区间上墨迹的上下边界。"""
    gray = img.convert("L")
    px = gray.load()
    top: int | None = None
    bottom: int | None = None
    for y in range(y0, y1):
        has_ink = False
        for x in range(x0, x1):
            if px[x, y] < threshold:
                has_ink = True
                break
        if has_ink:
            if top is None:
                top = y
            bottom = y
    return top, bottom


def resolve_box(
    img: Image.Image, spec: dict[str, Any], pad: int = DEFAULT_PAD
) -> tuple[int, int, int, int]:
    """把区域规格解析为绝对像素框。支持显式 box，也支持 cluster_index + row 自动定位。"""
    if "box" in spec:
        x0, y0, x1, y1 = (int(v) for v in spec["box"])
    else:
        row = spec["row"]
        clusters = scan_clusters(
            img, row[0], row[1],
            spec.get("x0", 0), spec.get("x1", img.width),
            merge_gap=spec.get("merge_gap", MERGE_GAP),
        )
        if not clusters:
            raise ValueError(f"区域 {spec.get('key')} 的行带内没有找到任何文字簇")
        cx0, cx1 = clusters[spec["cluster_index"]]
        top, bottom = row_ink_band(img, cx0, cx1, row[0], row[1])
        x0, x1, y0, y1 = cx0, cx1, int(top), int(bottom)  # type: ignore[arg-type]
    return (
        max(x0 - pad, 0),
        max(y0 - pad, 0),
        min(x1 + pad, img.width),
        min(y1 + pad, img.height),
    )


def _luma(color: tuple[int, int, int]) -> int:
    return (color[0] * 299 + color[1] * 587 + color[2] * 114) // 1000


def _paper_mean(
    px, x: int, ys: range, fallback: list[int]
) -> list[int]:
    """取该列取样带内的「纸面色」均值（剔除墨迹像素），全为墨迹时沿用相邻列。"""
    acc = [0, 0, 0]
    n = 0
    for y in ys:
        c = px[x, y]
        if _luma(c) >= INK_THRESHOLD:
            acc[0] += c[0]
            acc[1] += c[1]
            acc[2] += c[2]
            n += 1
    if not n:
        return list(fallback)
    return [acc[i] // n for i in range(3)]


def _smooth_seq(seq: list[list[int]], window: int) -> list[list[int]]:
    """对逐列色序列做滑动平均，消除单列噪声造成的竖向条纹。"""
    n = len(seq)
    if window <= 1 or n <= 2:
        return seq
    half = window // 2
    out: list[list[int]] = []
    for i in range(n):
        chunk = seq[max(0, i - half): min(n, i + half + 1)]
        out.append([sum(c[k] for c in chunk) // len(chunk) for k in range(3)])
    return out


def gradient_fill(
    img: Image.Image, box: tuple[int, int, int, int],
    band: int = SAMPLE_BAND, jitter: int = DEFAULT_JITTER,
    smooth: int = 0, feather: int = DEFAULT_FEATHER, seed: int = 20261012,
) -> None:
    """用「上下纸面色逐列取样 + 横向平滑 + 垂直线性渐变 + 边缘羽化」回填，
    贴合实拍件的光照渐变与轻微卷边，且不留竖向条纹与矩形接缝。"""
    px = img.load()
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    if smooth <= 0:
        smooth = max(9, w // 8)

    tops: list[list[int]] = []
    bots: list[list[int]] = []
    last_top = last_bot = [245, 245, 245]
    for x in range(x0, x1):
        last_top = _paper_mean(px, x, range(max(y0 - band, 0), y0), last_top)
        last_bot = _paper_mean(px, x, range(y1, min(y1 + band, img.height)), last_bot)
        tops.append(last_top)
        bots.append(last_bot)
    tops = _smooth_seq(tops, smooth)
    bots = _smooth_seq(bots, smooth)

    fill = Image.new("RGB", (w, h))
    fp = fill.load()
    rnd = random.Random(seed)
    for j in range(w):
        t_top, t_bot = tops[j], bots[j]
        for i in range(h):
            t = i / max(h - 1, 1)
            color = [int(t_top[k] + (t_bot[k] - t_top[k]) * t) for k in range(3)]
            if jitter:
                color = [min(255, max(0, v + rnd.randint(-jitter, jitter))) for v in color]
            fp[j, i] = (color[0], color[1], color[2])

    mask = Image.new("L", (w, h), 255)
    if feather > 0:
        mp = mask.load()
        for j in range(w):
            for i in range(h):
                d = min(j, i, w - 1 - j, h - 1 - i)
                mp[j, i] = 255 if d >= feather else int(255 * d / feather)
    img.paste(fill, (x0, y0), mask)


def save_zoom(img: Image.Image, box: tuple[int, int, int, int], dst: str, zoom: int) -> None:
    """按给定框向外扩留白后裁切并放大保存，用于 QC 目检。"""
    margin = 12
    crop_box = (
        max(box[0] - margin, 0),
        max(box[1] - margin, 0),
        min(box[2] + margin, img.width),
        min(box[3] + margin, img.height),
    )
    crop = img.crop(crop_box)
    crop = crop.resize((crop.width * zoom, crop.height * zoom), Image.LANCZOS)
    crop.save(dst)


def to_a4_pdf(
    img: Image.Image, dst: str, dpi: int = 200, margin_ratio: float = 0.05,
    crop_top_ratio: float = 0.0,
) -> None:
    """新建 A4 白底画布居中粘贴后存单页 PDF（不含 EXIF）。"""
    src = img
    if crop_top_ratio:
        src = src.crop((0, int(src.height * crop_top_ratio), src.width, src.height))
    page_w = int(210 / 25.4 * dpi)
    page_h = int(297 / 25.4 * dpi)
    margin = int(page_w * margin_ratio)
    box_w, box_h = page_w - 2 * margin, page_h - 2 * margin
    scale = min(box_w / src.width, box_h / src.height)
    nw, nh = max(1, int(src.width * scale)), max(1, int(src.height * scale))
    page = Image.new("RGB", (page_w, page_h), "white")
    page.paste(src.resize((nw, nh), Image.LANCZOS), ((page_w - nw) // 2, (page_h - nh) // 2))
    page.save(dst, "PDF", resolution=float(dpi))


# ---------------------------------------------------------------- 主流程

def do_scan(args: argparse.Namespace) -> int:
    img = Image.open(args.src).convert("RGB")
    row = args.row
    x0 = args.row_x0 if args.row_x0 is not None else 0
    x1 = args.row_x1 if args.row_x1 is not None else img.width
    clusters = scan_clusters(img, row[0], row[1], x0, x1, merge_gap=args.merge_gap)
    _echo(f"[SCAN] 行带 y={row} x=[{x0},{x1}) 共 {len(clusters)} 簇")
    for i, (cx0, cx1) in enumerate(clusters):
        top, bottom = row_ink_band(img, cx0, cx1, row[0], row[1])
        _echo(f"  [{i:>2}] x {cx0:>5}-{cx1:<5} (w={cx1 - cx0 + 1:>4})  y {top}-{bottom}")
    return 0


def do_redact(args: argparse.Namespace) -> int:
    img = Image.open(args.src).convert("RGB")
    cfg = json.load(open(args.config, encoding="utf-8")) if args.config else PRESETS[args.preset]
    regions = [r for r in cfg["regions"] if r.get("enabled", True)]

    boxes: list[tuple[dict[str, Any], tuple[int, int, int, int]]] = []
    for spec in regions:
        boxes.append((spec, resolve_box(img, spec, pad=args.pad)))

    _echo(f"[REDACT] {os.path.basename(args.src)}  {img.width}x{img.height}  启用 {len(boxes)} 个区域")
    for spec, box in boxes:
        _echo(f"  {spec['key']:<12} {spec['label']:<12} box={box}")

    qc_dir = args.qc_dir
    if qc_dir:
        os.makedirs(qc_dir, exist_ok=True)
        overview = img.copy()
        from PIL import ImageDraw  # 局部引入：仅 QC 用
        draw = ImageDraw.Draw(overview)
        for _, box in boxes:
            draw.rectangle([box[0] - 2, box[1] - 2, box[2] + 2, box[3] + 2], outline=(220, 20, 20), width=3)
        w = 1080
        overview.resize((w, int(overview.height * w / overview.width)), Image.LANCZOS).save(
            os.path.join(qc_dir, "full_boxed.jpg"), quality=92
        )

    # 先取 before 裁剪，再逐区填充，最后取 after 裁剪
    for spec, box in boxes:
        if qc_dir:
            save_zoom(img, box, os.path.join(qc_dir, f"{spec['key']}_before.png"), args.zoom)
    for spec, box in boxes:
        gradient_fill(img, box, band=args.band, jitter=args.jitter, feather=args.feather)
    for spec, box in boxes:
        if qc_dir:
            save_zoom(img, box, os.path.join(qc_dir, f"{spec['key']}_after.png"), args.zoom)

    if args.dry_run:
        _echo("[DRY-RUN] 仅输出 QC 图，未导出成品")
        return 0

    export_img = img
    if args.crop_top:
        export_img = img.crop((0, int(img.height * args.crop_top), img.width, img.height))
        _echo(f"[CROP] 轻裁顶部 {args.crop_top:.1%} -> {export_img.width}x{export_img.height}")

    os.makedirs(args.out_dir, exist_ok=True)
    jpg_path = os.path.join(args.out_dir, args.name + ".jpg")
    pdf_path = os.path.join(args.out_dir, args.name + ".pdf")
    export_img.save(jpg_path, "JPEG", quality=args.quality)   # PIL 重写，天然不带源图 EXIF
    to_a4_pdf(export_img, pdf_path, dpi=args.dpi, margin_ratio=args.margin)
    _echo(f"[OK] JPG -> {jpg_path}  ({os.path.getsize(jpg_path) // 1024} KB)")
    _echo(f"[OK] PDF -> {pdf_path}  ({os.path.getsize(pdf_path) // 1024} KB)")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="图像区域脱敏工具（只删不改）")
    p.add_argument("--src", required=True, help="源图路径（只读）")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--scan", action="store_true", help="探针模式：扫描行内文字簇")
    mode.add_argument("--preset", default="apf-forks-mtc", help="内置区域预设名")
    p.add_argument("--config", help="外部区域配置 JSON（优先于 preset）")

    p.add_argument("--row", nargs=2, type=int, metavar=("Y0", "Y1"), help="--scan 用：行带上下界")
    p.add_argument("--row-x0", type=int, help="--scan 用：行带左界")
    p.add_argument("--row-x1", type=int, help="--scan 用：行带右界")
    p.add_argument("--merge-gap", type=int, default=MERGE_GAP, help="同簇合并的横向空白阈值")

    p.add_argument("--out-dir", default=".", help="成品输出目录")
    p.add_argument("--name", default="redacted", help="成品文件名（不含扩展名）")
    p.add_argument("--qc-dir", default="", help="QC 校验图输出目录（为空则不输出）")
    p.add_argument("--pad", type=int, default=DEFAULT_PAD, help="抹除框安全边")
    p.add_argument("--band", type=int, default=SAMPLE_BAND, help="纸面色取样带高")
    p.add_argument("--jitter", type=int, default=DEFAULT_JITTER, help="填充抖动幅度")
    p.add_argument("--feather", type=int, default=DEFAULT_FEATHER, help="抹除块四周羽化像素")
    p.add_argument("--zoom", type=int, default=4, help="QC 放大倍数")
    p.add_argument("--quality", type=int, default=95, help="输出 JPG 质量")
    p.add_argument("--dpi", type=int, default=200, help="PDF 分辨率")
    p.add_argument("--margin", type=float, default=0.05, help="PDF 页面留白比例")
    p.add_argument("--crop-top", type=float, default=0.0, help="导出前轻裁顶部比例（去页边距手写笔迹）")
    p.add_argument("--dry-run", action="store_true", help="只出 QC 图，不导出成品")
    return p


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # Windows 控制台输出中文
    args = build_parser().parse_args()
    if not os.path.exists(args.src):
        _echo(f"[ERROR] 源图不存在: {args.src}")
        return 1
    return do_scan(args) if args.scan else do_redact(args)


if __name__ == "__main__":
    raise SystemExit(main())
