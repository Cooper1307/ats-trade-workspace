# -*- coding: utf-8 -*-
"""只读探测：scrapling 到底装在哪、以什么形式存在。
不安装、不改任何东西，只枚举与打印。
"""
import os
import sys
import glob
import importlib.metadata as md

print('=== 当前解释器 ===')
print(sys.executable, sys.version)

print('\n=== 已装包里含 scrap/crawl/spider/playwright/camoufox 的 ===')
try:
    names = sorted({d.metadata['Name'] for d in md.distributions() if d.metadata.get('Name')})
    for n in names:
        if any(k in n.lower() for k in ('scrap', 'crawl', 'spider', 'playwright',
                                         'camoufox', 'selenium', 'curl_cffi', 'httpx',
                                         'requests', 'bs4', 'lxml', 'parsel')):
            try:
                print('  %-28s %s' % (n, md.version(n)))
            except Exception:
                print('  %-28s (版本未知)' % n)
    print('  已装包总数:', len(names))
except Exception as e:
    print('  枚举失败:', e)

print('\n=== scrapling 是否可 import ===')
try:
    import scrapling
    print('  OK import ->', scrapling.__file__)
except Exception as e:
    print('  NO:', type(e).__name__, e)

print('\n=== 常见安装根下名为 scrapling* 的目录/venv ===')
roots = [
    r'D:\MyData\installations',
    r'C:\Users\Lenovo',
    r'C:\Users\Lenovo\AppData\Local\Programs',
    r'D:\MyData\projects',
]
skip = {'AppData\\Local\\Microsoft', 'AppData\\Local\\Temp',
        '.git', 'node_modules', '__pycache__'}
hits = []
for root in roots:
    if not os.path.isdir(root):
        continue
    for dirpath, dirnames, filenames in os.walk(root):
        low = dirpath.lower()
        if any(s.lower() in low for s in skip):
            dirnames[:] = []
            continue
        # 只看目录名匹配，且剪掉 node_modules 之类的大目录
        dirnames[:] = [d for d in dirnames
                       if d not in ('node_modules', '__pycache__', '.git')
                       and 'elevateddiagnostics' not in d.lower()]
        for d in dirnames:
            if 'scrapling' in d.lower():
                hits.append(os.path.join(dirpath, d))
        # 深度上限，避免扫穿整个盘
        if dirpath.count(os.sep) - root.count(os.sep) >= 5:
            dirnames[:] = []
for h in hits[:40]:
    print('  DIR', h)
if not hits:
    print('  未找到 scrapling 命名目录')

print('\n=== site-packages 下 scrapling* ===')
for sp in glob.glob(r'C:\Users\Lenovo\**\site-packages\scrapling*', recursive=True) + \
          glob.glob(r'D:\MyData\**\site-packages\scrapling*', recursive=True):
    print('  ', sp)

print('\n=== 所有盘符 ===')
import string
disks = [d + ':\\' for d in string.ascii_uppercase if os.path.exists(d + ':\\')]
print('  ', disks)

print('\n=== user-site / pip 自定义 target / sys.path ===')
try:
    import site
    print('  user-site :', site.getusersitepackages())
    print('  ENABLE_USER_SITE:', site.ENABLE_USER_SITE)
except Exception as e:
    print('  site err', e)
for k, v in sorted(os.environ.items()):
    if any(t in k.upper() for t in ('PYTHON', 'PIP', 'VIRTUAL_ENV', 'CONDA', 'UV_')):
        print('  ENV %-24s = %s' % (k, v))
print('  sys.path:')
for p in sys.path:
    print('    ', p)

print('\n=== 全盘（含其它盘符）找 scrap* / crawl* 命名的 venv、clone、dist-info ===')
extra_roots = disks + [
    r'C:\ProgramData', r'C:\Program Files', r'C:\Program Files (x86)',
    r'C:\Users\Lenovo\AppData\Local\Programs',
    r'C:\Users\Lenovo\Desktop', r'C:\Users\Lenovo\Downloads',
    r'C:\Users\Lenovo\Documents', r'C:\Users\Lenovo\scoop',
]
found = []
for root in extra_roots:
    if not os.path.isdir(root):
        continue
    try:
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames
                           if d.lower() not in ('node_modules', '__pycache__', '.git',
                                                'temp', 'crashdumps', 'elevateddiagnostics')]
            depth = dirpath.count(os.sep) - root.count(os.sep)
            for d in dirnames:
                dl = d.lower()
                if dl.startswith(('scrapling', 'scrapling-', 'mcp-scrap', 'scrapegraph')) \
                        or 'scrapling' in dl:
                    found.append(os.path.join(dirpath, d))
            for fn in filenames:
                fl = fn.lower()
                if fl.startswith('scrapling') and fl.endswith(('.whl', '.exe', '.toml', '.json')):
                    found.append(os.path.join(dirpath, fn))
            if depth >= 4:
                dirnames[:] = []
    except Exception as e:
        print('  skip root', root, type(e).__name__)
for f in found[:50]:
    print('  HIT', f)
if not found:
    print('  全盘未发现 scrapling 安装/clone/whl')

print('\n=== 工作区 MCP / skills 配置里是否提到 scrapling ===')
for cfg in glob.glob(r'D:\MyData\projects\**\*.json', recursive=True) + \
           glob.glob(r'C:\Users\Lenovo\.codebuddy\**\*.json', recursive=True):
    try:
        with open(cfg, 'r', encoding='utf-8', errors='ignore') as f:
            if 'scrapling' in f.read().lower():
                print('  MENTION', cfg)
    except Exception:
        pass
print('DONE')
