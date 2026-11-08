# -*- coding: utf-8 -*-
"""门口体检：`00_Inbox` 根层每件东西，现在还有谁在用。

用法：
    python -X utf8 tools/inbox_check.py
    python -X utf8 tools/inbox_check.py --json

分三类：
  · 可以搬 —— 没人引用，也不是红线区，搬到子目录或归档都安全
  · 要留 —— 还有现役文档提到它，搬之前得先改那几处路径
  · 别碰 —— 红线清单锁着、或本身在红线区

2026-11-08 改成一次搜索查完所有文件（原来逐件起子进程，18 件要跑 18 次全仓扫描）。

退出码：0 = 门口没超过 15 件；1 = 超过 15 件（该收拾了）；2 = 根层缺东西。
"""

import json
import os
import sys

from scope_common import project_root
from who_mentions import scan

ROOT = project_root()
INBOX = os.path.join(ROOT, "00_Inbox")
LIMIT = 15


def check():
    if not os.path.isdir(INBOX):
        return None
    files = sorted(f for f in os.listdir(INBOX)
                   if os.path.isfile(os.path.join(INBOX, f)))
    if not files:
        return []
    result = scan(files)  # 一次全仓搜索，结果按文件名分开
    rows = []
    for f in files:
        d = result.get(f)
        if not d:
            continue
        g = d["groups"]
        rows.append({"name": f, "active": len(g["active"]), "ok": len(g["ok"]),
                     "history": len(g["history"]), "redline": len(g["redline"]),
                     "locked": d["locked"],
                     "sample": [l[:140] for l in g["active"][:3]]})
    return rows


def main():
    rows = check()
    if rows is None:
        print("找不到 00_Inbox 目录。")
        return 2

    if "--json" in sys.argv:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
        return 0 if len(rows) <= LIMIT else 1

    movables = [r for r in rows if r["active"] == 0 and not r["locked"]]
    locked = [r for r in rows if r["locked"]]
    keeps = [r for r in rows if r["active"] > 0 and not r["locked"]]

    print(f"门口一共 {len(rows)} 件（建议不超过 {LIMIT} 件）\n")
    print(f"可以搬：{len(movables)} 件 —— 没人引用，不在红线区")
    for r in movables:
        print(f"    {r['name']}")
    print(f"\n要留：{len(keeps)} 件 —— 还有文档提到它")
    for r in keeps:
        print(f"    [{r['active']:>2} 处] {r['name']}")
    print(f"\n别碰：{len(locked)} 件 —— 红线清单锁着，或在红线区里")
    for r in locked:
        print(f"    {r['name']}")

    print()
    if len(rows) > LIMIT:
        print(f"门口有 {len(rows)} 件，比建议上限多 {len(rows) - LIMIT} 件。")
        if movables:
            print("下一步：把上面「可以搬」的挑几件移走，搬之前先跑一次")
            print("        python -X utf8 tools/who_mentions.py 文件名")
        else:
            print("剩下的都有引用或锁着。要再收，得先改那些文档里的路径。")
        return 1
    print("门口不挤，不用收拾。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
