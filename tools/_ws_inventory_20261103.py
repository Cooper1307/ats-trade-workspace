# -*- coding: utf-8 -*-
"""工作区结构 + 文件名可读性盘点（只读），为治理方案提供实测数据。"""
import os, re

ROOT = r"D:\MyData\projects\01-活跃项目\07_外贸业务"
SKIP_TOP = {'.git', '.git_old_20260921', '.codebuddy', '.accio', '.obsidian',
            '.bgcheck_runs', '.buyer-execution-hooks', '.scheduled-workflows',
            '.workbuddy', '.workbuddy-ai', '.workctl_tmp', '.eml_tmp',
            '01_原始素材', '05_归档'}  # 冻结/归档区不计入可读性，仅计件数
FROZEN = {'01_原始素材', '05_归档'}

CJK = re.compile(r'[\u4e00-\u9fff]')
OPAQUE = [
    re.compile(r'^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-'),      # UUID
    re.compile(r'^O1CN', re.I),
    re.compile(r'^H[0-9a-fA-F]{16}'),
    re.compile(r'^image\s*\(\d+\)', re.I),
    re.compile(r'^IMG[_ -]?\d', re.I),
    re.compile(r'^DSC[_ -]?\d', re.I),
    re.compile(r'^screencapture', re.I),
    re.compile(r'^Snipaste', re.I),
    re.compile(r'^Weixin Image', re.I),
    re.compile(r'^ChatGPT Image', re.I),
    re.compile(r'^\d{10,}'),                               # 纯时间戳/长数字
    re.compile(r'^[0-9a-fA-F]{20,}'),                      # 长哈希
]

def opaque(fn):
    name = os.path.splitext(fn)[0]
    if not CJK.search(name) and not re.search(r'[A-Za-z]{3,}', name):
        return True                                        # 无中文也无英文词
    for r in OPAQUE:
        if r.search(fn):
            return True
    return False

def main():
    print("=== 顶层条目（业务/资产）===")
    tops = [e for e in sorted(os.listdir(ROOT)) if os.path.isdir(os.path.join(ROOT, e)) and not e.startswith('.')]
    total_files = 0
    for t in tops:
        p = os.path.join(ROOT, t)
        n = sum(len(fs) for _, _, fs in os.walk(p))
        total_files += n
        print(f"  {n:6d}  {t}")
    print(f"  ---- 合计 {total_files} 件")

    print("\n=== 00_Inbox 子目录 ===")
    ib = os.path.join(ROOT, '00_Inbox')
    for d in sorted(os.listdir(ib)):
        p = os.path.join(ib, d)
        if os.path.isdir(p):
            n = sum(len(fs) for _, _, fs in os.walk(p))
            print(f"  {n:5d}  {d}")

    print("\n=== 文件名可读性（排除 01_原始素材/05_归档/隐藏）===")
    print(f"  {'目录':<28}{'总件':>7}{'不可读':>8}{'占比':>8}")
    for t in tops:
        if t in SKIP_TOP:
            continue
        p = os.path.join(ROOT, t)
        tot = op = 0
        ex = []
        for cur, dirs, files in os.walk(p):
            dirs[:] = [x for x in dirs if not x.endswith('_files') and x != '2']
            for f in files:
                tot += 1
                if opaque(f):
                    op += 1
                    if len(ex) < 3:
                        ex.append(f)
        if tot:
            pct = op * 100.0 / tot
            print(f"  {t:<28}{tot:>7}{op:>8}{pct:>7.0f}%")
            if ex:
                print(f"      例: {ex}")

if __name__ == '__main__':
    main()
