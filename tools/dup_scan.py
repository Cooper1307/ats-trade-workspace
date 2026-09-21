# -*- coding: utf-8 -*-
"""
扫描目录下内容完全相同的重复文件（按哈希分组）。

用法:
  python -X utf8 dup_scan.py --dir "<目录>" [--algo md5] [--min-size 0]
输出:
  - 每组重复文件一行组头（大小 + 哈希），下列成员相对路径
  - 末尾统计：重复组数、涉及文件数、可回收字节数
"""
import argparse
import hashlib
import os
import sys


def hash_file(path, algo, chunk=1 << 20):
    h = hashlib.new(algo)
    with open(path, "rb") as fh:
        while True:
            b = fh.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--algo", default="md5")
    ap.add_argument("--min-size", type=int, default=0)
    args = ap.parse_args()
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    root = os.path.abspath(args.dir)
    groups = {}
    for dirpath, dirnames, filenames in os.walk(root):
        for fn in filenames:
            p = os.path.join(dirpath, fn)
            try:
                sz = os.path.getsize(p)
                if sz < args.min_size:
                    continue
                key = (sz, hash_file(p, args.algo))
                groups.setdefault(key, []).append(os.path.relpath(p, root))
            except OSError as e:
                print("[err]", p, e)
    dup_groups = 0
    dup_files = 0
    waste = 0
    for (sz, h), members in sorted(groups.items(), key=lambda kv: -kv[0][0]):
        if len(members) < 2:
            continue
        dup_groups += 1
        dup_files += len(members)
        waste += sz * (len(members) - 1)
        print("[%s] %d bytes  %s" % (args.algo, sz, h[:12]))
        for m in members:
            print("   ", m.replace(os.sep, "/"))
    print("[summary] 重复组", dup_groups, " 涉及文件", dup_files, " 可回收字节", waste)


if __name__ == "__main__":
    main()
