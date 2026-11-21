# -*- coding: utf-8 -*-
"""rename-safe：只改台账里判定为「可改名」的件，绝不用 --apply 一把梭。

依据：04_审核记录/01_体检/清单_文件名体检_20261114.csv 的「处置结论==可改名」行。
规则：源存在、目标不存在才改；未跟踪文件用 os.replace（不进 git 历史）。
改名后写入 rename_map_20261114.csv 作为历史留痕。
"""

import csv
import hashlib
import os
import sys
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LEDGER = os.path.join(ROOT, "04_审核记录", "01_体检",
                      "清单_文件名体检_20261114.csv")
MAP = os.path.join(ROOT, "04_审核记录", "01_体检",
                  "rename_map_20261114.csv")


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    rows = list(csv.DictReader(open(LEDGER, encoding="utf-8-sig")))
    picks = [r for r in rows if r["处置结论"] == "可改名"]
    print("可改名 %d 件，逐一精确处理：" % len(picks))
    done = []
    for r in picks:
        src = os.path.join(ROOT, r["相对路径"])
        dst = os.path.join(ROOT, os.path.dirname(r["相对路径"]), r["提案名"])
        if not os.path.exists(src):
            print("  ✗ 源不存在（已不在？）: " + r["相对路径"])
            continue
        if os.path.exists(dst):
            print("  ✗ 目标已存在，跳过: " + r["提案名"])
            continue
        os.replace(src, dst)
        rel_src = r["相对路径"]
        rel_dst = os.path.relpath(dst, ROOT).replace("\\", "/")
        print("  ✓ %s\n      -> %s" % (rel_src, rel_dst))
        done.append({
            "序号": r["序号"], "原相对路径": rel_src, "新相对路径": rel_dst,
            "大小KB": r["大小KB"], "MD5": md5(dst),
            "改名时间": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "依据": "台账处置结论=可改名（零引用/无阻断）",
        })

    if done:
        with open(MAP, "w", encoding="utf-8-sig", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(done[0]))
            w.writeheader()
            w.writerows(done)
        print("\n映射记录 → " + os.path.relpath(MAP, ROOT))
    else:
        print("无件被改写。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
