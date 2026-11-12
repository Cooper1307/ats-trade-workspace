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
    "设计文件/00_索引.md",
    "11_单据/Ascender/06_情报梳理/00_索引_情报梳理.md",
    ".codebuddy/plans/",
)


def changed_but_not_saved():
    """返回 (改了没存的, 删了没存的) 两组。

    2026-11-09 补「删了没存」：上一批 5 个技能文件被磁盘删除后，这工具没抓到
    （当时只认 M 态）。删除和改动一样都是「没存到云端」，漏了就是活没干完。
    """
    q = subprocess.run(["git", "-c", "core.quotepath=false", "status", "--porcelain"],
                       cwd=ROOT, capture_output=True, text=True)
    modified, deleted = [], []
    for line in (q.stdout or "").splitlines():
        code, path = line[:2], line[3:].strip().strip('"')
        if code in (" M", "M ", "MM"):
            modified.append(path)
        elif code in (" D", "D ", "MD"):
            deleted.append(path)
    return sorted(modified), sorted(deleted)


def split(files):
    busy, other = [], []
    for f in files:
        p = f.replace("\\", "/")
        (busy if any(p.startswith(b) for b in BUSY) else other).append(f)
    return busy, other


def main():
    files, deleted = changed_but_not_saved()
    busy, other = split(files)
    dbusy, dother = split(deleted)

    # 长期未收尾：只在 --stale 时看，默认输出一行不加。
    # 天数用文件最后写入时间估（Git 不记「改动发生时间」），删除态没有磁盘文件，如实说估不了。
    if "--stale" in sys.argv:
        import time
        rows = []
        for f in files:
            p = os.path.join(ROOT, f.replace("/", os.sep))
            if os.path.isfile(p):
                rows.append(((time.time() - os.path.getmtime(p)) / 86400, f))
        rows.sort(reverse=True)
        print("改动停得最久的（按文件最后写入时间估）：")
        for days, f in rows[:6]:
            print("  %3.0f 天  %s" % (days, f))
        if deleted:
            print("  另有 %d 个删除态文件，磁盘上已无，天数估不了" % len(deleted))
        print("  下一步：看是不是半完成的改名；别替别的会话收尾。")
        return 0

    if "--json" in sys.argv:
        print(json.dumps({"all": files, "busy": busy, "other": other,
                          "deleted": deleted, "deleted_busy": dbusy,
                          "deleted_other": dother},
                         ensure_ascii=False, indent=2))
        return 1 if (other or dother) else 0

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
    if deleted:
        print("\n删了还没存到云端的：%d 个（删除也要提交才算收尾）" % len(deleted))
        for f in (dother or dbusy)[:8]:
            print("    · " + f)
        if len(deleted) > 8:
            print("    … 还有 %d 个" % (len(deleted) - 8))
        if dother:
            print("  下一步：确认是有意删的，逐个提交删除——")
            print("    git -c core.quotepath=false add -u -- <文件路径>")
        else:
            print("  （都在别的会话在写的目录里，先别动）")
    return 1 if (other or dother) else 0


if __name__ == "__main__":
    sys.exit(main())
