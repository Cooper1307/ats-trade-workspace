# -*- coding: utf-8 -*-
"""看 19 间屋子的件数有没有涨回去，顺带查索引数字过没过期。

件数口径：每间屋子的「根层文件 + 根层子夹」。运行时产物 `__pycache__`
不算（它随用随变，算进去会误报）。

用法：
    python -X utf8 tools/folder_budget.py                 # 说人话，≤8 行
    python -X utf8 tools/folder_budget.py --check        # 和上次快照比，回弹返回 1
    python -X utf8 tools/folder_budget.py --check-index  # 报出索引里过期的行号
    python -X utf8 tools/folder_budget.py --json         # 给别的脚本读
    python -X utf8 tools/folder_budget.py --save         # 存成下次的对照

只报不改：本脚本绝不写任何 md 文件。索引数字要改，请用手写工具。
"""

import json
import os
import re
import sys
import time
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scope_common import project_root

ROOT = project_root()
SNAPSHOT = os.path.join(ROOT, ".codebuddy", "audit", "folder_budget_last.json")
INDEX = os.path.join(ROOT, "00_目录索引.md")
LIMIT_EACH = 10              # 达标线
GROW_ALERT = 3               # 单间屋子比上次多几件要提醒

# 屋子 → 索引总览表里的写法（用于 --check-index）
# 不在这里的屋子不参与索引数字核对（例如「一眼总览」没列的隐藏目录）
INDEX_ROW = re.compile(r"^\|\s*`([^`]+)/`\s*\|.*?\|\s*(\d+)\s*\|", re.M)


def measure():
    """一次遍历，返回每间屋子的件数与达标情况。不递归。"""
    rooms = {}
    for name in sorted(os.listdir(ROOT)):
        p = os.path.join(ROOT, name)
        if not os.path.isdir(p) or name.startswith("."):
            continue
        try:
            entries = os.listdir(p)
        except OSError:
            continue
        files = sum(1 for e in entries if os.path.isfile(os.path.join(p, e)))
        dirs = sum(1 for e in entries
                   if os.path.isdir(os.path.join(p, e)) and e != "__pycache__")
        rooms[name] = files + dirs
    ok = sorted(k for k, v in rooms.items() if v <= LIMIT_EACH)
    return {
        "rooms": rooms,
        "ok_count": len(ok),
        "ok_rooms": ok,
        "over": {k: v for k, v in rooms.items() if v > LIMIT_EACH},
    }


def temp_growth():
    """临时脚本与运行日志有没有越堆越多。只读，不改。"""
    tools = os.path.join(ROOT, "tools")
    underscore = []
    if os.path.isdir(tools):
        underscore = sorted(f for f in os.listdir(tools)
                            if f.startswith("_") and os.path.isfile(os.path.join(tools, f)))
    logs = os.path.join(tools, "02_运行日志")
    recent_logs = []
    if os.path.isdir(logs):
        cut = time.time() - 2 * 86400
        recent_logs = sorted(f for f in os.listdir(logs)
                             if os.path.isfile(os.path.join(logs, f))
                             and os.path.getmtime(os.path.join(logs, f)) > cut)
    return {"underscore_scripts": underscore, "recent_logs": recent_logs}


def check_index(d):
    """把总览表里的件数和实测比，报出不一致的行号。只读。"""
    if not os.path.isfile(INDEX):
        return [("索引文件不存在", 0, 0)]
    lines = open(INDEX, encoding="utf-8").read().splitlines()
    bad = []
    for i, line in enumerate(lines, 1):
        m = re.match(r"^\|\s*`([^`]+)/`\s*\|.*?\|\s*(\d+)\s*\|", line)
        if not m:
            continue
        key = m.group(1).rstrip("/")
        written = int(m.group(2))
        # 索引里用的名字可能带后缀，找最长匹配
        actual = d["rooms"].get(key)
        if actual is None:
            cand = [v for k, v in d["rooms"].items() if k.startswith(key) or key.startswith(k)]
            actual = cand[0] if len(cand) == 1 else None
        if actual is not None and written != actual:
            bad.append((i, key, written, actual))
    return bad


def load_snapshot():
    if not os.path.isfile(SNAPSHOT):
        return None
    try:
        return json.load(open(SNAPSHOT, encoding="utf-8"))
    except (ValueError, OSError):
        return None


def main():
    d = measure()
    t = temp_growth()

    if "--save" in sys.argv:
        os.makedirs(os.path.dirname(SNAPSHOT), exist_ok=True)
        payload = {"measured_at": datetime.now().isoformat(timespec="seconds"),
                   **d, "temp": {"underscore_count": len(t["underscore_scripts"]),
                                 "recent_log_count": len(t["recent_logs"])}}
        json.dump(payload, open(SNAPSHOT, "w", encoding="utf-8"),
                  ensure_ascii=False, indent=2)
        print(f"快照已存：{d['ok_count']} 间达标，共 {len(d['rooms'])} 间屋子。")
        return 0

    if "--json" in sys.argv:
        print(json.dumps({**d, "temp": {k: len(v) for k, v in t.items()},
                          "index_bad": check_index(d)}, ensure_ascii=False, indent=2))
        return 0

    if "--check-index" in sys.argv:
        bad = check_index(d)
        if not bad:
            print("索引件数：全部对得上，没有过期行。")
            return 0
        print(f"索引件数：{len(bad)} 行对不上（只报不改，请用手写工具改）：")
        for i, key, written, actual in bad:
            print(f"  L{i}  {key}  写的 {written}，实际 {actual}")
        return 1

    if "--check" in sys.argv:
        prev = load_snapshot()
        if prev is None:
            print("还没有上次的快照。先跑一次 `folder_budget.py --save` 存个对照。")
            return 0
        grow = {k: d["rooms"][k] - prev["rooms"].get(k, 0)
                for k in d["rooms"] if d["rooms"].get(k, 0) - prev["rooms"].get(k, 0) >= GROW_ALERT}
        dropped = sorted(set(prev.get("ok_rooms", [])) - set(d["ok_rooms"]))
        tu = len(t["underscore_scripts"])
        prev_tu = prev.get("temp", {}).get("underscore_count", 0)
        bad = bool(grow or dropped or tu > prev_tu)
        print(f"件数对照：达标 {prev.get('ok_count', '?')} → {d['ok_count']} 间；"
              f"涨超 {GROW_ALERT} 件的屋子 {len(grow)} 间；掉出达标 {len(dropped)} 间。")
        for k, n in sorted(grow.items(), key=lambda x: -x[1])[:4]:
            print(f"  {k} 多了 {n} 件")
        for k in dropped[:4]:
            print(f"  {k} 掉出达标")
        if tu > prev_tu:
            print(f"  tools 根层 `_` 前缀脚本 {prev_tu} → {tu} 个，用完该归档了")
        if not bad:
            print("没有回弹。")
        else:
            print("下一步：看是正常新增还是该收拾了；别急着搬文件。")
        return 1 if bad else 0

    # 默认：≤8 行结论
    prev = load_snapshot()
    delta = ""
    if prev:
        delta = f"；上次 {prev.get('ok_count', '?')} 间"
    print(f"19 间屋子：{d['ok_count']} 间不超过 {LIMIT_EACH} 件{delta}。")
    worst = sorted(d["over"].items(), key=lambda x: -x[1])[:3]
    print("  最挤的：" + "、".join(f"{k} {v} 件" for k, v in worst))
    print(f"  tools 根层 `_` 前缀脚本 {len(t['underscore_scripts'])} 个；"
          f"近两天新增运行日志 {len(t['recent_logs'])} 件。")
    print("  想看回弹加 --check；想查索引数字加 --check-index；存对照加 --save。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
