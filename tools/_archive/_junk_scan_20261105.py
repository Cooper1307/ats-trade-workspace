# -*- coding: utf-8 -*-
"""扫描纯运行态垃圾（缓存/日志/备份/临时/重复副本/空壳），只读输出清单与体积。"""
import os
import re

ROOT = r"D:\MyData\projects\01-活跃项目\07_外贸业务"
SKIP_DIRS = {'.git', '.git_old_20260921', 'node_modules'}

PATTERNS = [
    ('__pycache__ 目录', lambda p, n, isdir: isdir and n == '__pycache__'),
    ('*.pyc', lambda p, n, isdir: (not isdir) and n.endswith('.pyc')),
    ('*.log', lambda p, n, isdir: (not isdir) and n.endswith('.log')),
    ('*.bak-*', lambda p, n, isdir: (not isdir) and '.bak-' in n),
    ('*.bak_*', lambda p, n, isdir: (not isdir) and '.bak_' in n),
    ('*.tmp/.temp', lambda p, n, isdir: (not isdir) and n.lower().endswith(('.tmp', '.temp'))),
    ('重复副本', lambda p, n, isdir: (not isdir) and '_重复副本' in n),
    ('*_files 网页另存', lambda p, n, isdir: isdir and n.endswith('_files')),
    ('.DS_Store/Thumbs.db', lambda p, n, isdir: (not isdir) and n in ('.DS_Store', 'Thumbs.db', 'desktop.ini')),
    ('*.crdownload/.download 半成品', lambda p, n, isdir: (not isdir) and n.lower().endswith(('.crdownload', '.download', '.part'))),
]

def main():
    buckets = {}
    for cur, dirs, files in os.walk(ROOT):
        rel = os.path.relpath(cur, ROOT)
        if rel == '.':
            rel = ''
        if any(s in cur.split(os.sep) for s in SKIP_DIRS):
            dirs[:] = []
            continue
        # 跳过冻结区与红线区（业务原件，不动）
        top = rel.split(os.sep)[0] if rel else ''
        for name in list(dirs) + files:
            isdir = name in dirs
            full = os.path.join(cur, name)
            for label, fn in PATTERNS:
                try:
                    if fn(cur, name, isdir):
                        sz = 0
                        if isdir:
                            for c2, _d2, f2 in os.walk(full):
                                for x in f2:
                                    try: sz += os.path.getsize(os.path.join(c2, x))
                                    except OSError: pass
                        else:
                            try: sz = os.path.getsize(full)
                            except OSError: sz = 0
                        buckets.setdefault(label, []).append((os.path.relpath(full, ROOT), sz))
                        break
                except Exception:
                    pass
    total_n = total_sz = 0
    print(f"{'类别':<28}{'件数':>6}{'体积':>10}")
    for label, items in sorted(buckets.items(), key=lambda kv: -sum(s for _, s in kv[1])):
        s = sum(x for _, x in items)
        total_n += len(items); total_sz += s
        print(f"{label:<28}{len(items):>6}{s/1048576:>9.1f}M")
        for p, sz in items[:6]:
            print(f"    {p}  ({sz/1024:.0f}KB)" if sz < 1048576 else f"    {p}  ({sz/1048576:.1f}MB)")
        if len(items) > 6:
            print(f"    … 共 {len(items)} 件")
    print(f"\n合计 {total_n} 件 / {total_sz/1048576:.1f} MB")


if __name__ == '__main__':
    main()
