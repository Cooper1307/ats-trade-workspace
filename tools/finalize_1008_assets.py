# -*- coding: utf-8 -*-
"""
finalize_1008_assets.py —— ATS-1008 上架套图成品整理。

做了三件事：
1. 把被文件命名冲突覆盖/残留的旧图移到 _replaced（不删除，零风险）
2. 按工程命名规范重命名：ats-grid-plastic-pallet-1008-<描述>-<两位序号>.jpg
3. ffmpeg 转码：1024x1024 PNG -> 1000x1000 JPG (Q95, lanczos)
   高清 PNG 源保留在各版本目录的 _source_png/ 下

命名映射按 prompt 前缀匹配（生成时每个 prompt 用了唯一开头词，避免同名覆盖）。
"""

import shutil
import subprocess
from pathlib import Path

ROOT = Path(r"D:\MyData\projects\01-活跃项目\07_外贸业务\01_原始素材\产品发布素材"
            r"\2026年9月25日\托盘\1008 九脚网格托盘\202609260102\finished_assets")

# (来源前缀 -> 规范文件名 stem)
PLAN = {
    "主图A_纯白极简": [
        ("Heroangle",    "ats-grid-plastic-pallet-1008-white-hero-45deg-01"),
        ("Topdowndeck",  "ats-grid-plastic-pallet-1008-white-deck-topdown-02"),
        ("Undersidelegs", "ats-grid-plastic-pallet-1008-white-underside-legs-03"),
        ("Nestedstack",  "ats-grid-plastic-pallet-1008-white-nested-stack-04"),
        ("Sizespec",     "ats-grid-plastic-pallet-1008-white-size-minimal-05"),
        ("Entryicon",    "ats-grid-plastic-pallet-1008-white-entry-icon-06"),
    ],
    "主图B_工业深蓝": [
        ("Modelbadge",   "ats-grid-plastic-pallet-1008-blue-model-badge-01"),
        ("Sizehighlight", "ats-grid-plastic-pallet-1008-blue-size-highlight-02"),
        ("Ninelegs",     "ats-grid-plastic-pallet-1008-blue-nine-legs-03"),
        ("Nestedstack",  "ats-grid-plastic-pallet-1008-blue-nested-design-04"),
        ("Fourway",      "ats-grid-plastic-pallet-1008-blue-four-way-05"),
        ("Hdpematerial", "ats-grid-plastic-pallet-1008-blue-hdpe-material-06"),
    ],
    "详情A_工程蓝白": [
        ("Clean_technical_engineering", "ats-grid-plastic-pallet-1008-spec-dimension-01"),
        ("Clean_technical_anatomy",     "ats-grid-plastic-pallet-1008-spec-anatomy-02"),
        ("Clean_technical_data_sheet",  "ats-grid-plastic-pallet-1008-spec-load-03"),
        ("Clean_logistics",             "ats-grid-plastic-pallet-1008-spec-nestable-04"),
        ("Clean_equipment",             "ats-grid-plastic-pallet-1008-spec-equipment-05"),
        ("Clean_safety",                "ats-grid-plastic-pallet-1008-spec-safety-06"),
    ],
    "详情B_深色科技": [
        # 两张前缀相同，用时间戳区分：17-54-18=尺寸线框图，17-54-16=结构剖析图
        ("Dark_premium_technology_infogr_2026-09-25T17-54-18", "ats-grid-plastic-pallet-1008-dark-dimension-01"),
        ("Dark_premium_technology_infogr_2026-09-25T17-54-16", "ats-grid-plastic-pallet-1008-dark-anatomy-02"),
        ("Dark_premium_technology_data",   "ats-grid-plastic-pallet-1008-dark-load-03"),
        ("Dark_premium_cinematic",         "ats-grid-plastic-pallet-1008-dark-warehouse-04"),
        ("Dark_premium_logistics",         "ats-grid-plastic-pallet-1008-dark-nestable-05"),
        ("Dark_premium_technology_safety", "ats-grid-plastic-pallet-1008-dark-safety-06"),
    ],
}


def main():
    total = 0
    for folder, mapping in PLAN.items():
        d = ROOT / folder
        if not d.exists():
            print(f"[skip] 目录不存在 {folder}")
            continue
        src_dir = d / "_source_png"
        src_dir.mkdir(exist_ok=True)
        replaced = d / "_replaced"
        replaced.mkdir(exist_ok=True)

        pngs = sorted(d.glob("*.png"))
        used = set()

        for prefix, stem in mapping:
            cands = [p for p in pngs if p.name.startswith(prefix) and p not in used]
            if len(cands) > 1:
                # 详情B 两张 technology_infogr 用时间戳区分先后，按创建顺序取
                cands.sort(key=lambda p: p.stat().st_mtime)
            if not cands:
                print(f"  [miss] {folder} / {prefix}")
                continue
            src = cands[0]
            used.add(src)

            dst_png = src_dir / f"{stem}.png"
            shutil.move(str(src), str(dst_png))

            dst_jpg = d / f"{stem}.jpg"
            subprocess.run(
                ["ffmpeg", "-y", "-loglevel", "error", "-i", str(dst_png),
                 "-vf", "scale=1000:1000:flags=lanczos",
                 "-frames:v", "1", "-update", "1", "-q:v", "2", str(dst_jpg)],
                check=True,
            )
            kb = dst_jpg.stat().st_size // 1024
            print(f"  OK   {folder}/{dst_jpg.name}  {kb} KB")
            total += 1

        for p in pngs:
            if p not in used and p.exists():
                shutil.move(str(p), str(replaced / p.name))
                print(f"  [moved] 残留图 -> _replaced/{p.name}")

    print(f"\n完成：{total} 张成品 JPG（1000x1000, Q95）")
    print(f"根目录：{ROOT}")


if __name__ == "__main__":
    main()
