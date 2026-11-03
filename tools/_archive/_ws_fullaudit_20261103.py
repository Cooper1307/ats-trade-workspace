# -*- coding: utf-8 -*-
"""全工作区结构/命名/索引体检（只读）。"""
import os, re, collections

ROOT = r"D:\MyData\projects\01-活跃项目\07_外贸业务"
FROZEN = {'01_原始素材', '05_归档'}
SKIP_DIRS = {'.git', '.git_old_20260921'}
CJK = re.compile(r'[\u4e00-\u9fff]')
OPAQUE = [
    re.compile(r'^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-'), re.compile(r'^O1CN', re.I),
    re.compile(r'^H[0-9a-fA-F]{16}'), re.compile(r'^image\s*\(\d+\)', re.I),
    re.compile(r'^IMG[_ -]?\d', re.I), re.compile(r'^DSC[_ -]?\d', re.I),
    re.compile(r'^screencapture', re.I), re.compile(r'^Snipaste', re.I),
    re.compile(r'^Weixin Image', re.I), re.compile(r'^ChatGPT Image', re.I),
    re.compile(r'^\d{10,}'), re.compile(r'^[0-9a-fA-F]{20,}'),
]
def opaque(fn):
    n = os.path.splitext(fn)[0]
    if not CJK.search(n) and not re.search(r'[A-Za-z]{3,}', n): return True
    return any(r.search(fn) for r in OPAQUE)
HASDATE = re.compile(r'20\d{2}[-_]?\d{2}[-_]?\d{2}')

def main():
    tops = [e for e in sorted(os.listdir(ROOT)) if os.path.isdir(os.path.join(ROOT, e)) and not e.startswith('.')]
    print("=== A. 各域概况（件数/索引/空目录/不可读/无日期md/大文件）===")
    print(f"{'域':<26}{'件数':>6}{'索引':>5}{'空目录':>6}{'不可读':>5}{'无日期md':>7}{'>5MB':>5}")
    all_base = collections.defaultdict(list)
    big = []
    for t in tops:
        base = os.path.join(ROOT, t)
        tot = op = nodate = 0; empty = 0; bigs = 0
        for cur, dirs, files in os.walk(base):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            if not dirs and not files and cur != base:
                empty += 1
            for f in files:
                tot += 1
                all_base[f.lower()].append(os.path.join(cur, f))
                if t not in FROZEN and opaque(f): op += 1
                if f.lower().endswith('.md') and not HASDATE.search(f) and '索引' not in f and 'README' not in f.upper():
                    nodate += 1
                try:
                    sz = os.path.getsize(os.path.join(cur, f))
                    if sz > 5*1024*1024: bigs += 1
                except OSError: pass
        idx = 'Y' if os.path.exists(os.path.join(base, '00_索引.md')) else '-'
        print(f"{t:<26}{tot:>6}{idx:>5}{empty:>6}{op:>5}{nodate:>7}{bigs:>5}")

    print("\n=== B. 二级目录有内容但缺 00_索引.md（前 25）===")
    miss = []
    for t in tops:
        if t in FROZEN: continue
        base = os.path.join(ROOT, t)
        for cur, dirs, files in os.walk(base):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.endswith('_files') and d != '2']
            if cur == base: continue
            if files and not os.path.exists(os.path.join(cur, '00_索引.md')):
                miss.append((cur.replace(ROOT + "\\", ""), len(files)))
    for p, n in sorted(miss, key=lambda x: -x[1])[:25]:
        print(f"  {n:4d}  {p}")
    print(f"  ... 共 {len(miss)} 个")

    print("\n=== C. 重复 basename（≥2 处，前 12）===")
    dup = [(k, v) for k, v in all_base.items() if len(v) >= 2]
    dup.sort(key=lambda x: -len(x[1]))
    for k, v in dup[:12]:
        print(f"  x{len(v)}  {k}")

    print("\n=== D. >5MB 文件（GitHub 红线，前 12）===")
    for t in tops:
        base = os.path.join(ROOT, t)
        for cur, dirs, files in os.walk(base):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            for f in files:
                p = os.path.join(cur, f)
                try:
                    if os.path.getsize(p) > 5*1024*1024:
                        big.append((p.replace(ROOT + "\\", ""), os.path.getsize(p)//1024//1024))
                except OSError: pass
    big.sort(key=lambda x: -x[1])
    for p, mb in big[:12]:
        print(f"  {mb:5d}MB  {p}")
    print(f"  ... 共 {len(big)} 个 >5MB")

if __name__ == '__main__':
    main()
