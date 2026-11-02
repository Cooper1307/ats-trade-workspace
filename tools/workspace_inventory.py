# -*- coding: utf-8 -*-
"""
工作区文件名清单 + 安全改名工具（通用、可复用，不限媒体类型）。

用途:
  1) 列出某根目录下的全部文件名（相对路径 + 大小 + 扩展名 + 修改时间），
     供 AI 通读清单后，逐个 read_file 读片段内容、给出新文件名；
  2) 拿着 AI 产出的「原相对路径 -> 新文件名」CSV，做安全改名（默认干跑）。

为什么不直接用 media_rename.py: 那个只扫媒体扩展名；本工具覆盖所有文件，
并内置「内容预览」便于 AI 在不逐文件打开的情况下先粗判内容。

用法（中文路径务必 python -X utf8 运行）:
  # 列出工作区所有文件名（默认排除 .git/node_modules/__pycache__/.codebuddy 等）
  python -X utf8 tools/workspace_inventory.py --root "D:\\MyData\\projects\\01-活跃项目\\07_外贸业务"

  # 输出成 CSV（带大小/扩展名/mtime），方便 AI 处理
  python -X utf8 tools/workspace_inventory.py --root "..." --format csv --out inv.csv

  # 顺带给文本文件嵌一段内容预览，AI 可直接从清单判断内容（不打开文件）
  python -X utf8 tools/workspace_inventory.py --root "..." --preview 160

  # AI 产出映射后，先干跑看计划
  python -X utf8 tools/workspace_inventory.py --root "..." --map rename_map.csv
  # 确认无误再落盘
  python -X utf8 tools/workspace_inventory.py --root "..." --map rename_map.csv --go

映射 CSV 格式（UTF-8，首行表头可省，两列即可）:
  relpath,newname
  01_原始素材/乱名/9334a2d4.png,麦克纳姆轮_图01.png
  ...
  - relpath 用脚本 --format csv 第一列的原样值（正斜杠）
  - newname 只写文件名本身（含扩展名），脚本自动放回原目录
  - 扩展名不一致会被拦截（防误改类型）
"""
import argparse
import csv
import hashlib
import os
import sys

DEFAULT_EXCLUDE_DIRS = {
    ".git", "node_modules", "__pycache__", ".codebuddy",
    "$RECYCLE.BIN", "venv", ".venv", ".idea", ".vscode",
}
TEXT_EXT = {
    ".txt", ".md", ".csv", ".json", ".xml", ".html", ".htm", ".css", ".js",
    ".ts", ".tsx", ".jsx", ".py", ".ps1", ".bat", ".sh", ".log", ".yaml",
    ".yml", ".ini", ".cfg", ".toml", ".xlsx", ".xls", ".docx", ".doc",
    ".pdf", ".rtf", ".srt", ".vtt", ".ass",
}


def iter_files(root, exclude_dirs, include_hidden):
    for dirpath, dirnames, filenames in os.walk(root):
        keep = []
        for d in dirnames:
            full = os.path.join(dirpath, d)
            if d in exclude_dirs:
                continue
            if not include_hidden and d.startswith("."):
                continue
            keep.append(d)
        dirnames[:] = keep
        for fn in filenames:
            if not include_hidden and fn.startswith("."):
                continue
            yield os.path.join(dirpath, fn)


def text_preview(path, n_bytes):
    try:
        with open(path, "rb") as f:
            raw = f.read(n_bytes)
        txt = raw.decode("utf-8", "replace")
        # 压成单行、去多余空白，便于塞进 CSV/MD 一格
        lines = [ln.strip() for ln in txt.splitlines() if ln.strip()]
        return " / ".join(lines)[:n_bytes]
    except Exception:
        return ""


def short_hash(path, chunk=1 << 20):
    h = hashlib.md5()
    try:
        with open(path, "rb") as f:
            for b in iter(lambda: f.read(chunk), b""):
                h.update(b)
    except Exception:
        return "?"
    return h.hexdigest()[:12]


def do_list(args):
    root = os.path.abspath(args.root)
    if not os.path.isdir(root):
        print("目录不存在:", root)
        return 1
    exclude = set(DEFAULT_EXCLUDE_DIRS)
    for x in (args.exclude or []):
        exclude.add(x)
    rows = []
    for p in iter_files(root, exclude, args.include_hidden):
        rel = os.path.relpath(p, root).replace(os.sep, "/")
        ext = os.path.splitext(p)[1].lower()
        sz = os.path.getsize(p)
        mt = os.path.getmtime(p)
        preview = ""
        if args.preview and ext in TEXT_EXT and sz > 0:
            preview = text_preview(p, args.preview)
        rows.append((rel, ext, sz, mt, preview))
    rows.sort(key=lambda r: r[0].lower())

    if args.out:
        fout = open(args.out, "w", encoding="utf-8-sig", newline="")
    else:
        fout = sys.stdout

    try:
        if args.format == "csv":
            w = csv.writer(fout)
            w.writerow(["relpath", "ext", "size_bytes", "mtime", "preview"])
            for rel, ext, sz, mt, pv in rows:
                w.writerow([rel, ext, sz, mt, pv])
        elif args.format == "json":
            import json
            data = [{"relpath": r, "ext": e, "size_bytes": s, "mtime": m,
                     "preview": pv} for r, e, s, m, pv in rows]
            fout.write(json.dumps(data, ensure_ascii=False, indent=2))
            fout.write("\n")
        else:  # txt / md
            if args.format == "md":
                fout.write("| 文件路径 | 扩展名 | 大小(B) | 修改时间 |\n")
                fout.write("| :-- | :-- | --: | --: |\n")
                for rel, ext, sz, mt, _ in rows:
                    fout.write(f"| {rel} | {ext} | {sz} | {mt:.0f} |\n")
            else:
                for rel, ext, sz, mt, pv in rows:
                    line = f"{rel}\t{ext}\t{sz}\t{mt:.0f}"
                    if pv:
                        line += f"\t{pv}"
                    fout.write(line + "\n")
    finally:
        if args.out:
            fout.close()

    total = len(rows)
    total_bytes = sum(r[2] for r in rows)
    print(f"\n[done] 共 {total} 个文件，合计 {total_bytes/1048576:.2f} MB（已排除: {sorted(exclude)}）", file=sys.stderr)
    return 0


def do_map(args):
    root = os.path.abspath(args.root)
    if not os.path.isdir(root):
        print("目录不存在:", root)
        return 1

    # 建立「相对路径(小写) -> 绝对路径」索引
    exclude = set(DEFAULT_EXCLUDE_DIRS)
    index = {}
    for p in iter_files(root, exclude, True):
        rel = os.path.relpath(p, root).replace(os.sep, "/")
        index[rel.lower()] = p

    rows = []
    for map_file in args.map:
        with open(map_file, encoding="utf-8-sig", newline="") as fh:
            for r in csv.reader(fh):
                if not r or not r[0].strip():
                    continue
                if r[0].strip().lower() in ("relpath", "old", "原路径", "原相对路径"):
                    continue
                if len(r) < 2 or not r[1].strip():
                    print("[skip] 缺新名:", r[0])
                    continue
                rows.append((r[0].strip().replace("\\", "/"), r[1].strip()))

    plan, errors, seen_src, seen_dst = [], [], set(), set()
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
            errors.append(f"[ext ] {rel} -> {new}（扩展名被改，拦截）")
            continue
        folder = os.path.dirname(src)
        key = (folder.lower(), new.lower())
        if key in seen_dst:
            errors.append("[dupdst] " + new + "  (同目录重复目标)")
            continue
        seen_dst.add(key)
        dst = os.path.join(folder, new.replace("/", os.sep))
        if os.path.exists(dst) and os.path.abspath(dst) != os.path.abspath(src):
            errors.append("[clash] 已存在: " + new)
            continue
        # 0 字节空壳不动
        if os.path.getsize(src) == 0:
            errors.append("[empty] 0 字节跳过: " + rel)
            continue
        plan.append((src, dst, rel, new))

    for s, d, rel, new in plan:
        print(("GO  " if args.go else "DRY "), rel, "->", new)
    print("[plan]", len(plan), " [errors]", len(errors))
    for e in errors:
        print(e)

    if args.go:
        if errors:
            print("[abort] 存在错误，未执行任何改名（保持原子安全）")
            return 2
        done, failed = 0, []
        for s, d, rel, new in plan:
            try:
                os.rename(s, d)
                done += 1
            except OSError as e:
                failed.append((rel, new, e))
        print("[done] 已改名", done, "/", len(plan))
        for rel, new, e in failed:
            print("[fail]", rel, "->", new, "(", e, ")")
        if failed:
            print("[warn] 有", len(failed), "项未成功（多为文件被占用）；关闭占用后重跑同一映射即可")
    else:
        print("[info] 干跑完成，加 --go 才真正落盘")
    return 0


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="工作区文件名清单 + 安全改名（通用）")
    ap.add_argument("--root", default=os.getcwd(), help="根目录，默认当前目录")
    ap.add_argument("--format", choices=["txt", "csv", "json", "md"], default="txt")
    ap.add_argument("--out", help="输出到文件（否则打印到 stdout）")
    ap.add_argument("--preview", type=int, default=0,
                    help="对文本文件嵌入前 N 字节内容预览，便于 AI 粗判内容")
    ap.add_argument("--exclude", action="append", help="额外排除的目录名（可多次）")
    ap.add_argument("--include-hidden", action="store_true", help="包含点开头的隐藏文件/目录")
    ap.add_argument("--map", action="append", help="改名映射 CSV（可多次合并）；存在即进入改名模式")
    ap.add_argument("--go", action="store_true", help="真正落盘改名（默认干跑）")
    args = ap.parse_args()

    if args.map:
        return do_map(args)
    return do_list(args)


if __name__ == "__main__":
    sys.exit(main())
