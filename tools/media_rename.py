# -*- coding: utf-8 -*-
"""
多媒体文件批量改名工具（默认干跑，--go 才执行）。

模式:
  --list            枚举目录下多媒体文件（相对路径）
  --map mapping.csv 按 CSV 映射改名（两列: relpath,newname，UTF-8，首行表头可省）

用法:
  python -X utf8 media_rename.py --dir "<目录>" --list [--depth 99]
  python -X utf8 media_rename.py --dir "<目录>" --map mapping.csv [--go]

安全检查: 源缺失 / 扩展名被改 / 目标重名 / 映射内重复 / 目标已存在，任一报错即整体中止。
"""
import argparse
import csv
import os
import sys

MEDIA_EXT = {
    ".png", ".jpg", ".jpeg", ".webp", ".avif", ".bmp", ".gif",
    ".mp4", ".mov", ".avi", ".mkv", ".webm", ".heic", ".heif",
}


def walk_media(root, depth):
    out = []
    for dirpath, dirnames, filenames in os.walk(root):
        rel = os.path.relpath(dirpath, root)
        d = 1 if rel == "." else rel.count(os.sep) + 2
        if d > depth:
            dirnames[:] = []
            continue
        for fn in filenames:
            if os.path.splitext(fn)[1].lower() in MEDIA_EXT:
                out.append(os.path.join(dirpath, fn))
    return sorted(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--map", action="append", help="CSV: relpath,newname（可传多次，合并处理）")
    ap.add_argument("--go", action="store_true")
    ap.add_argument("--depth", type=int, default=99)
    ap.add_argument("--filter", help="列表过滤: notprefix:xxx 或 prefix:xxx（按文件名前缀，不区分大小写）")
    args = ap.parse_args()
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    root = os.path.abspath(args.dir)
    files = walk_media(root, args.depth)

    if args.list:
        shown = 0
        for f in files:
            base = os.path.basename(f)
            if args.filter:
                if args.filter.startswith("notprefix:"):
                    pat = args.filter[len("notprefix:"):].lower()
                    if base.lower().startswith(pat):
                        continue
                elif args.filter.startswith("prefix:"):
                    pat = args.filter[len("prefix:"):].lower()
                    if not base.lower().startswith(pat):
                        continue
            print(os.path.relpath(f, root).replace(os.sep, "/"))
            shown += 1
        print("[total]", shown, "/", len(files))
        return

    if not args.map:
        ap.error("需要 --list 或 --map")

    rows = []
    for map_file in args.map:
        with open(map_file, encoding="utf-8-sig", newline="") as fh:
            for r in csv.reader(fh):
                if not r or not r[0].strip():
                    continue
                if r[0].strip().lower() in ("relpath", "old"):
                    continue
                if len(r) < 2 or not r[1].strip():
                    print("[skip] 缺新名:", r[0])
                    continue
                rows.append((r[0].strip().replace("\\", "/"), r[1].strip()))

    index = {}
    for f in files:
        index[os.path.relpath(f, root).replace(os.sep, "/").lower()] = f

    errors, plan, seen_dst, seen_src = [], [], set(), set()
    for rel, new in rows:
        src = index.get(rel.lower())
        if not src:
            errors.append("[miss] " + rel)
            continue
        if rel.lower() in seen_src:
            errors.append("[dupsrc] " + rel)
            continue
        seen_src.add(rel.lower())
        if os.path.splitext(rel)[1].lower() != os.path.splitext(new)[1].lower():
            errors.append("[ext ] %s -> %s" % (rel, new))
            continue
        folder = os.path.dirname(src)
        key = (folder.lower(), new.lower())
        if key in seen_dst:
            errors.append("[dupdst] " + new + "  (同目录)")
            continue
        seen_dst.add(key)
        dst = os.path.join(folder, new.replace("/", os.sep))
        if os.path.exists(dst) and os.path.abspath(dst) != os.path.abspath(src):
            errors.append("[clash] 已存在: " + new)
            continue
        plan.append((src, dst, rel, new))

    for s, d, rel, new in plan:
        print(("GO  " if args.go else "DRY "), rel, "->", new)
    print("[plan]", len(plan), " [errors]", len(errors))
    for e in errors:
        print(e)
    if not plan and not errors:
        print("[warn] 无任何映射命中，检查 CSV 与目录")
    if args.go:
        if errors:
            print("[abort] 存在错误，未执行任何改名")
        else:
            done, failed = 0, []
            for s, d, rel, new in plan:
                try:
                    os.rename(s, d)
                    done += 1
                except OSError as e:
                    failed.append((rel, new, e))
            print("[done] 已改名", done, "/", len(plan))
            for rel, new, e in failed:
                print("[fail]", rel, "->", new, " (%s)" % e)
            if failed:
                print("[warn] 有", len(failed), "项未改成功（多为文件被占用）；关闭占用后重跑同一映射即可")


if __name__ == "__main__":
    main()
