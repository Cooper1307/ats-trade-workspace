# -*- coding: utf-8 -*-
"""第二轮：把「被搬文件之间的互相引用」补上。

第一轮按「搬移前的引用方路径」改行，可引用方自己也搬了位置，
打开文件时找不到 → 跳过。这轮直接在现役文档里做精确字符串替换：
    旧：<BASE>/<文件名>
    新：<BASE>/<子目录>/<文件名>
只替换带完整目录前缀的形态，不碰裸名（裸名可能指同目录别的文件）。
快照、照录件、归档、基线、主数据一律跳过。

用法：python -X utf8 tools/_group_fix2_20261109.py [--go]
"""
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scope_common import project_root, is_history, is_redline
from _group_move_20261109 import GROUPS, SNAPSHOT

ROOT = project_root()
BASE = "04_审核记录"
TEXT_EXT = (".md", ".py", ".json", ".csv", ".tsv", ".txt", ".ps1")


def skip(path):
    p = path.replace("\\", "/")
    return (is_history(p) or is_redline(p)
            or any(s in p for s in SNAPSHOT)
            or p.startswith(f"{BASE}/01_体检/")
            or "shop_status_" in p
            or p.endswith("data/ats_master.json")
            or p.endswith("todo_archive.md")
            or p.startswith("tools/refcheck_")
            or p.startswith("tools/01_一次性脚本/")
            or p.endswith("AGENTS.full.md"))   # 全文备份，属历史留痕


def main():
    go = "--go" in sys.argv
    plan = {f: g for f, g in GROUPS.items() if g}
    hits = []
    for cur, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in (".git", "node_modules", "__pycache__", ".git_old_20260921")]
        for fn in files:
            if not fn.lower().endswith(TEXT_EXT):
                continue
            p = os.path.join(cur, fn)
            rel = os.path.relpath(p, ROOT).replace("\\", "/")
            if skip(rel):
                continue
            try:
                txt = open(p, encoding="utf-8", errors="ignore").read()
            except OSError:
                continue
            new = txt
            changed = 0
            for f, sub in plan.items():
                old = f"{BASE}/{f}"
                if old in new:
                    new = new.replace(old, f"{BASE}/{sub}/{f}")
                    changed += new.count(f"{BASE}/{sub}/{f}") and 1
            if new != txt:
                n = txt.count(BASE + "/")
                hits.append((rel, n))
                if go:
                    open(p, "w", encoding="utf-8", newline="").write(new)
    print(f"{'已改' if go else '待改'} {len(hits)} 个文件：")
    for rel, n in hits:
        print(f"  {rel}")
    if not go:
        print("\n干跑结束。加 --go 执行。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
