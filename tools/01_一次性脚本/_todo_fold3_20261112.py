# -*- coding: utf-8 -*-
"""把 todo.md 里已完成的历史阶段（十三~十九）原样搬进 todo_archive.md。

只搬不改：按行号整段切，逐字节写进存档；主文件只保留下来的行。
两处指针（头部范围说明、待办表里指向阶段十七）由手写工具改，本脚本不碰文字。

用法：
    python -X utf8 tools/01_一次性脚本/_todo_fold3_20261112.py          # 干跑
    python -X utf8 tools/01_一次性脚本/_todo_fold3_20261112.py --go      # 执行
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TODO = os.path.join(ROOT, ".codebuddy", "todo.md")
ARCHIVE = os.path.join(ROOT, ".codebuddy", "todo_archive.md")

# 保留：L1-42（头部 + 阶段二十二/二十一/二十）、L66-82（还没做完的事）
# 搬走：L43-65（阶段十九/十八）、L83-144（阶段十七~十三）
KEEP = [(1, 42), (66, 82)]
MOVE = [(43, 65), (83, 144)]


def seg(lines, ranges):
    out = []
    for a, b in ranges:
        out.extend(lines[a - 1:b])
    return out


def main():
    go = "--go" in sys.argv
    raw = open(TODO, "rb").read()
    lines = raw.decode("utf-8").splitlines(keepends=True)
    keep = seg(lines, KEEP)
    move = seg(lines, MOVE)

    print(f"原文件 {len(lines)} 行 / {len(raw)} 字节")
    print(f"保留 {len(keep)} 行，搬走 {len(move)} 行")
    print("搬走的阶段：" + "、".join(
        l.strip() for l in move if l.startswith("## 阶段")))

    if not go:
        print("\n干跑结束。加 --go 执行。")
        return 0

    header = ("\n## 阶段十三到十九（2026-11-12 原样搬来）\n\n"
              "> 一个字没改，按行号整段搬。里面还没做完的事已摘在 `todo.md` 的待办汇总表里。\n\n")
    with open(ARCHIVE, "a", encoding="utf-8", newline="") as fh:
        fh.write(header)
        fh.writelines(move)

    with open(TODO, "w", encoding="utf-8", newline="") as fh:
        fh.writelines(keep)

    # 双端校验：搬走的每行都逐字出现在存档里；主文件行数守恒
    arc = open(ARCHIVE, encoding="utf-8").read()
    now = open(TODO, encoding="utf-8").read().splitlines(keepends=True)
    missing = [l for l in move if l.rstrip("\r\n") and l.rstrip("\r\n") not in arc]
    ok = (not missing) and (len(now) == len(keep))
    print(f"\n落盘：主文件 {len(now)} 行，存档追加 {len(move)} 行")
    print(f"校验：逐行缺失 {len(missing)}，行数守恒 {'✅' if len(now) == len(keep) else '❌'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
