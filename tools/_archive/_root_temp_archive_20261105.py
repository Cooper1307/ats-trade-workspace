# -*- coding: utf-8 -*-
"""根层 `_*` 临时运行件归档（只移不删）。默认 dry-run，--go 落盘。"""
import csv
import os
import subprocess
import sys
import time

ROOT = r"D:\MyData\projects\01-活跃项目\07_外贸业务"
BATCH = r"05_归档\批次_20261105_根层临时件收敛"
GO = "--go" in sys.argv

# 被现役文档引用：保留根层
KEEP = {'_dl_assets_20261104.ps1', '_editplan_drafts_20261104.json', 'drafts-findings.txt'}


def group_of(n):
    if n.startswith(('_edit_', '_editplan_resume', '_del_imgs_', '_r_imgs_')):
        return '01_编辑载荷与图片清单'
    if n.startswith(('_q_', '_r_', '_v_')):
        return '02_查询与结果快照'
    if n.endswith('.py'):
        return '03_一次性脚本'
    if n.startswith('_batch46_summary'):
        return '04_汇总与台账'
    return '05_其他运行产物'


def main():
    base = os.path.join(ROOT)
    st = subprocess.run(['git', '-c', 'core.quotepath=false', 'status', '--porcelain'],
                        cwd=ROOT, capture_output=True, text=True).stdout
    news = [l[3:].strip() for l in st.splitlines() if l.startswith('??')]
    roots = [n for n in news if '/' not in n and os.path.isfile(os.path.join(base, n))]
    plan = [(n, group_of(n)) for n in roots if n not in KEEP]
    print(f"根层未跟踪 {len(roots)}；归档 {len(plan)}；保留 {sorted(KEEP & set(roots))}")
    for n, g in sorted(plan):
        print(f"  {'GO   ' if GO else 'DRY  '}{g}/{n}")
    if not GO:
        print('\n[dry-run] 加 --go 执行')
        return

    log = []
    for n, g in plan:
        gdir = os.path.join(ROOT, BATCH, g)
        os.makedirs(gdir, exist_ok=True)
        src = os.path.join(ROOT, n)
        dst = os.path.join(gdir, n)
        if os.path.exists(dst):
            print('  SKIP_EXIST', n); continue
        os.rename(src, dst)
        log.append([n, f"{BATCH.replace(chr(92), '/')}/{g}/{n}", g,
                    time.strftime('%Y-%m-%d %H:%M:%S')])
    csvp = os.path.join(ROOT, BATCH, 'rename_map.csv')
    with open(csvp, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['原路径', '新路径', '分组', '执行时间'])
        w.writerows(log)
    print(f"[apply] 归档 {len(log)}；[map] {csvp}")


if __name__ == '__main__':
    main()
