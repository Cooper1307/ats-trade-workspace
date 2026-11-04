# -*- coding: utf-8 -*-
"""
把目录下图片拼成带编号的联络表（contact sheet），用于快速辨识图片内容。
配合 AI 读图：一张大图看清全目录内容。

用法:
  python -X utf8 contact_sheet.py --dir "<目录>" --out sheet.png [--cols 6] [--thumb 220] [--depth 1]
  python -X utf8 contact_sheet.py --list-file files.txt --root "<基准目录>" --out sheet.png
  （--list-file 每行一个路径，相对 --root 解析；绝对路径直接用；# 开头为注释）

行为:
  - 每格上方画编号；打印并可选保存「编号 -> 路径」对照表（--map-out）
"""
import argparse
import os
import sys

IMG_EXT = {".png", ".jpg", ".jpeg", ".webp", ".avif", ".bmp", ".gif"}


def collect(root, depth):
    out = []
    for dirpath, dirnames, filenames in os.walk(root):
        rel = os.path.relpath(dirpath, root)
        d = 1 if rel == "." else rel.count(os.sep) + 2
        if d > depth:
            dirnames[:] = []
            continue
        for fn in sorted(filenames):
            if os.path.splitext(fn)[1].lower() in IMG_EXT:
                out.append(os.path.join(dirpath, fn))
    return sorted(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir")
    ap.add_argument("--list-file")
    ap.add_argument("--root")
    ap.add_argument("--out", required=True)
    ap.add_argument("--cols", type=int, default=6)
    ap.add_argument("--thumb", type=int, default=220)
    ap.add_argument("--depth", type=int, default=1)
    ap.add_argument("--extra", nargs="*", default=[])
    ap.add_argument("--map-out")
    ap.add_argument("--filter", help="notprefix:xxx / prefix:xxx（按文件名前缀过滤）")
    ap.add_argument("--skip", type=int, default=0)
    ap.add_argument("--take", type=int, default=0, help="0=不限")
    args = ap.parse_args()
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    from PIL import Image, ImageDraw, ImageFont

    paths = []
    base = None
    if args.list_file:
        base = os.path.abspath(args.root) if args.root else os.getcwd()
        with open(args.list_file, encoding="utf-8-sig") as fh:
            for line in fh:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                p = line.strip('"')
                if not os.path.isabs(p):
                    p = os.path.join(base, p)
                paths.append(os.path.normpath(p))
    elif args.dir:
        base = os.path.abspath(args.dir)
        paths += collect(base, args.depth)
    else:
        ap.error("需要 --dir 或 --list-file")
    paths += [os.path.abspath(p) for p in args.extra]

    if args.filter:
        if args.filter.startswith("notprefix:"):
            pat = args.filter[len("notprefix:"):].lower()
            paths = [p for p in paths if not os.path.basename(p).lower().startswith(pat)]
        elif args.filter.startswith("prefix:"):
            pat = args.filter[len("prefix:"):].lower()
            paths = [p for p in paths if os.path.basename(p).lower().startswith(pat)]
    if args.skip:
        paths = paths[args.skip:]
    if args.take:
        paths = paths[:args.take]

    label_h = 34
    cell_w = args.thumb
    cell_h = args.thumb + label_h
    cols = max(1, args.cols)
    rows = (len(paths) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell_w, max(1, rows) * cell_h), "white")
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.load_default(size=26)
    except Exception:
        font = ImageFont.load_default()

    map_lines = []
    for i, p in enumerate(paths):
        r, c = divmod(i, cols)
        x0, y0 = c * cell_w, r * cell_h
        draw.rectangle([x0, y0, x0 + cell_w - 1, y0 + cell_h - 1], outline=(180, 180, 180))
        draw.text((x0 + 6, y0 + 4), "%02d" % (i + 1), fill="black", font=font)
        disp = p
        if base:
            try:
                disp = os.path.relpath(p, base)
            except Exception:
                pass
        try:
            im = Image.open(p).convert("RGB")
            im.thumbnail((cell_w - 4, args.thumb - 4))
            px = x0 + (cell_w - im.width) // 2
            py = y0 + label_h + (args.thumb - 4 - im.height) // 2
            sheet.paste(im, (px, py))
        except Exception as e:
            disp = "[fail] %s (%s)" % (disp, e)
        line = "%02d  %s" % (i + 1, disp)
        print(line)
        map_lines.append(line)

    sheet.save(args.out)
    print("[sheet]", args.out, sheet.size, "files:", len(paths))
    if args.map_out:
        with open(args.map_out, "w", encoding="utf-8") as fh:
            fh.write("\n".join(map_lines) + "\n")
        print("[map]", args.map_out)


if __name__ == "__main__":
    main()
