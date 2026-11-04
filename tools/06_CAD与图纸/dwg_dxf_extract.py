#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
dwg_dxf_extract.py — DWG/DXF 全量文字与结构提取器（通用工具，非一次性脚本）

背景：
  LibreDWG dwgread 产出的 ASCII DXF 行尾是双 CR（\\r\\r\\n），ezdxf 直接读会报
  "Invalid binary data"（每个值拖着尾 \\r，偶数 hex 全变奇数）。本工具负责：
    1. 读取 DXF 字节 → 规整行尾 \\r\\r\\n → \\n
    2. 按指定编码解码（默认 utf-8，LibreDWG 实际按 UTF-8 写中文；
       errors=surrogateescape 保底，逐串尝试修复）
    3. ezdxf 全量遍历 modelspace + 全部 paperspace 布局 + 全部块定义
    4. 提取 TEXT/MTEXT/ATTRIB/ATTDEF/DIMENSION 覆盖文字/TABLE 单元格，
       记录 内容/图层/坐标/字高/旋转/样式/颜色/上下文
    5. 产出 json + csv（预留 text_es/text_en 双语回填列）+ md 三层清单

用法：
  python tools/06_CAD与图纸/dwg_dxf_extract.py --dxf <file.dxf> --outdir <dir> [--encoding utf-8]
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import math
import sys
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Iterator, Optional

import ezdxf
from ezdxf.document import Drawing


# ---------------------------------------------------------------- 解码修复

def repair_string(s: str) -> tuple[str, str]:
    """把 surrogateescape 串修复为正常 unicode。

    返回 (修复后文本, 状态)。状态: ok / gb18030 / cp936 / latin1 / failed
    """
    if not s:
        return s, "ok"
    try:
        return s.encode("utf-8", "surrogateescape").decode("utf-8"), "ok"
    except UnicodeDecodeError:
        pass
    raw = s.encode("utf-8", "surrogateescape")
    for enc in ("gb18030", "cp936", "latin1"):
        try:
            return raw.decode(enc), enc
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", "replace"), "failed"


# ---------------------------------------------------------------- 数据结构

@dataclass
class TextRecord:
    id: int = 0
    handle: str = ""
    entity_type: str = ""
    context: str = ""
    layer: str = ""
    text_raw: str = ""
    text_plain: str = ""
    x: Optional[float] = None
    y: Optional[float] = None
    z: Optional[float] = None
    height: Optional[float] = None
    rotation: Optional[float] = None
    style: str = ""
    color: int = 0
    tag: str = ""
    decode_status: str = "ok"
    note: str = ""
    text_es: str = ""   # 预留：未来西语回填
    text_en: str = ""   # 预留：未来英语回填


@dataclass
class LayerInfo:
    name: str = ""
    color: int = 0
    linetype: str = ""
    is_on: bool = True
    is_frozen: bool = False
    is_locked: bool = False


@dataclass
class StyleInfo:
    name: str = ""
    font: str = ""
    width: float = 0.0
    oblique: float = 0.0


@dataclass
class BlockInfo:
    name: str = ""
    base_x: float = 0.0
    base_y: float = 0.0
    base_z: float = 0.0
    entity_count: int = 0
    text_entity_count: int = 0
    is_system_block: bool = False


# ---------------------------------------------------------------- 读取管线

def load_dxf(path: Path, encoding: str) -> Drawing:
    """字节级规整行尾后交给 ezdxf（绕开 \\r\\r\\n 与二进制组码坑）。"""
    raw = path.read_bytes()
    norm = raw.replace(b"\r\r\n", b"\n").replace(b"\r\n", b"\n")
    text = norm.decode(encoding, errors="surrogateescape")
    return ezdxf.read(io.StringIO(text))


def iter_spaces(doc: Drawing) -> Iterator[tuple[str, object]]:
    """产出 (上下文名, 实体空间)。含 modelspace 与每个 paperspace 布局。"""
    yield ("modelspace", doc.modelspace())
    for layout in doc.layouts:
        if layout.name == "Model":
            continue
        yield (f"paperspace:{layout.name}", layout)


# ---------------------------------------------------------------- 提取逻辑

def _vec3(e, attr: str):
    try:
        v = e.dxf.get(attr, None)
    except Exception:
        return None, None, None
    if v is None:
        return None, None, None
    return round(v.x, 6), round(v.y, 6), round(v.z, 6)


def _rotation_of(e) -> Optional[float]:
    for attr in ("rotation", "text_rotation"):
        try:
            v = e.dxf.get(attr, None)
        except Exception:
            continue
        if v is not None:
            return round(float(v), 4)
    # MTEXT 用方向向量 11/21
    try:
        d = e.dxf.get("text_direction", None)
    except Exception:
        d = None
    if d is not None:
        try:
            return round(math.degrees(math.atan2(d.y, d.x)), 4)
        except Exception:
            pass
    return None


def extract_entity(e, context: str, rec_id_start: int) -> tuple[list[TextRecord], int]:
    """从单个实体提取文字记录。返回 (记录列表, 下一个 id)。"""
    records: list[TextRecord] = []
    etype = e.dxftype()
    rid = rec_id_start
    layer = e.dxf.get("layer", "")
    handle = e.dxf.get("handle", "") or ""
    style = e.dxf.get("style", "") or ""
    color = int(e.dxf.get("color", 0) or 0)

    def add(raw: str, plain: str = "", tag: str = "", note: str = "",
            x=None, y=None, z=None, height=None, rotation=None) -> None:
        nonlocal rid
        fixed_raw, st1 = repair_string(raw)
        fixed_plain, st2 = repair_string(plain) if plain else ("", "ok")
        records.append(TextRecord(
            id=rid, handle=handle, entity_type=etype, context=context,
            layer=layer, text_raw=fixed_raw, text_plain=fixed_plain,
            x=x, y=y, z=z, height=height, rotation=rotation,
            style=style, color=color, tag=tag,
            decode_status="ok" if (st1 == "ok" and st2 == "ok") else f"raw:{st1}/plain:{st2}",
            note=note,
        ))
        rid += 1

    if etype in ("TEXT", "ATTRIB", "ATTDEF"):
        raw = e.dxf.get("text", "") or ""
        x, y, z = _vec3(e, "insert")
        note = ""
        align = e.dxf.get("align_point", None)
        if align is not None:
            note = f"align_point=({round(align.x, 6)},{round(align.y, 6)})"
        add(raw, plain=raw, tag=e.dxf.get("tag", "") or "", note=note,
            x=x, y=y, z=z, height=e.dxf.get("height", None),
            rotation=_rotation_of(e))
    elif etype == "MTEXT":
        raw = e.text or ""
        try:
            plain = e.plain_text()
        except Exception:
            plain = raw
        x, y, z = _vec3(e, "insert")
        add(raw, plain=plain, x=x, y=y, z=z,
            height=e.dxf.get("char_height", None), rotation=_rotation_of(e))
    elif etype == "DIMENSION":
        raw = e.dxf.get("text", "") or ""
        if raw:  # 只记人工覆盖文字；自动测量值为空的不入册
            x, y, z = _vec3(e, "text_mid_point")
            add(raw, plain=raw, note="dimension override", x=x, y=y, z=z,
                height=e.dxf.get("dimtxt", None))
    elif etype == "TABLE":
        try:
            for row in e.rows:
                for cell in row.cells:
                    raw = cell.text or ""
                    if raw:
                        add(raw, plain=raw, note="table cell",
                            x=None, y=None, z=None, height=None)
        except Exception as exc:  # 表结构异常不致命，登记即可
            print(f"[warn] TABLE 解析异常 handle={handle}: {exc}", file=sys.stderr)
    elif etype == "INSERT":
        # 块引用实例携带的属性文字
        for attrib in getattr(e, "attribs", []):
            raw = attrib.dxf.get("text", "") or ""
            x, y, z = _vec3(attrib, "insert")
            records.append(TextRecord(
                id=rid, handle=attrib.dxf.get("handle", "") or "",
                entity_type="ATTRIB", context=context,
                layer=attrib.dxf.get("layer", "") or "", text_raw=raw, text_plain=raw,
                x=x, y=y, z=z, height=attrib.dxf.get("height", None),
                rotation=_rotation_of(attrib), style=attrib.dxf.get("style", "") or "",
                color=int(attrib.dxf.get("color", 0) or 0),
                tag=attrib.dxf.get("tag", "") or "",
                decode_status="ok", note=f"insert of block '{e.dxf.get('name', '')}'",
            ))
            rid += 1
    return records, rid


def _safe_get(ns, key: str, default=None):
    """DXFNamespace 的 get 对非法属性名会抛异常，且不支持 in 判断。"""
    try:
        return ns.get(key, default)
    except Exception:
        return default


def extract(doc: Drawing, dxf_path: Path) -> dict:
    records: list[TextRecord] = []
    geometry_counts: dict[str, int] = {}
    rid = 1
    contexts_scanned: list[str] = []

    def scan_space(context: str, space) -> None:
        nonlocal rid
        contexts_scanned.append(context)
        for e in space:
            etype = e.dxftype()
            if etype in ("TEXT", "MTEXT", "ATTRIB", "ATTDEF", "DIMENSION", "TABLE", "INSERT"):
                recs, rid = extract_entity(e, context, rid)
                records.extend(recs)
            geometry_counts[etype] = geometry_counts.get(etype, 0) + 1

    for context, space in iter_spaces(doc):
        scan_space(context, space)

    # 块定义（命名块内的文字；系统块 *Model_Space/*Paper_Space* 上面已扫过，跳过防重复）
    blocks_info: list[BlockInfo] = []
    for block in doc.blocks:
        name = block.name
        is_sys = name.startswith("*")
        if not is_sys:
            contexts_scanned.append(f"block:{name}")
            for e in block:
                etype = e.dxftype()
                if etype in ("TEXT", "MTEXT", "ATTRIB", "ATTDEF", "DIMENSION", "TABLE", "INSERT"):
                    recs, rid = extract_entity(e, f"block:{name}", rid)
                    records.extend(recs)
                geometry_counts[etype] = geometry_counts.get(etype, 0) + 1
        text_cnt = sum(1 for e in block if e.dxftype() in ("TEXT", "MTEXT", "ATTRIB", "ATTDEF"))
        base = block.block.dxf.get("base_point", None) if hasattr(block, "block") else None
        blocks_info.append(BlockInfo(
            name=name, is_system_block=is_sys,
            base_x=round(base.x, 6) if base else 0.0,
            base_y=round(base.y, 6) if base else 0.0,
            base_z=round(base.z, 6) if base else 0.0,
            entity_count=sum(1 for _ in block),
            text_entity_count=text_cnt,
        ))

    layers = [
        LayerInfo(name=_safe_get(la.dxf, "name", ""), color=int(_safe_get(la.dxf, "color", 0) or 0),
                  linetype=_safe_get(la.dxf, "linetype", ""),
                  is_on=bool(_safe_get(la.dxf, "is_on", True)),
                  is_frozen=bool(_safe_get(la.dxf, "frozen", False)),
                  is_locked=bool(_safe_get(la.dxf, "locked", False)))
        for la in doc.layers
    ]
    styles = [
        StyleInfo(name=_safe_get(st.dxf, "name", ""), font=_safe_get(st.dxf, "font", "") or "",
                  width=float(_safe_get(st.dxf, "width", 0.0) or 0.0),
                  oblique=float(_safe_get(st.dxf, "oblique", 0.0) or 0.0))
        for st in doc.styles
    ]

    header = doc.header
    meta = {
        "source_dxf": str(dxf_path),
        "dxf_version": doc.dxfversion,
        "dwg_codepage": _safe_get(header, "$DWGCODEPAGE", "") if header else "",
        "extracted_at": datetime.now().isoformat(timespec="seconds"),
        "text_record_count": len(records),
        "geometry_counts": dict(sorted(geometry_counts.items())),
        "contexts_scanned": contexts_scanned,
        "decode_failures": [r.id for r in records if r.decode_status != "ok"],
    }
    return {
        "meta": meta,
        "texts": [asdict(r) for r in records],
        "layers": [asdict(la) for la in layers],
        "styles": [asdict(st) for st in styles],
        "blocks": [asdict(b) for b in blocks_info],
    }


# ---------------------------------------------------------------- 输出

CSV_COLUMNS = ["id", "handle", "entity_type", "context", "layer",
               "text_raw", "text_plain", "x", "y", "z", "height", "rotation",
               "style", "color", "tag", "decode_status", "note",
               "text_es", "text_en"]


def write_json(data: dict, path: Path) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def write_csv(data: dict, path: Path) -> None:
    with path.open("w", newline="", encoding="utf-8-sig") as f:  # BOM 便于 Excel 直开
        w = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
        w.writeheader()
        for rec in data["texts"]:
            w.writerow({k: rec.get(k, "") for k in CSV_COLUMNS})


def write_md(data: dict, path: Path, dxf_name: str) -> None:
    meta = data["meta"]
    lines: list[str] = []
    ap = lines.append
    ap("# 三菱控制图 · 全量文字清单")
    ap("")
    ap(f"- 源 DXF：`{dxf_name}`（由 LibreDWG dwgread 从 AC1027 DWG 转换）")
    ap(f"- DXF 版本：{meta['dxf_version']}｜原图码页：{meta['dwg_codepage']}")
    ap(f"- 提取时间：{meta['extracted_at']}")
    ap(f"- 文字记录总数：**{meta['text_record_count']}**")
    ap(f"- 扫描范围：{'、'.join(meta['contexts_scanned'])}")
    ap(f"- 解码失败条数：{len(meta['decode_failures'])}")
    ap("")
    ap("## 图元统计（几何 + 文字）")
    ap("")
    ap("| 图元类型 | 数量 |")
    ap("| --- | ---: |")
    for k, v in meta["geometry_counts"].items():
        ap(f"| {k} | {v} |")
    ap("")
    ap("## 图层表")
    ap("")
    ap("| 图层 | 颜色号 | 线型 | 开/关 | 冻结 | 锁定 |")
    ap("| --- | ---: | --- | --- | --- | --- |")
    for la in data["layers"]:
        ap(f"| {la['name']} | {la['color']} | {la['linetype']} | "
           f"{'开' if la['is_on'] else '关'} | {'是' if la['is_frozen'] else '否'} | "
           f"{'是' if la['is_locked'] else '否'} |")
    ap("")
    ap("## 文字样式表")
    ap("")
    ap("| 样式 | 字体 | 宽度因子 | 倾斜角 |")
    ap("| --- | --- | ---: | ---: |")
    for st in data["styles"]:
        ap(f"| {st['name']} | {st['font']} | {st['width']} | {st['oblique']} |")
    ap("")
    ap("## 块定义表")
    ap("")
    ap("| 块名 | 系统块 | 基点 X | 基点 Y | 实体数 | 文字实体数 |")
    ap("| --- | --- | ---: | ---: | ---: | ---: |")
    for b in data["blocks"]:
        ap(f"| {b['name']} | {'是' if b['is_system_block'] else '否'} | {b['base_x']} | "
           f"{b['base_y']} | {b['entity_count']} | {b['text_entity_count']} |")
    ap("")
    ap("## 文字明细（按上下文分组）")
    ap("")
    by_ctx: dict[str, list] = {}
    for rec in data["texts"]:
        by_ctx.setdefault(rec["context"], []).append(rec)
    for ctx, recs in by_ctx.items():
        ap(f"### {ctx}（{len(recs)} 条）")
        ap("")
        ap("| ID | 句柄 | 类型 | 图层 | 原文（raw） | 纯文本 | X | Y | 字高 | 旋转 | 解码 |")
        ap("| ---: | --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | --- |")
        for r in recs:
            raw = r["text_raw"].replace("|", "\\|").replace("\n", "\\n")
            plain = r["text_plain"].replace("|", "\\|").replace("\n", "\\n")
            ap(f"| {r['id']} | {r['handle']} | {r['entity_type']} | {r['layer']} | "
               f"{raw[:80]} | {plain[:60]} | {r['x']} | {r['y']} | "
               f"{r['height']} | {r['rotation']} | {r['decode_status']} |")
        ap("")
    path.write_text("\n".join(lines), encoding="utf-8")


# ---------------------------------------------------------------- main

def main() -> int:
    parser = argparse.ArgumentParser(description="DWG/DXF 全量文字与结构提取器")
    parser.add_argument("--dxf", required=True, help="LibreDWG 转换出的 ASCII DXF 路径")
    parser.add_argument("--outdir", required=True, help="产物输出目录")
    parser.add_argument("--encoding", default="utf-8",
                        help="DXF 文本编码（默认 utf-8；LibreDWG 实际按 UTF-8 写中文）")
    parser.add_argument("--md-name", default="文字清单_三菱控制图.md")
    args = parser.parse_args()

    dxf_path = Path(args.dxf)
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    if not dxf_path.is_file():
        print(f"[error] DXF 不存在: {dxf_path}", file=sys.stderr)
        return 1

    doc = load_dxf(dxf_path, args.encoding)
    data = extract(doc, dxf_path)

    json_path = outdir / "text_inventory.json"
    csv_path = outdir / "text_inventory.csv"
    md_path = outdir / args.md_name
    write_json(data, json_path)
    write_csv(data, csv_path)
    write_md(data, md_path, dxf_path.name)

    meta = data["meta"]
    print(f"[ok] 文字记录 {meta['text_record_count']} 条 | "
          f"几何 {sum(meta['geometry_counts'].values())} 个 | "
          f"解码失败 {len(meta['decode_failures'])} 条")
    print(f"[ok] json: {json_path}")
    print(f"[ok] csv : {csv_path}")
    print(f"[ok] md  : {md_path}")
    if meta["decode_failures"]:
        print(f"[warn] 解码失败 ID: {meta['decode_failures']}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
