# -*- coding: utf-8 -*-
"""只读：盘点各商品目录「提交草稿箱」所需字段的补全情况。
依据：发布草稿必填 = 标题 / 类目catId / 主图≥4 / 属性 / MOQ / 图片银行URL；
      详情/关键词/价格/SKU 为可选或草稿态可留空。
"""
import os
import glob
import json

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化'
DIRS = ['01_控制板_ATS-EC500', '02_滑板车胎_9.5-250', '03_PU承载轮_80x75-6204',
        '04_塞尔多瓦客户询盘', '05_叉车轮辋_10寸OTR_13247139',
        '06_pepsen供应商商品_1062634423847', '07_6204RS轴承_1602005862006',
        '08_pepsen供应商商品_1040636532392', '09_pepsen供应商商品_1040084399376',
        '10_pepsen供应商商品_1092282096319']

for d in DIRS:
    root = os.path.join(BASE, d)
    # 主图数量（图位下 1000² 或 2000² 且文件名含主图）
    mains = []
    for ext in ('*.png', '*.jpg'):
        mains += glob.glob(os.path.join(root, '03_产出', '图位', ext))
        mains += glob.glob(os.path.join(root, '03_产出', '*', '图位', ext))
    mains = [m for m in mains if '主图' in os.path.basename(m)
             and not os.path.basename(m).startswith(('_对比', '_tpl', 'T-'))]
    # 发布流水（是否已有草稿）
    ledgers = glob.glob(os.path.join(root, '03_产出', '**', '.run_publish_ledger.json'), recursive=True)
    st = []
    for l in ledgers:
        try:
            j = json.load(open(l, encoding='utf-8', errors='ignore'))
            st.append('%s/%s/task=%s/settled=%s' % (
                j.get('mode', '?'), j.get('publishType', '?'),
                (j.get('urlDirect') or {}).get('taskId', '-'),
                (j.get('urlDirect') or {}).get('settled', '-')))
        except Exception:
            st.append('ERR')
    # 已有 md 方案数
    mds = glob.glob(os.path.join(root, '03_产出', '*.md'))
    print('%-34s 主图%2d | 方案%2d | 已有草稿流水: %s' % (
        d[:34], len(mains), len(mds), '; '.join(st) if st else '无'))
print('DONE')
