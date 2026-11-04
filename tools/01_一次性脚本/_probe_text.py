#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""定位 PDF 里指定字符串的 bbox。用法：python tools/01_一次性脚本/_probe_text.py in.pdf 串1 [串2 ...]"""
import sys
import pathlib
import fitz

doc = fitz.open(sys.argv[1])
needles = sys.argv[2:]
out = []
for pno, page in enumerate(doc):
    for nd in needles:
        for r in page.search_for(nd):
            out.append(f"p{pno + 1} {nd!r} -> {tuple(round(v, 1) for v in r)}")
    out.append(f"-- p{pno + 1} rect={tuple(round(v, 1) for v in page.rect)} "
               f"rot={page.rotation} media={tuple(round(v, 1) for v in page.mediabox)}")
pathlib.Path("tmp_probe.txt").write_text("\n".join(out), encoding="utf-8")
print("ok")
