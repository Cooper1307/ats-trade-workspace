# -*- coding: utf-8 -*-
"""批 6：04_审核记录/05_经营与发品（21 件）→ 4 个语义组，每组 ≤10。"""
import csv
import os
import subprocess
import sys
import time

ROOT = r"D:\MyData\projects\01-活跃项目\07_外贸业务"
ZONE = "04_审核记录/05_经营与发品"
GO = "--go" in sys.argv


def group_of(n):
    if n.startswith('联网核查记录'):
        return '01_联网核查'
    if n.startswith(('价格合规', '市场热卖', 'p31_')):
        return '02_价格与合规'
    if n.startswith(('1008', '1111', '商品信息知识库', '定向征品', '待办清单', 'map_images')):
        return '03_核验与台账'
    return '04_工具与方案'


def main():
    base = os.path.join(ROOT, ZONE.replace('/', os.sep))
    files = sorted(f for f in os.listdir(base) if os.path.isfile(os.path.join(base, f)) and f != '00_索引.md')
    groups = {}
    for f in files:
        groups.setdefault(group_of(f), []).append(f)
    print(f"{ZONE} 根层 {len(files)+1}（含索引）")
    for g in sorted(groups):
        print(f"  [{g}] {len(groups[g])}")
        for n in groups[g]:
            print(('    GO   ' if GO else '    DRY  ') + n)
    if not GO:
        print('\n[dry-run] 加 --go 执行'); return

    log = []
    for g in sorted(groups):
        gdir = os.path.join(base, g)
        os.makedirs(gdir, exist_ok=True)
        for n in groups[g]:
            src_rel, dst_rel = f"{ZONE}/{n}", f"{ZONE}/{g}/{n}"
            src = os.path.join(ROOT, src_rel.replace('/', os.sep))
            dst = os.path.join(ROOT, dst_rel.replace('/', os.sep))
            if os.path.exists(dst):
                print('  SKIP_EXIST', n); continue
            p = subprocess.run(['git', 'ls-files', '--', src_rel], cwd=ROOT, capture_output=True, text=True)
            if (p.stdout or '').strip():
                subprocess.run(['git', '-c', 'core.quotepath=false', 'mv', '--', src_rel, dst_rel], cwd=ROOT, check=True)
            else:
                os.rename(src, dst)
            log.append([src_rel, dst_rel, g, time.strftime('%Y-%m-%d %H:%M:%S')])
    csvp = os.path.join(ROOT, '04_审核记录', '01_体检', '_split_05ops_20261105_map.csv')
    with open(csvp, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['原路径', '新路径', '分组', '执行时间'])
        w.writerows(log)
    print(f"[apply] 移动 {len(log)}；[map] {csvp}")
    print('根层文件 =', len([f for f in os.listdir(base) if os.path.isfile(os.path.join(base, f))]))


if __name__ == '__main__':
    main()
