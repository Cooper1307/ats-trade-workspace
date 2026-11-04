"""Emboss energy inside the marking box, before vs after the de-brand edit.

Reuses the same stroke detector on both images, so the comparison is like for
like. Near-zero after = the lettering is physically gone, not just dimmed.
"""
import os
import sys
from PIL import Image, ImageFilter, ImageChops

WORK = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\03_PU承载轮_80x75-6204\03_产出\图位\_work"
SRC = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\03_PU承载轮_80x75-6204\01_快照\记录_PU承载轮_采集发布页_20261103_files"
MEDIA = r"D:\MyData\projects\01-活跃项目\07_外贸业务\media-output"
sys.path.insert(0, WORK)
from deemboss_lib import find_strokes

PAIRS = [
    ("V1", "H4c3c414550ee4574af85c24171fe1147M.png", "img-mw0hk148-b830eb11.png", (110, 300, 340, 420)),
    ("V2", "Hd68e1b68372d4b29843eee9999695732L.png", "img-mw0hk18g-e9fb19b4.png", (140, 390, 430, 535)),
    ("V3", "He238e2f7e3f241d7862f61eff84fad49c.png", "img-mw0hk0vf-055e1820.png", (150, 430, 470, 590)),
]


def emboss_energy(img, box, thresh=6):
    """Count emboss-like residuals and total deviation inside box."""
    seeds = find_strokes(img, box, thresh=thresh)
    return len(seeds), round(sum(seeds.values()) / float(max(1, len(seeds))), 2)


for tag, src_name, out_name, box in PAIRS:
    a = Image.open(os.path.join(SRC, src_name)).convert("RGB")
    b = Image.open(os.path.join(MEDIA, out_name)).convert("RGB").resize(a.size, Image.LANCZOS)
    ca, cb = a.crop(box), b.crop(box)
    ga = ca.convert("L").filter(ImageFilter.BoxBlur(13))
    gb = cb.convert("L").filter(ImageFilter.BoxBlur(13))
    ea = sum(ImageChops.difference(ca.convert("L"), ga).convert("L").histogram()[i] * i for i in range(256))
    eb = sum(ImageChops.difference(cb.convert("L"), gb).convert("L").histogram()[i] * i for i in range(256))
    n_a, m_a = emboss_energy(a, box)
    n_b, m_b = emboss_energy(b, box)
    print("%s box=%s  seeds %d -> %d (-%.1f%%)  mean_resid %.2f -> %.2f  total_energy %d -> %d (-%.1f%%)" % (
        tag, box, n_a, n_b, 100.0 * (n_a - n_b) / max(1, n_a), m_a, m_b, ea, eb, 100.0 * (ea - eb) / max(1, ea)))
