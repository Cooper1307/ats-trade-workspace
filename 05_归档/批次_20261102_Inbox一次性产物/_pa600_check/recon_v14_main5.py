# PA600 主图05 · v14 规格复导实验（取证用，写入 00_Inbox，禁改区零接触）
# v14 口径: MAIN5 = 清洗07(ats-pa600-detail-multiview-clean) 自 y=1440 配件面板起点,
#           完整配件 + 补白/contain 到 1:1, 不裁主体。
# 目的: 测各变体字节量, 与"原版≈46KB(由zip体积差反推)"比对, 间接判断 14:21 改写是否换了渲染方式。
from PIL import Image
import os

base = "D:/MyData/projects/01-活跃项目/07_外贸业务/01_原始素材/产品发布素材/悍象/"
outdir = "D:/MyData/projects/01-活跃项目/07_外贸业务/00_Inbox/_pa600_check/"

src = base + "05_清洗投喂包_2026-10-17/ats-pa600-detail-multiview-clean.jpg"
im = Image.open(src)
print("SRC multiview-clean:", im.size)
w, h = im.size
panel = im.crop((0, 1440, w, h))
print("panel y=1440..end:", panel.size)

# A: contain 缩放到 1:1, 白边, q90
c = Image.new("RGB", (1000, 1000), "white")
s = min(1000 / panel.width, 1000 / panel.height)
nw, nh = int(panel.width * s), int(panel.height * s)
p2 = panel.resize((nw, nh), Image.LANCZOS)
c.paste(p2, ((1000 - nw) // 2, (1000 - nh) // 2))
c.save(outdir + "RECON_A_contain_q90.jpg", quality=90)
print("A contain q90 :", os.path.getsize(outdir + "RECON_A_contain_q90.jpg"), "B")

# B: 不缩放, 原尺寸居中补白到 1:1, q90
c2 = Image.new("RGB", (1000, 1000), "white")
c2.paste(panel, ((1000 - panel.width) // 2, (1000 - panel.height) // 2))
c2.save(outdir + "RECON_B_pad_q90.jpg", quality=90)
print("B pad    q90 :", os.path.getsize(outdir + "RECON_B_pad_q90.jpg"), "B")

# C: contain q95
c3 = Image.new("RGB", (1000, 1000), "white")
c3.paste(p2, ((1000 - nw) // 2, (1000 - nh) // 2))
c3.save(outdir + "RECON_C_contain_q95.jpg", quality=95)
print("C contain q95:", os.path.getsize(outdir + "RECON_C_contain_q95.jpg"), "B")

# D: 整幅 multiview 直接 contain 到 1:1(错误做法参照组 - 会含暗分隔)
c4 = Image.new("RGB", (1000, 1000), "white")
s4 = min(1000 / w, 1000 / h)
w4, h4 = int(w * s4), int(h * s4)
p4 = im.resize((w4, h4), Image.LANCZOS)
c4.paste(p4, ((1000 - w4) // 2, (1000 - h4) // 2))
c4.save(outdir + "RECON_D_fullmultiview_q90.jpg", quality=90)
print("D full-multiview contain q90:", os.path.getsize(outdir + "RECON_D_fullmultiview_q90.jpg"), "B")

print("CURRENT 05 (14:21 改写后): 137219 B")
print("反推原版(zip体积差 4.27->4.36MB, 扣README +212B): 约 44200~50200 B")
