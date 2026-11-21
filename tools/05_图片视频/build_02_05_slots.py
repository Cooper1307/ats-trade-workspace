# -*- coding: utf-8 -*-
r"""02 滑板车胎：现成白底尺寸图 → D2 尺寸图（750 宽）；无干净产品主图，登记待外采。
05 叉车轮辋：现有 4 张网络参考图被大红水印覆盖，不可用；本脚本只做 02 的 D2。
"""
import os

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化'
SRC = os.path.join(BASE, r'02_滑板车胎_9.5-250\02_素材\原图取回_20261103\Hbf65f94ac411403ebc65e35552ba8725l.jpg')
OUT = os.path.join(BASE, r'02_滑板车胎_9.5-250\03_产出\图位')
os.makedirs(OUT, exist_ok=True)

from PIL import Image  # noqa: E402

im = Image.open(SRC).convert('RGB')
w, h = im.size
nh = int(h * 750 / w)
im = im.resize((750, nh), Image.LANCZOS)
p = os.path.join(OUT, 'ATS-SCT95_详情D2_尺寸图_224x155x71_v1_750.jpg')
im.save(p, 'JPEG', quality=92, optimize=True)
print('OK', os.path.basename(p), im.size, os.path.getsize(p) // 1024, 'KB')
