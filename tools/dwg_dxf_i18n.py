#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
dwg_dxf_i18n.py — 生成图纸的英语版/西语版（DXF + PNG + SVG）与三语清单

实现路线（实测定案）：
  · 源 DXF 由 LibreDWG 产出，行尾是 \\r\\r\\n 且材质表只写句柄，
    ezdxf 能读但**写回会炸**（_update_header_vars 取 materials.get('ByLayer') 得到字符串）。
    因此译文 DXF 走 **ASCII 文本级改写**：只替换 MTEXT 的文字行（组码 1/3）、
    字高（组码 40）、并追加隐藏标志（组码 60），其余字节原样保留；
    行尾同时规整为标准 \\r\\n，买家 CAD 可直接打开。
  · 出图走 matplotlib 后端（LibreDWG dwg2SVG 与 ezdxf SVG 后端都不渲染文字）。
  · 「隐藏」用组码 60（invisible），买家在 CAD 里可随时取消隐藏，不丢内容。

用法：
  python tools/dwg_dxf_i18n.py --dxf <dxf> --map <i18n_map.json> --outdir <dir> \
      --inventory <text_inventory.json> --lang english|spanish [--prefix 前缀]
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dwg_dxf_render import load_dxf, render  # noqa: E402

CJK = re.compile(r"[\u4e00-\u9fff]")


# ---------------------------------------------------------------- DXF 文本级改写

def read_pairs(path: Path) -> list[tuple[int, str]]:
    """读取 ASCII DXF 为 (组码, 值) 序列；行尾规整为 \\r\\n。"""
    raw = path.read_bytes().replace(b"\r\r\n", b"\r\n")
    text = raw.decode("utf-8", errors="surrogateescape")
    lines = text.split("\r\n")
    if lines and lines[-1] == "":
        lines.pop()
    pairs: list[tuple[int, str]] = []
    i = 0
    while i + 1 < len(lines):
        code = lines[i].strip()
        value = lines[i + 1]
        try:
            pairs.append((int(code), value))
        except ValueError:
            pairs.append((-1, code))  # 非数字行，原样保留
        i += 2
    return pairs


def write_pairs(pairs: list[tuple[int, str]], path: Path) -> int:
    out: list[str] = []
    for code, value in pairs:
        if code == -1:
            out.append(value)
        else:
            out.append(str(code))
            out.append(value)
    data = "\r\n".join(out) + "\r\n"
    path.write_bytes(data.encode("utf-8", errors="surrogateescape"))
    return path.stat().st_size


def entity_spans(pairs: list[tuple[int, str]]) -> list[tuple[int, int, dict]]:
    """切出实体区间：返回 (start, end, info)。info 含 type/handle/关键组码下标。"""
    spans: list[tuple[int, int, dict]] = []
    cur_start = None
    info: dict = {}
    for idx, (code, value) in enumerate(pairs):
        if code == 0:
            if cur_start is not None:
                spans.append((cur_start, idx, info))
            cur_start = idx
            info = {"type": value.strip(), "handle": "", "text_idx": [], "h_idx": None,
                    "layer_idx": None, "invisible_idx": None}
        elif cur_start is not None:
            v = value.strip() if code in (0, 5, 8) else value
            if code == 5:
                info["handle"] = v
            elif code in (1, 3) and info["type"] == "MTEXT":
                info["text_idx"].append(idx)
            elif code == 40 and info["type"] == "MTEXT":
                info["h_idx"] = idx
            elif code == 8:
                info["layer_idx"] = idx
            elif code == 60:
                info["invisible_idx"] = idx
    if cur_start is not None:
        spans.append((cur_start, len(pairs), info))
    return spans


def strip_mtext_codes(raw: str) -> str:
    """去掉 MTEXT 格式码，得到纯文本（兜底用；优先用清单里的 plain_text）。"""
    s = re.sub(r"\\[A-Za-z][^;]*;", "", raw)   # \\f..; \\W..; \\C..; \\p..; 等
    s = s.replace("{", "").replace("}", "")
    s = s.replace("\\P", "\n").replace("\\~", " ")
    return s.replace("\n", "").strip()


def rewrite_dxf(src: Path, dst: Path, rules: dict, zh_to_en: dict,
                inv_plain: dict | None = None) -> dict:
    """按规则改写 MTEXT 实体，输出译文 DXF。

    inv_plain: handle -> 纯文本（来自 text_inventory.json），查表键以它为准，
    因为 DXF 里的原始文字带 {\\fSimHei|...;} 之类格式码，直接比对必然落空。
    """
    inv_plain = inv_plain or {}
    pairs = read_pairs(src)
    spans = entity_spans(pairs)

    by_text = rules.get("replace_by_text", {})
    by_handle = {**rules.get("replace_by_handle", {}),
                 **rules.get("replace_by_handle_extra", {})}
    hide_handles = set(rules.get("hide_handles", []))
    hide_cjk = bool(rules.get("hide_cjk_except_replaced", False))
    height_by_text = rules.get("height_by_text", {})

    stats = {"replaced_by_text": 0, "replaced_by_handle": 0,
             "hidden_cjk": 0, "hidden_listed": 0}
    # 自后向前改，避免下标位移
    for start, end, info in reversed(spans):
        if info["type"] != "MTEXT":
            continue
        handle = info["handle"]
        text_idx = info["text_idx"]
        if not text_idx:
            continue
        plain = "".join(pairs[i][1] for i in text_idx)
        # 查表键：优先用清单里的纯文本（handle 维度唯一），否则退回剥格式码
        lookup = inv_plain.get(handle) or strip_mtext_codes(plain)
        if handle in by_handle:
            spec = by_handle[handle]
            new_text = spec["text"]
            _apply_text(pairs, text_idx, new_text)
            if "height" in spec and info["h_idx"] is not None:
                pairs[info["h_idx"]] = (40, str(spec["height"]))
            stats["replaced_by_handle"] += 1
            continue
        if lookup in by_text:
            _apply_text(pairs, text_idx, by_text[lookup])
            if info["h_idx"] is not None and lookup in height_by_text:
                pairs[info["h_idx"]] = (40, str(height_by_text[lookup]))
            stats["replaced_by_text"] += 1
            continue
        if handle in hide_handles:
            _set_invisible(pairs, info)
            stats["hidden_listed"] += 1
            continue
        if hide_cjk and CJK.search(lookup):
            _set_invisible(pairs, info)
            stats["hidden_cjk"] += 1
            continue
    pairs = strip_placeholders(pairs)
    size = write_pairs(pairs, dst)
    stats["out_bytes"] = size
    return stats


def _apply_text(pairs: list[tuple[int, str]], text_idx: list[int], new_text: str) -> None:
    """把实体文字替换为 new_text。

    必须保留原 MTEXT 的行内格式码：字体（\\f...;）与颜色（\\C...;）。
    直接写纯文本会丢掉颜色码，文字会回落到实体的红色（实测踩坑）。
    """
    original = "".join(pairs[i][1] for i in text_idx)
    font_codes = re.findall(r"\\[fF][^;]*;", original)
    color_codes = re.findall(r"\\C[^;]*;", original)
    prefix = "{" + (font_codes[0] if font_codes else "") + (color_codes[0] if color_codes else "")
    composed = prefix + new_text + "}"

    first = text_idx[0]
    for idx in reversed(text_idx[1:]):
        pairs[idx] = (-1, "")  # 占位，写盘前清除
    pairs[first] = (1, composed)


def _set_invisible(pairs: list[tuple[int, str]], info: dict) -> None:
    if info["invisible_idx"] is not None:
        pairs[info["invisible_idx"]] = (60, "1")
        return
    # 插到图层组码之后（AcDbEntity 段内，符合 DXF 组码次序）
    anchor = info["layer_idx"]
    insert_at = anchor + 1 if anchor is not None else None
    if insert_at is None:
        return
    pairs.insert(insert_at, (60, "1"))
    info["invisible_idx"] = insert_at


def strip_placeholders(pairs: list[tuple[int, str]]) -> list[tuple[int, str]]:
    return [p for p in pairs if not (p[0] == -1 and p[1] == "")]


# ---------------------------------------------------------------- 三语清单

def build_trilingual_rows(inv: dict, m: dict) -> list[dict]:
    es_rules = m["spanish"]
    en_rules = m["english"]
    zh_to_en = m.get("zh_to_en", {})
    es_by_text = es_rules.get("replace_by_text", {})
    es_by_handle = {**es_rules.get("replace_by_handle", {}),
                    **es_rules.get("replace_by_handle_extra", {})}
    en_by_handle = en_rules.get("replace_by_handle", {})

    rows = []
    for r in inv["texts"]:
        handle = r["handle"]
        plain = (r["text_plain"] or "").replace("\n", "")
        if not plain.strip():
            continue
        if handle in en_by_handle:
            en = en_by_handle[handle]["text"].replace("\\P", " / ")
        elif plain in zh_to_en:
            en = zh_to_en[plain]
        elif not CJK.search(plain):
            en = plain
        else:
            en = ""
        if handle in es_by_handle:
            es = es_by_handle[handle]["text"].replace("\\P", " / ")
        elif plain in es_by_text:
            es = es_by_text[plain]
        elif en and en in es_by_text:
            es = es_by_text[en]
        else:
            es = ""
        rows.append({
            "id": r["id"], "handle": handle, "type": r["entity_type"],
            "layer": r["layer"], "x": r["x"], "y": r["y"],
            "zh": plain, "en": en, "es": es,
            "note": "" if (en or es) else "编号/符号类，三语保留原样",
        })
    return rows


def write_trilingual_csv(rows: list[dict], path: Path) -> None:
    cols = ["id", "handle", "type", "layer", "x", "y", "zh", "en", "es", "note"]
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in cols})


# ---------------------------------------------------------------- main

def main() -> int:
    ap = argparse.ArgumentParser(description="图纸多语版本生成（DXF + PNG + SVG + 三语清单）")
    ap.add_argument("--dxf", required=True)
    ap.add_argument("--map", dest="map_path", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--inventory", required=True)
    ap.add_argument("--lang", required=True, choices=["english", "spanish"])
    ap.add_argument("--prefix", default=None)
    ap.add_argument("--dpi", type=int, default=300)
    ap.add_argument("--width-in", type=float, default=16.0)
    args = ap.parse_args()

    dxf_path = Path(args.dxf)
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    m = json.loads(Path(args.map_path).read_text(encoding="utf-8"))
    inv = json.loads(Path(args.inventory).read_text(encoding="utf-8"))
    prefix = args.prefix or ("三菱控制图_英语版" if args.lang == "english"
                             else "三菱控制图_西语版")

    dxf_out = outdir / f"{prefix}.dxf"
    inv_plain = {r["handle"]: (r["text_plain"] or "").replace("\n", "")
                 for r in inv["texts"]}
    stats = rewrite_dxf(dxf_path, dxf_out, m[args.lang], m.get("zh_to_en", {}),
                         inv_plain)

    # 译文 DXF 行尾已规整为 \r\n，ezdxf 可直接读 → 出图
    doc = load_dxf(dxf_out)
    png_out = outdir / f"{prefix}.png"
    render(doc, png_out, args.dpi, args.width_in)
    svg_out = outdir / f"{prefix}.svg"
    render(doc, svg_out, args.dpi, args.width_in)
    pdf_out = outdir / f"{prefix}.pdf"
    render(doc, pdf_out, args.dpi, args.width_in)

    csv_out = outdir / "text_inventory_trilingual.csv"
    if not csv_out.exists():
        rows = build_trilingual_rows(inv, m)
        write_trilingual_csv(rows, csv_out)
        covered = sum(1 for r in rows if r["en"] or r["es"])
        print(f"[csv] 三语清单 {len(rows)} 行，其中有译文 {covered} 行")

    print(f"[{args.lang}] {stats}")
    for p in (dxf_out, png_out, svg_out, pdf_out):
        print(f"[ok] {p.name} ({p.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
