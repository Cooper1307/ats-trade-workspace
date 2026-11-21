# -*- coding: utf-8 -*-
"""09_知识库 分组搬移：92 件平铺 → 4 个新格（按名字规则分，不逐条列举）。

  · 编号模块正本（01_xxx_kb.md / _CN.md / 16a） → 01_模块正本/
  · ATS_*_v2/v3_20261104.docx（整册 Word 交付件） → 02_成品导出/
  · kb_* / ATS_*.xlsx / _cleanup_log → 03_数据与核对/
  · _internal_* / _扩展编写契约 / knowledge_base_assets / plan.md → 04_内部治理/
  · README.md 被照录件锁住 → 留根层

用法：python -X utf8 tools/_group_move_09_20261109.py [--go]
"""
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scope_common import project_root

ROOT = project_root()
BASE = "09_阿里后台AI知识库"


def classify(name):
    if name in ("00_索引.md", "README.md"):
        return None
    if re.match(r"^\d+[a-z]?_", name) and name.endswith(".md"):
        return "01_模块正本"
    if name.startswith("ATS_") and name.endswith(".docx"):
        return "02_成品导出"
    if name.startswith("kb_") or name.startswith("_cleanup_log") \
            or (name.startswith("ATS_") and name.endswith((".xlsx", ".csv"))):
        return "03_数据与核对"
    if name.startswith("_internal_") or name.startswith("_扩展编写契约") \
            or name in ("knowledge_base_assets.md", "plan.md"):
        return "04_内部治理"
    return None


def main():
    go = "--go" in sys.argv
    files = sorted(f for f in os.listdir(os.path.join(ROOT, BASE))
                   if os.path.isfile(os.path.join(ROOT, BASE, f)))
    plan = {f: classify(f) for f in files}
    to_move = {f: s for f, s in plan.items() if s}
    stay = [f for f, s in plan.items() if not s]

    from collections import Counter
    c = Counter(to_move.values())
    print(f"{BASE} 根层 {len(files)} 件：搬 {len(to_move)} 件，留根层 {len(stay)} 件")
    for k, v in sorted(c.items()):
        print(f"  {k}: {v} 件")
    print("  留根层：" + "、".join(stay))

    if not go:
        print("\n干跑结束。加 --go 执行。")
        return 0

    moved = 0
    for f, sub in to_move.items():
        s = f"{BASE}/{f}"
        d = f"{BASE}/{sub}/{f}"
        os.makedirs(os.path.join(ROOT, os.path.dirname(d.replace("/", os.sep))), exist_ok=True)
        q = subprocess.run(["git", "-c", "core.quotepath=false", "ls-files", "--", s],
                           cwd=ROOT, capture_output=True, text=True)
        if (q.stdout or "").strip():
            subprocess.run(["git", "-c", "core.quotepath=false", "mv", "--", s, d],
                           cwd=ROOT, check=False)
        else:
            os.replace(os.path.join(ROOT, s.replace("/", os.sep)),
                       os.path.join(ROOT, d.replace("/", os.sep)))
        moved += 1
    print(f"\n搬移 {moved} 件完成。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
