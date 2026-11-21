# -*- coding: utf-8 -*-
import os
import glob
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
tot = ok_n = 0
for p in sorted(glob.glob(os.path.join(BASE, '*', '03_产出', '图位', '*.png'))):
    with Image.open(p) as im:
        w, h = im.size
        ex = bool(im.getexif())
        px = im.convert('RGB').load()
        c = [min(px[0, 0]), min(px[w - 1, 0]), min(px[0, h - 1]), min(px[w - 1, h - 1])]
    mb = os.path.getsize(p) / 1048576
    ok = (w == 1000 and h == 1000 and not ex and min(c) >= 250 and mb < 5)
    tot += 1
    ok_n += 1 if ok else 0
    print('%s %-56s %sx%s MB%.2f corners%s exif%s' %
          ('PASS' if ok else 'FAIL', os.path.basename(p)[:56], w, h, mb, c, ex))
print('TOTAL', tot, 'PASS', ok_n, 'FAIL', tot - ok_n)
