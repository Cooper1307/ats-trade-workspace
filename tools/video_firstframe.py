# -*- coding: utf-8 -*-
"""
批量提取视频首帧为 PNG（供联络表/快速辨识内容用），依赖 ffmpeg。

用法:
  python -X utf8 video_firstframe.py --dir "<目录>" --out-dir "<输出目录>" [--depth 99] [--ext mp4,mov,avi,mkv,webm]

行为:
  - 递归找视频，逐个 ffmpeg 取第 1 帧，输出 v001.png / v002.png ...
  - 打印「编号 -> 相对路径」对照；单个失败不影响其余
"""
import argparse
import os
import subprocess
import sys

VID_EXT = {".mp4", ".mov", ".avi", ".mkv", ".webm"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--depth", type=int, default=99)
    ap.add_argument("--ext", default="mp4,mov,avi,mkv,webm")
    args = ap.parse_args()
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    exts = {("." + e.strip().lower().lstrip(".")) for e in args.ext.split(",") if e.strip()}
    root = os.path.abspath(args.dir)
    outdir = os.path.abspath(args.out_dir)
    os.makedirs(outdir, exist_ok=True)

    vids = []
    for dirpath, dirnames, filenames in os.walk(root):
        rel = os.path.relpath(dirpath, root)
        d = 1 if rel == "." else rel.count(os.sep) + 2
        if d > args.depth:
            dirnames[:] = []
            continue
        for fn in filenames:
            if os.path.splitext(fn)[1].lower() in exts:
                vids.append(os.path.join(dirpath, fn))
    vids.sort()

    ok = fail = 0
    for i, v in enumerate(vids, 1):
        out = os.path.join(outdir, "v%03d.png" % i)
        try:
            r = subprocess.run(
                ["ffmpeg", "-y", "-i", v, "-frames:v", "1", "-update", "1", out],
                capture_output=True,
            )
            good = r.returncode == 0 and os.path.exists(out) and os.path.getsize(out) > 0
        except Exception:
            good = False
        rel = os.path.relpath(v, root)
        print("v%03d  %s  %s" % (i, "OK  " if good else "FAIL", rel))
        ok += 1 if good else 0
        fail += 0 if good else 1
    print("[done] ok", ok, "fail", fail)


if __name__ == "__main__":
    main()
