#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""compress_images.py — 把目录树里超过 --max-mb 的位图等比压到目标体积，保原格式。

策略：optimize 重存 -> 最长边阶梯降采样(2000..800，边不低于 800) ->
PNG 无透明试 quantize(256) / JPEG 试 q80 兜底。

安全：--backup 覆盖前按相对路径备份；--exclude 路径段排除（可多次）；
--skip-modified-min 跳过 N 分钟内改过的（防踩并发在产）；--manifest 出对账 CSV。
先 --dry-run。不改文件名/格式/结构；台账索引由调用方按 manifest 更新。

例：
  python -X utf8 compress_images.py --dir "某筛选层" --max-mb 3 --dry-run
  python -X utf8 compress_images.py --dir "某筛选层" --max-mb 3 \
      --exclude 英文图片 --exclude 原图_Gemini --backup "备份夹" --manifest 对账.csv
"""
import argparse
import io
import os
import shutil
import time

from PIL import Image

Image.MAX_IMAGE_PIXELS = None

LADDER = [2000, 1800, 1600, 1400, 1200, 1000, 900, 800]
MIN_EDGE = 800
IMG_EXT = (".png", ".jpg", ".jpeg")
PNG_SAFE = ("RGB", "RGBA", "P", "L", "LA", "1")


def is_excluded(parts, excludes):
    for e in excludes:
        if e and e in parts:
            return True
    return False


def reencode(im, fmt, quality=None):
    buf = io.BytesIO()
    if fmt == "PNG":
        out = im if im.mode in PNG_SAFE else im.convert("RGB")
        out.save(buf, "PNG", optimize=True)
    else:
        out = im if im.mode == "RGB" else im.convert("RGB")
        out.save(buf, "JPEG", quality=quality or 92, optimize=True, progressive=True)
    return buf.getvalue()


def fit(im, fmt, max_bytes):
    """返回 (bytes, note)。保格式保比例；必要时降尺寸；无法达标返回最优尝试并注明。"""
    best = reencode(im, fmt)
    note = "optimize"
    if len(best) <= max_bytes:
        return best, note
    W, H = im.size
    for side in LADDER:
        if max(W, H) <= side:
            continue
        ratio = side / float(max(W, H))
        nw = int(round(W * ratio))
        nh = int(round(H * ratio))
        if min(nw, nh) < MIN_EDGE:
            break
        cand = reencode(im.resize((nw, nh), Image.LANCZOS), fmt)
        if len(cand) < len(best):
            best = cand
            note = "resize->%dx%d" % (nw, nh)
        if len(best) <= max_bytes:
            return best, note
    if fmt == "PNG" and im.mode == "RGB":
        try:
            q = reencode(im.quantize(256), "PNG")
            if len(q) < len(best):
                best = q
                note = note + "+quantize"
        except Exception:
            note = note + "+quantize-fail"
    if fmt == "JPEG" and len(best) > max_bytes:
        q = reencode(im, "JPEG", quality=80)
        if len(q) < len(best):
            best = q
            note = note + "+q80"
    if len(best) > max_bytes:
        note = note + " 未达标%.1fMB" % (len(best) / 1048576.0)
    return best, note


def collect(root, max_bytes, excludes, skip_min):
    now = time.time()
    todo = []
    for dp, _dirs, fns in os.walk(root):
        rel = dp[len(root):].replace("\\", "/")
        parts = [p for p in rel.strip("/").split("/") if p]
        if is_excluded(parts, excludes):
            continue
        for fn in fns:
            if not fn.lower().endswith(IMG_EXT):
                continue
            full = dp + "/" + fn
            try:
                st = os.stat(full)
            except OSError:
                continue
            if st.st_size <= max_bytes:
                continue
            if skip_min > 0 and (now - st.st_mtime) < skip_min * 60:
                print("SKIP 在产 %.0fs前: %s" % (now - st.st_mtime, full[len(root) + 1:]))
                continue
            todo.append((st.st_size, full))
    todo.sort(reverse=True)
    return todo


def main():
    ap = argparse.ArgumentParser(description="图片等比压缩到目标体积（保格式）")
    ap.add_argument("--dir", required=True, help="扫描根目录")
    ap.add_argument("--max-mb", type=float, default=3.0)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--backup", default=None)
    ap.add_argument("--exclude", action="append", default=[])
    ap.add_argument("--skip-modified-min", type=float, default=0)
    ap.add_argument("--manifest", default=None)
    args = ap.parse_args()
    return _run(args)


def _run(args):
    max_bytes = int(args.max_mb * 1048576)
    root = args.dir.rstrip("/\\")
    todo = collect(root, max_bytes, args.exclude, args.skip_modified_min)
    print("命中 >%.1fMB：%d 张（exclude=%s）" % (args.max_mb, len(todo), args.exclude or "无"))
    rows = []
    fail = 0
    for sz, fp in todo:
        relfp = fp[len(root) + 1:].replace("\\", "/")
        fmt = "PNG" if relfp.lower().endswith(".png") else "JPEG"
        if args.dry_run:
            print("DRY %6.2fMB  %s" % (sz / 1048576.0, relfp))
            rows.append([relfp, sz, "", "", "dry", "dry"])
            continue
        im = Image.open(fp)
        ow, oh = im.size
        try:
            data, note = fit(im, fmt, max_bytes)
        finally:
            im.close()
        if args.backup:
            bpath = args.backup + "/" + relfp
            bdir = bpath[: bpath.rfind("/")] if "/" in bpath else args.backup
            if not os.path.exists(bdir):
                os.makedirs(bdir)
            shutil.copy2(fp, bpath)
        with open(fp, "wb") as fh:
            fh.write(data)
        new_sz = len(data)
        good = new_sz <= max_bytes
        if not good:
            fail += 1
        print("%s %6.2f→%6.2fMB %dx%d→%s [%s] %s" % (
            "OK " if good else "WARN", sz / 1048576.0, new_sz / 1048576.0,
            ow, oh, note, fmt, relfp))
        rows.append([relfp, sz, new_sz, "%dx%d" % (ow, oh), note, "OK" if good else "未达标"])
    if args.manifest and rows:
        with open(args.manifest, "w", encoding="utf-8-sig" if False else "utf-8-sig", newline="") as fh:
            fh.write("相对路径,旧字节,新字节,旧尺寸,处理,结果\n")
            for r in rows:
                fh.write(",".join(str(x).replace(",", ";") for x in r) + "\n")
        print("对账写入：%s" % args.manifest)
    print("完成：%d 张，未达标 %d 张" % (len(todo), fail))
    return 0 if fail == 0 else 2




if __name__ == "__main__":
    import sys
    sys.exit(main())
