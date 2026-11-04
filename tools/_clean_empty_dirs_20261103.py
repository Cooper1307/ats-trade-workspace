# -*- coding: utf-8 -*-
"""自底向上清理空目录（跳过冻结/归档语义占位区）。只删空目录，绝不动有文件的目录。"""
import os, sys

ROOT = r"D:\MyData\projects\01-活跃项目\07_外贸业务"
SKIP_TOP = {'01_原始素材', '05_归档', '.git', '.git_old_20260921'}

def main():
    removed = []
    for top in sorted(os.listdir(ROOT)):
        p = os.path.join(ROOT, top)
        if not os.path.isdir(p) or top in SKIP_TOP or top.startswith('.git'):
            continue
        for cur, dirs, files in os.walk(p, topdown=False):
            if cur == p:
                continue
            try:
                if not os.listdir(cur):
                    os.rmdir(cur)
                    removed.append(os.path.relpath(cur, ROOT))
            except OSError:
                pass
    print(f"清理空目录 {len(removed)} 个")
    for r in removed:
        print("  " + r)

if __name__ == '__main__':
    main()
