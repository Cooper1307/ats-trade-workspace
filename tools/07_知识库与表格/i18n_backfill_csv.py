#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
i18n_backfill_csv.py — 把译文回填进提取清单的 text_es / text_en 预留列

用途：
  text_inventory.csv 生成时按约定预留了 text_es / text_en 两个空列（以 handle
  为主键），译文定稿后用它回填，避免在源清单上手工改列。原列与原顺序全部保留，
  只在原有列框架内填值；编号/符号类（三语一致）保持留空以示「无需翻译」。

用法：
  python tools/07_知识库与表格/i18n_backfill_csv.py --csv <text_inventory.csv> \
      --trilingual <text_inventory_trilingual.csv>
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path


def main() -> int:
    ap = argparse.ArgumentParser(description="回填清单的 text_es / text_en 列")
    ap.add_argument("--csv", required=True, help="text_inventory.csv")
    ap.add_argument("--trilingual", required=True, help="text_inventory_trilingual.csv")
    args = ap.parse_args()

    csv_path = Path(args.csv)
    tri_path = Path(args.trilingual)
    if not csv_path.is_file() or not tri_path.is_file():
        print("[error] 输入文件不存在", file=sys.stderr)
        return 1

    with csv_path.open("r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        fieldnames = list(reader.fieldnames or [])
        rows = list(reader)
    with tri_path.open("r", encoding="utf-8-sig") as f:
        tri = {r["handle"]: r for r in csv.DictReader(f)}

    for col in ("text_es", "text_en"):
        if col not in fieldnames:
            print(f"[error] {csv_path.name} 缺少预留列 {col}", file=sys.stderr)
            return 1

    filled_es = filled_en = same = 0
    for r in rows:
        t = tri.get(r.get("handle", ""))
        if not t:
            continue
        zh = (r.get("text_plain", "") or "").replace("\n", "")
        if (t.get("zh", "") or "").replace("\n", "") != zh:
            print(f"[warn] handle={r.get('handle')} 清单与三语表原文不一致，跳过",
                  file=sys.stderr)
            continue
        en, es = t.get("en", ""), t.get("es", "")
        # 编号/符号类（译文与原文一致）保持留空，避免噪音
        r["text_en"] = "" if en == zh else en
        r["text_es"] = "" if es == zh else es
        if r["text_en"]:
            filled_en += 1
        if r["text_es"]:
            filled_es += 1
        if not r["text_en"] and not r["text_es"]:
            same += 1

    tmp = csv_path.with_suffix(".tmp.csv")
    with tmp.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)
    tmp.replace(csv_path)

    print(f"[ok] 回填完成：text_en {filled_en} 条 / text_es {filled_es} 条 / "
          f"编号符号类留空 {same} 条 / 共 {len(rows)} 行 -> {csv_path.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
