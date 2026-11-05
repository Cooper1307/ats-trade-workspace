# -*- coding: utf-8 -*-
# 铭牌实拍脱敏：1) 红字日期水印像素修复 2) 金圣品牌与手机号区域涂白
from PIL import Image, ImageChops, ImageDraw

SRC = r"D:\MyData\projects\01-活跃项目\07_外贸业务\10_对外交付\ATS-EC500_FSZ6_Wiring_Diagram_20261029\02_实拍_20261028\电梯控制板_图02_高体板铭牌与圆形插头_20261028.jpg"
DST = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\01_控制板_ATS-EC500\02_素材\电梯控制板_图02_高体板铭牌_遮挡版_20261104.png"

im = Image.open(SRC).convert("RGB")
W, H = im.size

R, G, B = im.split()
maxGB = ImageChops.lighter(G, B)
diff = ImageChops.subtract(R, maxGB)          # 红偏移量
mask = diff.point(lambda v: 255 if v > 30 else 0)
strong = R.point(lambda v: 255 if v >= 170 else 0)
m_white = ImageChops.darker(mask, strong)     # 亮红（白底上的粉字）→ 白
m_black = ImageChops.subtract(mask, m_white)  # 暗红（叠在黑字上）→ 近黑

white = Image.new("L", im.size, 255)
black = Image.new("L", im.size, 25)
def fix(band):
    return Image.composite(white, Image.composite(black, band, m_black), m_white)

im = Image.merge("RGB", (fix(R), fix(G), fix(B)))

d = ImageDraw.Draw(im)
boxes = [
    (0.848, 0.455, 0.952, 0.545),   # 金圣 / 自动化电器
    (0.576, 0.488, 0.744, 0.560),   # 13518695680
]
for x0, y0, x1, y1 in boxes:
    d.rectangle([int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H)], fill=(255, 255, 255))

im.save(DST)
print("OK size=%dx%d ->" % (W, H), DST)
