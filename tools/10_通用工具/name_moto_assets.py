#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""name_moto_assets.py — MOTO 二号店铺「一键命名」助手（图NN_语义slug）

用途：店铺里新落盘一批图后，把乱名（时间戳/UUID/平台哈希）整成店铺现行口径
`图NN_<英文语义slug>`。**语义只从该夹 描述.txt 里取已核实的画面关键词**，不靠猜图。

工作流：
  1) 默认 dry-run 扫描，输出「待命名清单」（图号 / 现名 / 建议名 / 依据 / 风险）；
  2) 人工核对 → 加 --apply 才真正改名（只改夹名与夹内图片文件名，描述.txt 不动）；
  3) 写 rename_map.csv 到目标目录，可回滚。

铁律：
 - 已有 `图NN_` 且非空占位符的夹，默认跳过（不反复改）；
 - 夹名含 `{{` / `SECRET` 占位符的，优先修（历史事故点）；
 - 目标名撞车一律跳过，不覆盖；
 - 只动指定 --root 目录树，不碰 01_原始素材 与 05_归档；
 - 每个夹必须恰好 1 张图 + 1 份 描述.txt，否则跳过并说明原因。

例：
  python -X utf8 name_moto_assets.py --root "店铺/03_素材库/品牌车型图库/雅马哈/巧格i125系/火花塞NGK" --from 50
  python -X utf8 name_moto_assets.py --root ... --apply
"""
import argparse
import csv
import os
import re
import shutil
import time

# 画面关键词 → 英文语义 slug（按优先级从描述第二节文本里匹配）
# 只放"图上能确认的物件/版式"词，不放型号猜测。
KW = [
    ("品排", "lineup"), ("整箱", "assembly"), ("总成", "assembly"),
    ("近景", "closeup"), ("特写", "closeup"), ("口内", "inner-closeup"),
    ("分解图", "exploded"), ("爆炸图", "exploded"), ("规格表", "spec-sheet"),
    ("参数图", "spec-sheet"), ("结构图", "structure"), ("横幅", "banner"),
    ("海报", "poster"), ("包装", "package"), ("盒", "box"),
    ("截图", "screenshot"), ("弹窗", "popup"), ("视频", "video-frame"),
    ("评价", "review"), ("订单", "order"), ("详情", "details"),
    ("产品图", "product"), ("白底", "white-bg"), ("正面", "front"),
    ("侧面", "side"), ("背面", "rear"), ("底部", "underside"),
    ("火花塞", "spark-plug"), ("启动电机", "starter"), ("油箱", "fuel-tank"),
    ("倒车镜", "rearview-mirror"), ("后视镜", "rearview-mirror"),
    ("皮带", "belt"), ("锁", "lock"), ("手柄", "grip"),
]
BAD_NAME = re.compile(r"^\d{10,}|^[0-9a-f]{8}-|^S\d{5,}|^Snipaste|^tb_image_share|^H[0-9a-f]{12,}")
PLACEHOLDER = re.compile(r"\{\{|SECRET|\bTODO\b")
DESC_RE = re.compile(r"## 二、[^\n]*\n(.*?)(?=\n## |\Z)", re.S)


def safe_slug(text, fallback):
    """从已核实画面描述抽 1-3 个语义词；没有就退回中性 fallback。"""
    hits = []
    for zh, en in KW:
        if zh in text and en not in hits:
            hits.append(en)
        if len(hits) >= 3:
            break
    slug = "-".join(hits) if hits else fallback
    return re.sub(r"[^a-z0-9-]", "", slug).strip("-") or fallback


def pictured(d):
    imgs = [f for f in os.listdir(d)
            if f.lower().endswith((".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp"))]
    desc = [f for f in os.listdir(d) if f == "描述.txt"]
    return imgs, desc


def build(root, start):
    plan = []
    for name in sorted(os.listdir(root)):
        d = os.path.join(root, name)
        if not os.path.isdir(d):
            continue
        if name.startswith(("00_", "_", ".")):
            continue
        imgs, desc = pictured(d)
        if len(imgs) != 1 or len(desc) != 1:
            plan.append((name, "SKIP", "图片%d份/描述%d份，需恰好各1" % (len(imgs), len(desc)), "", ""))
            continue
        # 已规范名：跳过（除非含占位符）
        m = re.match(r"^图(\d{2})_([a-z0-9-]+)$", name)
        if m and not PLACEHOLDER.search(name):
            plan.append((name, "SKIP", "已是 图NN_slug 规范名", "", ""))
            continue
        # 判断图序：从现名或 --from 递增分配
        if m:
            num = int(m.group(1))
        elif name.startswith("图") and name[1:3].isdigit():
            num = int(name[1:3])
        else:
            num = None
        if num is None:
            num = start + len([p for p in plan if p[1] == "PLAN"])
        txt = open(os.path.join(d, "描述.txt"), encoding="utf-8", errors="ignore").read()
        seg = DESC_RE.search(txt)
        basis = seg.group(1)[:400] if seg else txt[:400]
        # slug 依据：优先用描述里的画面段；缺描述则退回文件名中的上下文（不猜图）
        if seg:
            slug = safe_slug(basis, "asset")
            reason = "描述第二节画面词"
        else:
            slug = safe_slug(name, "asset")
            reason = "缺描述，仅沿现名上下文（需人工复核）"
        newname = "图%02d_%s" % (num, slug)
        plan.append((name, "PLAN", newname, reason, imgs[0]))
    return plan


def main():
    ap = argparse.ArgumentParser(description="MOTO 店铺一键命名（图NN_语义slug）")
    ap.add_argument("--root", required=True)
    ap.add_argument("--from", dest="start", type=int, default=1)
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    root = args.root.rstrip("/\\")
    if not os.path.isdir(root):
        print("目录不存在:", root)
        return 2
    plan = build(root, args.start)
    todo = [p for p in plan if p[1] == "PLAN"]
    print("扫描:", len(plan), "夹 | 待命名:", len(todo), "| 跳过:", len(plan) - len(todo))
    for old, st, new, reason, img in plan:
        if st == "PLAN":
            print("  %-46s -> %-42s [%s]" % (old[:46], new[:42], reason))
        else:
            print("  SKIP %-41s %s" % (old[:41], new[:50]))
    if not args.apply or not todo:
        print("（dry-run，未改动。确认后加 --apply）")
        return 0

    # 撞名预检（全部先算完，绝不中途改一半）
    used = set(os.listdir(root))
    conflict = []
    for old, st, new, _, img in todo:
        if new in used or new in [t[2] for t in todo if t[0] != old]:
            conflict.append((old, new))
    if conflict:
        print("撞名，中止:", conflict)
        return 3

    rows = [["原夹名", "新夹名", "原图片名", "新图片名", "依据", "执行时间"]]
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    for old, st, new, reason, img in todo:
        src = os.path.join(root, old)
        dst = os.path.join(root, new)
        ext = img.rsplit(".", 1)[-1] if "." in img else ""
        newimg = new + ("." + ext if ext else "")
        os.rename(src, dst)
        if img != newimg:
            os.rename(os.path.join(dst, img), os.path.join(dst, newimg))
        rows.append([old, new, img, newimg, reason, ts])
        print("RENAMED", old, "->", new)
    mf = os.path.join(root, "rename_map_%s.csv" % time.strftime("%Y%m%d_%H%M%S"))
    with open(mf, "w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerows(rows)
    print("对账:", mf)
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
