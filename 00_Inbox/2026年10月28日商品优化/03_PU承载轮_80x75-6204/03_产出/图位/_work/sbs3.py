"""Full-frame side-by-side for the V3 floor photograph after de-branding."""
import os
from PIL import Image

WORK = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\03_PU承载轮_80x75-6204\03_产出\图位\_work"
SRC = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\03_PU承载轮_80x75-6204\01_快照\记录_PU承载轮_采集发布页_20261103_files"
MEDIA = r"D:\MyData\projects\01-活跃项目\07_外贸业务\media-output"

a = Image.open(os.path.join(SRC, "He238e2f7e3f241d7862f61eff84fad49c.png")).convert("RGB")
b = Image.open(os.path.join(MEDIA, "img-mw0hk0vf-055e1820.png")).convert("RGB")
side = 620
a2 = a.resize((side, side), Image.LANCZOS)
b2 = b.resize((side, side), Image.LANCZOS)
cmp_ = Image.new("RGB", (side * 2 + 10, side), (255, 0, 255))
cmp_.paste(a2, (0, 0))
cmp_.paste(b2, (side + 10, 0))
cmp_.save(os.path.join(WORK, "V3_sbs2.png"))
print("wrote V3_sbs2.png  left=source photo  right=de-branded result")
