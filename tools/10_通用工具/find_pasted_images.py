# -*- coding: utf-8 -*-
"""只读：扫描常见附件/临时目录，找最近 3 天内新增的图片（用于定位用户粘贴的 4 张实拍图）。"""
import os
import time
from datetime import datetime

ROOTS = [
    r'C:\Users\Lenovo\.codebuddy',
    r'C:\Users\Lenovo\AppData\Local\Temp',
    r'C:\Users\Lenovo\AppData\Roaming\CodeBuddy',
    r'C:\Users\Lenovo\AppData\Roaming\Code',
    r'C:\Users\Lenovo\Documents',
    r'C:\Users\Lenovo\Downloads',
    r'C:\Users\Lenovo\Desktop',
    r'D:\MyData\projects\01-活跃项目\07_外贸业务\.codebuddy',
]
EXT = ('.png', '.jpg', '.jpeg', '.webp')
CUT = time.time() - 3 * 86400
hits = []

for root in ROOTS:
    if not os.path.isdir(root):
        continue
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames
                       if d.lower() not in ('node_modules', '__pycache__', '.git',
                                            'cache', 'caches', 'code cache',
                                            'gpucache', 'service worker')]
        for fn in filenames:
            if not fn.lower().endswith(EXT):
                continue
            p = os.path.join(dirpath, fn)
            try:
                st = os.stat(p)
            except Exception:
                continue
            if st.st_mtime < CUT or st.st_size < 20000:
                continue
            hits.append((st.st_mtime, st.st_size, p))
        if dirpath.count(os.sep) - root.count(os.sep) > 6:
            dirnames[:] = []

hits.sort(reverse=True)
print('候选图片（近3天，>20KB）：%d 张' % len(hits))
for mt, sz, p in hits[:40]:
    print('  %s  %7dKB  %s' % (datetime.fromtimestamp(mt).strftime('%Y-%m-%d %H:%M'),
                               sz // 1024, p))
print('DONE')
