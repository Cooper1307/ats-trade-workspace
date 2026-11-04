# -*- coding: utf-8 -*-
"""目录 ≤10 治理通用分组脚本：映射表驱动，干跑/冲突预检/git mv/执行日志追加。

用法（在 .py 里定义 TASKS 后调用，或由批次脚本 import）：
    from _split_20261104 import run
    run(TASKS, log_path)
TASKS: list of (base_rel_dir, {group_name: [filename, ...]})
"""
import os
import subprocess
import sys
import time

ROOT = r"D:\MyData\projects\01-活跃项目\07_外贸业务"
GO = "--go" in sys.argv


def tracked(rel):
    p = subprocess.run(["git", "ls-files", "--", rel], cwd=ROOT,
                       capture_output=True, text=True)
    return bool((p.stdout or "").strip())


def run(tasks, log_rel, note=""):
    """tasks: [(base, {group: [names]})]; 返回 (moved, skipped, log_rows)"""
    rows, moved, skipped = [], 0, 0
    for base, groups in tasks:
        base_abs = os.path.join(ROOT, base)
        if not os.path.isdir(base_abs):
            print("MISS BASE", base)
            continue
        for grp, names in groups.items():
            gdir = os.path.join(base_abs, grp)
            if GO and not os.path.isdir(gdir):
                os.makedirs(gdir, exist_ok=True)
            for n in names:
                src_rel = (base + "/" + n).replace("\\", "/")
                dst_rel = (base + "/" + grp + "/" + n).replace("\\", "/")
                src, dst = os.path.join(ROOT, src_rel.replace("/", os.sep)), os.path.join(ROOT, dst_rel.replace("/", os.sep))
                if not os.path.isfile(src):
                    print("  MISS ", src_rel); skipped += 1; continue
                if os.path.exists(dst):
                    print("  EXIST", dst_rel); skipped += 1; continue
                rows.append((src_rel, dst_rel, os.path.getsize(src), grp))
                if GO:
                    try:
                        if tracked(src_rel):
                            subprocess.run(["git", "-c", "core.quotepath=false", "mv", "--",
                                            src_rel, dst_rel], cwd=ROOT, check=True)
                        else:
                            os.rename(src, dst)
                    except Exception as e:
                        print("  ERR  ", src_rel, e); skipped += 1; rows.pop(); continue
                moved += 1
                print(("  GO   " if GO else "  DRY  "), dst_rel)
    print(f"\n{'[apply]' if GO else '[dry-run]'} 移动 {moved}  跳过 {skipped}  映射 {len(rows)} 条")

    logp = os.path.join(ROOT, log_rel.replace("/", os.sep))
    if GO:
        os.makedirs(os.path.dirname(logp), exist_ok=True)
        with open(logp, "a", encoding="utf-8") as fh:
            fh.write(f"\n## 执行 {time.strftime('%Y-%m-%d %H:%M:%S')} {note}\n\n")
            fh.write("| 原路径 | 新路径 | 字节 | 分组 |\n|---|---|---:|---|\n")
            for a, b, sz, g in rows:
                fh.write(f"| `{a}` | `{b}` | {sz} | {g} |\n")
            fh.write(f"\n合计 {len(rows)} 条；跳过 {skipped}。回滚：按表反向 `git mv`。\n")
        print("[log]", logp)
    return moved, skipped, rows
