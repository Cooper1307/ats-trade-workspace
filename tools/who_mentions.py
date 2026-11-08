# -*- coding: utf-8 -*-
"""查「谁提到了这个文件」。搬文件、改名字之前先跑一下。

用法：
    python -X utf8 tools/who_mentions.py 文件名
    python -X utf8 tools/who_mentions.py 文件名 另一个文件名
    python -X utf8 tools/who_mentions.py 文件名 --json

给多个名字时**只跑一次全仓搜索**，结果按名字分开（2026-11-08 改）。
输出分四组：
  · 已经对上 —— 写的是这个文件现在的路径，不用动
  · 要跟着改 —— 还写着裸名或旧路径，搬走前得改
  · 当时的记录 —— 整理报告、日志、快照、搬动对照表里提到旧名字，按约定不改
  · 红线清单里的引用 —— 禁改

退出码：0 = 查完了（有没有引用都算查完），2 = 没给文件名。
"""

import argparse
import json
import os
import subprocess
import sys

from scope_common import is_history, is_redline, is_governance, project_root

ROOT = project_root()
TEXT_GLOBS = ("*.md", "*.py", "*.json", "*.ps1", "*.js", "*.csv", "*.txt", "*.html")

# 搬动记录：里面按设计就写着旧名字，不是引用方
MOVE_RECORDS = ("rename_map", "_inbox_tidy_", "_roots_split_", "_tools_split_",
                "_root_temp_archive_", "tools/_archive/")


def all_paths(names):
    """一次遍历把每个名字现在在哪都找出来。图片和表格没入库，所以 Git + 磁盘都翻。"""
    wanted = set(names)
    found = {n: set() for n in wanted}
    q = subprocess.run(["git", "-c", "core.quotepath=false", "ls-files"],
                       cwd=ROOT, capture_output=True, text=True)
    for l in (q.stdout or "").splitlines():
        l = l.strip().replace("\\", "/")
        b = os.path.basename(l)
        if b in found:
            found[b].add(l)
    for cur, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in (".git", "node_modules", "__pycache__")]
        for f in files:
            if f in found:
                found[f].add(os.path.relpath(os.path.join(cur, f), ROOT).replace("\\", "/"))
    return {n: sorted(v) for n, v in found.items()}


def grep_once(names):
    """一次 git grep 查完所有名字，再按行里出现的名字分组。"""
    hits = {n: [] for n in names}
    cmd = ["git", "-c", "core.quotepath=false", "grep", "-I", "-n", "--fixed-strings"]
    for n in names:
        cmd += ["-e", n]
    cmd += ["--", *TEXT_GLOBS]
    q = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    for l in (q.stdout or "").splitlines():
        if not l.strip():
            continue
        for n in names:
            if n in l:
                hits[n].append(l)
    return hits


def classify(line, name, paths):
    src = line.split(":", 1)[0].replace("\\", "/")
    if is_redline(src):
        return "redline"
    if is_history(src) or is_governance(src) or any(m in src for m in MOVE_RECORDS):
        return "history"
    src_dir = os.path.dirname(src)
    for p in paths:
        pn = p.replace("\\", "/")
        if pn in line:
            return "ok"
        if src_dir and pn.startswith(src_dir + "/") and pn[len(src_dir) + 1:] in line:
            return "ok"
        # 同一个目录里写裸名互相指，搬走后仍找得到 → 不用动
        if os.path.dirname(p) == src_dir:
            return "ok"
    # 目录说明书里「如 xx、xx」是举例，不是路径声明
    if src.endswith("00_索引.md") and any(w in line for w in ("如 ", "例如", "包括")):
        return "history"
    return "active"


def scan(names):
    """给多个文件名，一次搜索出全部结果。供别的脚本直接 import，不另起进程。"""
    names = [os.path.basename(n.replace("\\", "/")) for n in names]
    names = list(dict.fromkeys(names))
    if not names:
        return {}
    paths_map = all_paths(names)
    hits = grep_once(names)
    out = {}
    for name in names:
        paths = paths_map.get(name, [])
        groups = {"ok": [], "active": [], "history": [], "redline": []}
        for l in hits.get(name, []):
            groups[classify(l, name, paths)].append(l)
        locked = any(is_redline(p) for p in paths) or any(
            "00_README_引用清单" in l for l in groups["redline"])
        out[name] = {"now": paths, "groups": groups, "locked": locked}
    return out


def main():
    ap = argparse.ArgumentParser(description="查谁提到了这个文件（搬文件前先跑）")
    ap.add_argument("names", nargs="*", help="文件名或路径片段，可给多个")
    ap.add_argument("--json", action="store_true", help="输出机器可读的结果")
    args = ap.parse_args()
    if not args.names:
        print("要给一个文件名。例：python -X utf8 tools/who_mentions.py 00_索引.md")
        return 2

    out = scan(args.names)
    if args.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0

    for name, d in out.items():
        print(f"\n查：{name}")
        if d["now"]:
            print("  现在在：" + "、".join(d["now"][:3]))
        else:
            print("  现在在哪：全仓没找到同名文件（可能已改名）")
        g = d["groups"]
        print(f"  已经写对路径，不用动：{len(g['ok'])} 处")
        print(f"  要跟着改：{len(g['active'])} 处")
        for l in g["active"][:12]:
            print("    " + l[:170])
        if len(g["active"]) > 12:
            print(f"    … 还有 {len(g['active']) - 12} 处")
        print(f"  当时的记录，按约定不改：{len(g['history'])} 处")
        for l in g["history"][:4]:
            print("    " + l[:170])
        if len(g["history"]) > 4:
            print(f"    … 还有 {len(g['history']) - 4} 处")
        print(f"  红线清单里的引用（禁改）：{len(g['redline'])} 处")
        if d["locked"]:
            print("  ⚠ 这个文件被红线清单锁着，或在红线区里 —— 别搬、别改，留原位。")

    total = sum(len(d["groups"]["active"]) for d in out.values())
    print()
    if any(d["locked"] for d in out.values()):
        print("有文件被红线清单锁着。这些引用不用改，文件也别动。")
    elif total:
        print(f"一共 {total} 处要跟着改。把这几行改成新路径，改完再跑一次本命令，")
        print("「要跟着改」应该变成 0 处。")
    else:
        print("没有漏改的引用。搬完记得更新目录里的说明书。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
