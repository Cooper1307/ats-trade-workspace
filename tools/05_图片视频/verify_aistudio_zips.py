# -*- coding: utf-8 -*-
"""只读校验 13 个 AI Studio 包：格式白名单 / 三件套 / 敏感词残留 / 体积 / 配对索引。"""
import os
import re
import glob
import zipfile

OUT = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\_AIStudio审校包_20261110'
ALLOW = {'.md', '.txt', '.csv', '.png', '.jpg', '.jpeg', '.webp', '.pdf'}
MUST = ('README.md', '00_审校上下文.txt', '01_共用规范.txt')
SENS = [
    (r'1[3-9]\d{9}', '手机号'),
    (r'[\w.+-]+@[\w-]+\.[\w.-]+', '邮箱'),
    (r'¥\s?\d', '人民币价'),
    (r'US\s?\$\s?\d|\$\s?\d', '美元价'),
    (r'上海博盛|上海鹏博盛|PEPSEN|Pepson|LANDCROWN|AstraRoll|润德|Running World', '上游厂名'),
]
# 上下文/规范里作为「禁用说明」出现的词不算残留
ALLOW_CTX = ('00_审校上下文.txt', '01_共用规范.txt', 'README.md')

zips = sorted(glob.glob(os.path.join(OUT, '*.zip')))
print('zip 数:', len(zips))
bad_total = 0
for z in zips:
    with zipfile.ZipFile(z) as f:
        names = f.namelist()
        ext_bad = [n for n in names if os.path.splitext(n)[1].lower() not in ALLOW]
        miss = [m for m in MUST if m not in names]
        leaks = []
        for n in names:
            if not n.endswith('.md') or n in ALLOW_CTX:
                continue
            t = f.read(n).decode('utf-8', errors='ignore')
            for pat, tag in SENS:
                for m in re.finditer(pat, t):
                    leaks.append('%s: %s=%s' % (n[:28], tag, m.group(0)[:24]))
        sizes = sorted(((i.file_size, i.filename) for i in f.infolist()), reverse=True)[:2]
        rd = f.read('README.md').decode('utf-8', errors='ignore')
        rows = len([l for l in rd.splitlines() if l.startswith('| 成图_') or l.startswith('| 0')])
        ok = not ext_bad and not miss and not leaks
        print('%s %-52s files=%2d %6dKB 索引行=%d' %
              ('OK  ' if ok else 'BAD ', os.path.basename(z)[:52], len(names),
               os.path.getsize(z) // 1024, rows))
        if ext_bad:
            print('   不支持格式:', ext_bad[:5]); bad_total += 1
        if miss:
            print('   缺三件套:', miss); bad_total += 1
        if leaks:
            print('   敏感残留:', leaks[:6]); bad_total += 1
        for s, n in sizes:
            if s > 4 * 1024 * 1024:
                print('   大文件: %s %dMB' % (n[:52], s // 1048576))
print('\nBAD 合计:', bad_total)
print('DONE')
