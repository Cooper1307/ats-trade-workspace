# -*- coding: utf-8 -*-
"""批 4：Deal 域低风险目录按类型分组（默认 dry-run，--go 落盘）。

本批只动 3 个已确认低引用目录：
  11_单据/外汇水单_20261103（按银行/类型）
  11_单据/4PX标签_20261022（打印件 / 目检渲染 / 说明）
  11_单据/业航机械供应商价格（规格书 / 报价核算 / 客户往来）
豁免：ATS_Fabian_20261013（gate_co01_order2.py 白名单校验，拆分会误报门禁）
"""
import csv
import os
import subprocess
import sys
import time

ROOT = r"D:\MyData\projects\01-活跃项目\07_外贸业务"
GO = "--go" in sys.argv

TASKS = []

# 1) 水单：按银行 / 平台支付记录 / 按日期段再切
def water_group(n):
    import re
    if n == '00_索引.md':
        return None
    if n.startswith('平台支付记录_'):
        m = re.search(r'(20\d{2})(\d{2})', n)
        if m:
            mo = int(m.group(2))
            if mo <= 6:
                return '04_平台支付记录_4至6月'
            if mo <= 8:
                return '05_平台支付记录_7至8月'
            return '06_平台支付记录_9月'
        return '07_平台支付记录_其他'
    if n.startswith('外汇水单_BOC'):
        return '03_中国银行BOC'
    if n.startswith('外汇水单_CITI-HK'):
        return '02_花旗香港'
    if n.startswith('外汇水单_CITI-SG'):
        return '01_花旗新加坡'
    return '07_其他水单'

# 2) 4PX：打印件 / 目检渲染 / 说明
def g4px(n):
    if n == '00_索引.md':
        return None
    if n.startswith('目检渲染_'):
        return '02_目检渲染'
    if n.endswith('.md'):
        return '03_说明与指引'
    if '源图' in n or '原图' in n or '300dpi' in n:
        return '01_源图与底图'
    return '04_规格打印件'

# 3) 业航：规格书 / 价格核算 / 客户往来
def gyh(n):
    if n == '00_索引.md':
        return None
    if 'spec_sheet' in n or 'Range' in n or 'manifest' in n:
        return '01_规格书与清单'
    if n.endswith('.xlsx') or '报价核算' in n:
        return '02_价格表与核算'
    return '03_客户往来与草稿'


def main():
    zones = [
        ('11_单据/外汇水单_20261103', water_group),
        ('11_单据/4PX标签_20261022', g4px),
        ('11_单据/业航机械供应商价格', gyh),
    ]
    plan = []
    for zone, gfn in zones:
        base = os.path.join(ROOT, zone.replace('/', os.sep))
        if not os.path.isdir(base):
            print('MISS', zone); continue
        files = sorted(f for f in os.listdir(base) if os.path.isfile(os.path.join(base, f)))
        buckets = {}
        for f in files:
            g = gfn(f)
            if g:
                buckets.setdefault(g, []).append(f)
        print(f"=== {zone}  根层 {len(files)}（含索引）===")
        groups = {}
        for g, names in buckets.items():
            for i, n in enumerate(names):
                sub = g if len(names) <= 10 else f'{g}_{i//10+1:02d}'
                groups.setdefault(sub, []).append(n)
        for g in sorted(groups):
            print(f"  [{g}] {len(groups[g])}")
            for n in groups[g]:
                print(('    GO   ' if GO else '    DRY  ') + n)
                plan.append((zone + '/' + n, zone + '/' + g + '/' + n, g))
    print(f"\n{'[apply]' if GO else '[dry-run]'} 共 {len(plan)} 件")
    if not GO:
        return
    log = []
    for src_rel, dst_rel, g in plan:
        src = os.path.join(ROOT, src_rel.replace('/', os.sep))
        dst = os.path.join(ROOT, dst_rel.replace('/', os.sep))
        if not os.path.isfile(src) or os.path.exists(dst):
            print('  SKIP', src_rel); continue
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        p = subprocess.run(['git', 'ls-files', '--', src_rel], cwd=ROOT, capture_output=True, text=True)
        if (p.stdout or '').strip():
            subprocess.run(['git', '-c', 'core.quotepath=false', 'mv', '--', src_rel, dst_rel],
                           cwd=ROOT, check=True)
        else:
            os.rename(src, dst)
        log.append((src_rel, dst_rel, g))
    logp = os.path.join(ROOT, '04_审核记录', '01_体检', '_deal_split_20261104_map.csv')
    with open(logp, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['原路径', '新路径', '分组', '执行时间'])
        for a, b, g in log:
            w.writerow([a, b, g, time.strftime('%Y-%m-%d %H:%M:%S')])
    print(f"[apply] 移动 {len(log)}；[log] {logp}")


if __name__ == '__main__':
    main()
