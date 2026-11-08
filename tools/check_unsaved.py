# -*- coding: utf-8 -*-
"""看看有没有「改了却忘了存到云端」的文件。

用法：
    python -X utf8 tools/check_unsaved.py
    python -X utf8 tools/check_unsaved.py --json

只列「已经入库、内容被改过、但还没提交」的文件。
新写的、还没入库的文件不在这里（那些要自己判断该不该存）。

输出分两组：
  · 别人可能正在写的目录 —— 这些长期有改动，别替人家存
  · 其它 —— 提交前看一眼，多半是自己改完忘了存

退出码：0 = 没发现「其它」；1 = 有几个要看一下。
"""

import json
import os
import subprocess
import sys

from scope_common import project_root

ROOT = project_root()

# 别的会话长期在写的地方。这些改动一直在，不算「忘了存」。
# 2026-11-08 现场核对过；以后发现新地方，往这里加一行就行。
BUSY = (
    "00_Inbox/2026年10月28日商品优化/",
    "00_Inbox/客户档案/",
    "00_Inbox/whatsapp聊天记录/",
    "00_Inbox/20261105_UK_StoneArt",
    "03_distilled/02_客户档案.md",
    "03_distilled/ATS业务交接档案/02_",
    ".codebuddy/automations/",
    "06_Prompt/00_索引.md",
    "11_单据/Ascender/06_情报梳理/00_索引_情报梳理.md",
    ".codebuddy/plans/",
)


def changed_but_not_saved():
    q = subprocess.run(["git", "-c", "core.quotepath=false", "status", "--porcelain"],
                       cwd=ROOT, capture_output=True, text=True)
    out = []
    for line in (q.stdout or "").splitlines():
        # 只取「已跟踪、工作区改过」的；?? 是新文件，不在这管
        if line.startswith(" M") or line.startswith("M ") or line.startswith("MM"):
            out.append(line[3:].strip().strip('"'))
    return sorted(out)


def split(files):
    busy, other = [], []
    for f in files:
        p = f.replace("\\", "/")
        (busy if any(p.startswith(b) for b in BUSY) else other).append(f)
    return busy, other


def main():
    files = changed_but_not_saved()
    busy, other = split(files)

    if "--json" in sys.argv:
        print(json.dumps({"all": files, "busy": busy, "other": other},
                         ensure_ascii=False, indent=2))
        return 1 if other else 0

    print("改了还没存到云端的：%d 个" % len(files))
    if busy:
        print("  别的会话在写、先别动：%d 个" % len(busy))
        for f in busy[:6]:
            print("    · " + f)
        if len(busy) > 6:
            print("    … 还有 %d 个" % (len(busy) - 6))
    if other:
        print("  提交前看一眼（可能是自己改完忘了存）：%d 个" % len(other))
        for f in other[:12]:
            print("    · " + f)
        if len(other) > 12:
            print("    … 还有 %d 个" % (len(other) - 12))
        print("  下一步：确认是自己的改动后，逐个存——")
        print("    git -c core.quotepath=false add -u -- <文件路径>")
        print("  别把一长串路径一次塞给 add，只要有一个写错，整条会失败。")
    elif not busy:
        print("  没有改了没存的文件，干净。")
    else:
        print("  除上面那些，没有别的漏存。")
    return 1 if other else 0


if __name__ == "__main__":
    sys.exit(main())
