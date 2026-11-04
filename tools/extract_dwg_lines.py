#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""抽取图纸 PDF 文字层 → 行清单 JSON（翻译对照的英文唯一基准）。

要点
----
1. 只读文字层，不改 PDF；
2. `origin` 在 span 上，line 级没有（PyMuPDF 1.26）；
3. 源图文字层有「句子被切成两段」与「同一句重复绘制」两种情况，
   合并规则从严：同页 + 同方向 + x 相同(±2) + y 间距 ≤1.6×字号 + 拼接后命中给定词表；
4. 纯数字/图号行也保留（打 untranslated 标记），不静默丢行。

用法
----
    python tools/extract_dwg_lines.py
    python tools/extract_dwg_lines.py <src.pdf> <out.json> [--txt out.txt]
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

import fitz

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / "11_单据" / "DS_CarWash" / "05_原始素材" / "16WHL001_CARRIAGE_DRIVE_WHEEL_原图_2sheets.pdf"
OUT = ROOT / "11_单据" / "DS_CarWash" / "05_原始素材" / "中文图纸" / "_work" / "16WHL001_lines.json"

NUM_ONLY = re.compile(r"^[\s\d.,±°ØRXx×\-–—()/]+$")


def collect(page) -> list[dict]:
    rows: list[dict] = []
    for blk in page.get_text("dict")["blocks"]:
        for ln in blk.get("lines", []):
            txt = "".join(s["text"] for s in ln["spans"])
            if not txt.strip():
                continue
            sp = max(ln["spans"], key=lambda s: s["size"])
            rows.append({
                "text": txt.strip(),
                "raw": txt,
                "bbox": [round(v, 2) for v in ln["bbox"]],
                "size": round(sp["size"], 2),
                "origin": [round(v, 2) for v in sp["origin"]],
                "dir": [round(v, 3) for v in ln["dir"]],
                "color": f"#{sp['color']:06x}",
            })
    rows.sort(key=lambda r: (round(r["bbox"][1], 1), round(r["bbox"][0], 1)))
    for i, r in enumerate(rows):
        r["i"] = i
    return rows


def try_merge(rows: list[dict], known: list[str]) -> tuple[list[dict], list[dict]]:
    """把被切成两段的句子合回去；只有拼接后命中 known 才合并。"""
    known_set = {k.strip() for k in known}
    merged, merges, skip = [], [], set()
    for idx, r in enumerate(rows):
        if idx in skip:
            continue
        cur = dict(r)
        parts = [r["text"]]
        for j in range(idx + 1, min(idx + 3, len(rows))):
            if j in skip:
                continue
            nxt = rows[j]
            same_dir = abs(nxt["dir"][0] - r["dir"][0]) < 0.01 and abs(nxt["dir"][1] - r["dir"][1]) < 0.01
            same_x = abs(nxt["bbox"][0] - cur["bbox"][0]) <= 2.0
            gap = nxt["bbox"][1] - cur["bbox"][3]
            close = -0.5 <= gap <= 1.6 * r["size"]
            cand = " ".join(parts + [nxt["text"]])
            if same_dir and same_x and close and cand.strip() in known_set:
                parts.append(nxt["text"])
                cur["bbox"][3] = nxt["bbox"][3]
                skip.add(j)
                merges.append({"page_text": cand, "from_idx": [r["i"], nxt["i"]],
                               "bbox": cur["bbox"]})
                cur["merged_from"] = list(merges[-1]["from_idx"])
                break
        cur["text"] = " ".join(parts)
        merged.append(cur)
    for m in merges:
        m.pop("page_text", None)
    return merged, merges


def zone_of(page_no: int, r: dict) -> str:
    """按位置粗分区（仅用于对照表分组，不参与判定）。"""
    x0, y0, x1, y1 = r["bbox"]
    if page_no == 1:
        if x0 < 40 and y1 > 700:
            return "标题栏"
        if x0 >= 330 and y1 > 560:
            return "标题栏/BOM"
        if 20 <= x0 <= 330 and y0 < 200:
            return "图面标注"
        if x0 >= 100 and 200 <= y0 <= 520:
            return "技术说明"
        return "其他"
    if x0 < 40 or y1 > 700:
        return "标题栏"
    if 200 <= y0 <= 520:
        return "技术说明"
    return "图面标注"


def main() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument("src", nargs="?", default=str(SRC))
    ap.add_argument("dst", nargs="?", default=str(OUT))
    ap.add_argument("--txt", default=None)
    args = ap.parse_args()

    sys.path.insert(0, str(ROOT / "tools"))
    from pdf_draw_zh import LINE_MAP, ATS_EXTRA  # noqa: E402

    known = list(LINE_MAP) + list(ATS_EXTRA)
    doc = fitz.open(args.src)
    pages, all_merges, total_raw = [], [], 0
    for pno, page in enumerate(doc, start=1):
        raw = collect(page)
        total_raw += len(raw)
        merged, merges = try_merge(raw, known)
        for r in merged:
            r["zone"] = zone_of(pno, r)
            r["untranslated"] = bool(NUM_ONLY.match(r["text"]))
        pages.append({"page": pno, "rotation": page.rotation,
                      "rect": [round(v, 1) for v in page.rect],
                      "n_raw": len(raw), "n_merged": len(merged), "lines": merged})
        all_merges += [dict(m, page=pno) for m in merges]

    kept = sum(p["n_merged"] for p in pages)
    folded = sum(len(m["from_idx"]) - 1 for m in all_merges)
    assert kept + folded == total_raw, f"行数不守恒：{kept}+{folded} != {total_raw}"

    dst = pathlib.Path(args.dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    payload = {"src": str(pathlib.Path(args.src).resolve()), "pages": pages,
               "merges": all_merges,
               "stats": {"raw": total_raw, "merged": kept, "folded": folded}}
    dst.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")

    if args.txt:
        out = []
        for p in pages:
            out.append(f"===== PAGE {p['page']} rot={p['rotation']} "
                       f"rect={p['rect']} raw={p['n_raw']} merged={p['n_merged']} =====")
            for r in p["lines"]:
                out.append(f"#{r['i']:03d} [{r['zone']}] sz={r['size']:4.1f} "
                           f"bb=({r['bbox'][0]:6.1f},{r['bbox'][1]:6.1f})-"
                           f"({r['bbox'][2]:6.1f},{r['bbox'][3]:6.1f}) | {r['text']}")
        out.append("===== MERGED =====")
        for m in all_merges:
            out.append(f"p{m['page']} from={m['from_idx']} | "
                       f"{[i for i in m['from_idx']]}")
        out.append(f"stats: raw={total_raw} merged={kept} folded={folded}")
        pathlib.Path(args.txt).write_text("\n".join(out), encoding="utf-8")

    print(f"saved: {dst}")
    print(f"原始行 {total_raw}｜合并后 {kept}｜被折叠碎片 {folded}｜合并动作 {len(all_merges)}")


if __name__ == "__main__":
    main()
