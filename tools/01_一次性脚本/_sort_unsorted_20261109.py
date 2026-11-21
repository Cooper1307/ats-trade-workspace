# -*- coding: utf-8 -*-
"""把 00_Inbox/未整理 根层的散件按类型分进 3 个子格。

图片 → 01_图片；pdf/md/markdown/txt → 02_文档与说明；
json/xml/csv/xlsx → 03_数据与模板；其它留根层并在末尾列出。

用法：python -X utf8 tools/01_一次性脚本/_sort_unsorted_20261109.py [--go]
"""
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scope_common import project_root

ROOT = project_root()
D = "00_Inbox/未整理"
GROUPS = {
    "01_图片": {".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".svg"},
    "02_文档与说明": {".pdf", ".md", ".markdown", ".txt", ".doc", ".docx"},
    "03_数据与模板": {".json", ".xml", ".csv", ".xlsx", ".tsv", ".yaml", ".yml"},
}


def which(name):
    ext = os.path.splitext(name)[1].lower()
    for sub, exts in GROUPS.items():
        if ext in exts:
            return sub
    return None


def main():
    go = "--go" in sys.argv
    files = sorted(f for f in os.listdir(os.path.join(ROOT, D))
                   if os.path.isfile(os.path.join(ROOT, D, f)) and f != "00_索引.md")
    plan, stay = {}, []
    for f in files:
        sub = which(f)
        (plan.__setitem__(f, sub) if sub else stay.append(f))

    from collections import Counter
    c = Counter(plan.values())
    print(f"{D} 根层 {len(files)} 件：分类 {len(plan)} 件，留根层 {len(stay)} 件")
    for k in GROUPS:
        print(f"  {k}: {c.get(k, 0)} 件")
    if stay:
        print("  留根层（扩展名不在规则里）：" + "、".join(stay))

    if not go:
        print("\n干跑结束。加 --go 执行。")
        return 0

    for f, sub in plan.items():
        s = f"{D}/{f}"
        d = f"{D}/{sub}/{f}"
        os.makedirs(os.path.join(ROOT, os.path.dirname(d.replace("/", os.sep))), exist_ok=True)
        q = subprocess.run(["git", "-c", "core.quotepath=false", "ls-files", "--", s],
                           cwd=ROOT, capture_output=True, text=True)
        if (q.stdout or "").strip():
            subprocess.run(["git", "-c", "core.quotepath=false", "mv", "--", s, d],
                           cwd=ROOT, check=False)
        else:
            shutil.move(os.path.join(ROOT, s.replace("/", os.sep)),
                        os.path.join(ROOT, d.replace("/", os.sep)))
    print(f"\n搬移 {len(plan)} 件完成。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
