# -*- coding: utf-8 -*-
"""列出指定区内「不可读」文件名及其父目录，供人工研判用途（只读）。"""
import os, re, sys

ROOT = r"D:\MyData\projects\01-活跃项目\07_外贸业务"
ZONES = ["10_对外交付", "11_单据"]

CJK = re.compile(r'[\u4e00-\u9fff]')
OPAQUE = [
    re.compile(r'^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-'),
    re.compile(r'^O1CN', re.I), re.compile(r'^H[0-9a-fA-F]{16}'),
    re.compile(r'^image\s*\(\d+\)', re.I), re.compile(r'^IMG[_ -]?\d', re.I),
    re.compile(r'^DSC[_ -]?\d', re.I), re.compile(r'^screencapture', re.I),
    re.compile(r'^Snipaste', re.I), re.compile(r'^Weixin Image', re.I),
    re.compile(r'^ChatGPT Image', re.I), re.compile(r'^\d{10,}'),
    re.compile(r'^[0-9a-fA-F]{20,}'),
]

def opaque(fn):
    name = os.path.splitext(fn)[0]
    if not CJK.search(name) and not re.search(r'[A-Za-z]{3,}', name):
        return True
    return any(r.search(fn) for r in OPAQUE)

def main():
    for z in ZONES:
        base = os.path.join(ROOT, z)
        if not os.path.isdir(base):
            continue
        print(f"\n===== {z} =====")
        for cur, dirs, files in os.walk(base):
            dirs[:] = [x for x in dirs if not x.endswith('_files') and x != '2']
            bad = [f for f in sorted(files) if opaque(f)]
            if bad:
                rel = cur.replace(ROOT + "\\", "")
                print(f"  [{rel}]")
                for f in bad:
                    sz = os.path.getsize(os.path.join(cur, f))
                    print(f"      {f}   ({sz} B)")

if __name__ == '__main__':
    main()
