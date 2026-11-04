# -*- coding: utf-8 -*-
"""工作区定向清理：删除指定的空目录、缓存目录与临时文件。

原则：
  1. 默认 dry-run，只出计划不落刀；必须显式 --go 才执行；
  2. 绝不使用 shutil.rmtree（CodeBuddy shim 下会失败），一律 os.remove + os.rmdir 自底向上；
  3. 执行前写清理日志 CSV，记录逐条结果与释放字节；
  4. 不碰任何未在参数中显式列出的路径，拒绝全量清理。

用法：
  python tools/04_磁盘与运维工具/cleanup_workspace.py "New folder" "node-compile-cache"          # dry-run
  python tools/04_磁盘与运维工具/cleanup_workspace.py --go "New folder" "node-compile-cache"     # 真删
"""
import csv
import json
import os
import sys
import time


def plan_targets(targets):
    """逐条核查目标，返回可执行清单与不可执行原因。"""
    ok, bad = [], []
    for t in targets:
        if os.path.isfile(t):
            ok.append({"path": t, "type": "file",
                       "kb": round(os.path.getsize(t) / 1024, 1)})
        elif os.path.isdir(t):
            files = [os.path.join(r, f) for r, _, fs in os.walk(t) for f in fs]
            size = sum(os.path.getsize(f) for f in files)
            ok.append({"path": t, "type": "dir", "files": len(files),
                       "mb": round(size / 1048576, 2)})
        else:
            bad.append({"path": t, "reason": "路径不存在"})
    return ok, bad


def execute(item):
    """按清单执行删除，返回实际释放字节数。"""
    p = item["path"]
    if item["type"] == "file":
        size = os.path.getsize(p)
        os.remove(p)
        return size
    all_files = [os.path.join(r, f) for r, _, fs in os.walk(p) for f in fs]
    size = sum(os.path.getsize(f) for f in all_files)
    for f in all_files:
        os.remove(f)
    for r, ds, _ in os.walk(p, topdown=False):
        for d in ds:
            os.rmdir(os.path.join(r, d))
    os.rmdir(p)
    return size


def main():
    a = sys.argv[1:]
    go = "--go" in a
    targets = [x for x in a if x != "--go"]
    if not targets:
        sys.exit("[FAIL] 未指定任何目标路径。本脚本不执行全量清理，必须逐条列出。")

    ok, bad = plan_targets(targets)
    print(json.dumps({"mode": "EXECUTE" if go else "DRY-RUN",
                      "will_process": ok, "skipped": bad},
                     ensure_ascii=False, indent=1))
    if not ok:
        sys.exit("[FAIL] 没有可处理的目标。")
    if not go:
        print("\n[DRY-RUN] 以上为计划，未删除任何内容。确认无误后追加 --go 执行。")
        return

    os.makedirs("implementation", exist_ok=True)
    log = "implementation/_cleanup_log_%s.csv" % time.strftime("%Y%m%d_%H%M%S")
    freed, rows = 0, []
    for it in ok:
        try:
            n = execute(it)
            freed += n
            rows.append([it["path"], it["type"], "deleted", n])
        except Exception as e:
            rows.append([it["path"], it["type"], "FAILED: %s" % e, 0])
    with open(log, "w", newline="", encoding="utf-8-sig") as f:
        csv.writer(f).writerows([["路径", "类型", "结果", "释放字节"]] + rows)
    print("\n[OK] 已处理 %d 项，释放 %.2f MB；日志：%s"
          % (len(rows), freed / 1048576, log))


if __name__ == "__main__":
    main()