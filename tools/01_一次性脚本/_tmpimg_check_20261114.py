# -*- coding: utf-8 -*-
"""只读：查 00_Inbox 根层那批 `_` 前缀临时图有没有被跟踪 / 被引用。"""

import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BASE = os.path.join(ROOT, "00_Inbox")

cands = sorted(f for f in os.listdir(BASE)
               if os.path.isfile(os.path.join(BASE, f))
               and f.startswith("_") and not f.startswith("_网页AI")
               and f.lower().endswith((".png", ".txt", ".jpg", ".json")))

print("候选临时文件 %d 件" % len(cands))
tracked = []
untracked = []
for f in cands:
    rel = "00_Inbox/" + f
    q = subprocess.run(["git", "-c", "core.quotepath=false", "ls-files", "--", rel],
                       cwd=ROOT, capture_output=True, text=True)
    (tracked if (q.stdout or "").strip() else untracked).append(f)
print("  git 已跟踪 %d 件 / 未跟踪 %d 件" % (len(tracked), len(untracked)))
if tracked:
    for f in tracked:
        print("    已跟踪: " + f)

# 全仓按文件名精确搜引用（排除这些文件自身、.git、二进制）
ref = {}
for f in cands:
    q = subprocess.run(["git", "-c", "core.quotepath=false", "grep", "-I", "-l", "-F",
                        "--", f, "--", "*.md", "*.py", "*.json", "*.csv", "*.tsv"],
                       cwd=ROOT, capture_output=True, text=True)
    hits = [x.strip() for x in (q.stdout or "").splitlines() if x.strip()]
    if hits:
        ref[f] = hits
print("\n被文档/脚本按名字提到的：%d 件" % len(ref))
for f, hits in ref.items():
    print("  %s <- %s" % (f, hits[:3]))

print("\n文件大小合计：%.1f MB" % (sum(os.path.getsize(os.path.join(BASE, f))
                                     for f in cands) / 1024 / 1024))
