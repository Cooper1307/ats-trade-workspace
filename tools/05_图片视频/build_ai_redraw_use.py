# -*- coding: utf-8 -*-
r"""1) 03 结构分解图（英文标注）→ 详情 D5，750 宽。
2) 06 橙轮卖点海报 → 裁掉底部营销条 + 左下 `H Factory Direct Sales` 圆标，750 宽。
不重绘产品，只裁切/缩放。
"""
import os
from PIL import Image

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化'

# ---- 03 D5 结构分解（英文标注，AI 重绘素材）----
src03 = os.path.join(BASE, r'03_PU承载轮_80x75-6204\02_素材\AI重绘_20261109\AI重绘_03_结构分解_6204轴承孔_20261109.png')
out03 = os.path.join(BASE, r'03_PU承载轮_80x75-6204\03_产出\图位\ATS-PUW8075-6204_详情D5_结构分解_EN_v1_750.png')
im = Image.open(src03).convert('RGB')
w, h = im.size
im.resize((750, int(h * 750 / w)), Image.LANCZOS).save(out03, 'PNG', optimize=True)
print('OK 03 D5', Image.open(out03).size, os.path.getsize(out03) // 1024, 'KB')

# ---- 06 去标：裁掉底部营销条 + 左下直销圆标 ----
src06 = os.path.join(BASE, r'06_pepsen供应商商品_1062634423847\02_素材\AI重绘_20261109\AI重绘_06_橙轮卖点海报_含工厂直销需去标_20261109.png')
out06 = os.path.join(BASE, r'06_pepsen供应商商品_1062634423847\03_产出\图位\ASTRA-PU_详情D5_橙轮卖点_去标_v1_750.jpg')
im6 = Image.open(src06).convert('RGB')
w6, h6 = im6.size
# 逐张目检：底部红条 + "Customized according to requirements." + 左下圆标都在 y>0.74 区域
crop = im6.crop((0, 0, w6, int(h6 * 0.735)))
cw, ch = crop.size
crop.resize((750, int(ch * 750 / cw)), Image.LANCZOS).save(out06, 'JPEG', quality=92, optimize=True)
print('OK 06 D5', crop.size, '->', Image.open(out06).size, os.path.getsize(out06) // 1024, 'KB')
print('DONE')
