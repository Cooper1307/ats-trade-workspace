# PA600 主图05 · 编码器指纹鉴定（取证用）
# 比对 14:21 改写的 05 与 v14 期未动图片的: EXIF Software/时间、JPEG marker 序列、DQT 量化表指纹
from PIL import Image
import os

base = "D:/MyData/projects/01-活跃项目/07_外贸业务/01_原始素材/产品发布素材/悍象/"

def markers_and_dqt(data):
    i, out, dqts = 2, [], []
    n = len(data)
    while i < n - 1:
        if data[i] != 0xFF:
            i += 1
            continue
        m = data[i + 1]
        if m == 0xD8:
            out.append("SOI")
            i += 2
            continue
        if m == 0xD9 or m == 0x01 or (0xD0 <= m <= 0xD7):
            i += 2
            continue
        if m == 0xDA:
            out.append("SOS")
            break
        if i + 4 > n:
            break
        ln = int.from_bytes(data[i + 2:i + 4], "big")
        seg = data[i + 4:i + 2 + ln]
        out.append("FF%02X(%dB)" % (m, ln))
        if m == 0xDB:
            dqts.append(seg.hex())
        i += 2 + ln
    return out, dqts

files = [
    ("CUR-05  (14:21改写后)", "01_主机素材/01_主图/悍象-PA电动葫芦-主图-配件全家福-ATS-05.jpg"),
    ("PKG-04  (v14期未动)", "悍象PA_最终交付包_2026-10-18/01_主图/1_白底斜视-ATS-04.jpg"),
    ("PKG-02  (v14期未动)", "悍象PA_最终交付包_2026-10-18/01_主图/2_侧视-ATS-02.jpg"),
    ("PKG-07  (v14期未动)", "悍象PA_最终交付包_2026-10-18/02_详情图/悍象-PA电动葫芦-详情图-配件-07.jpg"),
    ("PKG-公司工厂(v14期未动)", "悍象PA_最终交付包_2026-10-18/02_详情图/悍象-PA电动葫芦-详情图-公司工厂.jpg"),
    ("FEED-multiview(10-18 13:18)", "05_清洗投喂包_2026-10-17/ats-pa600-detail-multiview-clean.jpg"),
]

for tag, rel in files:
    p = base + rel
    if not os.path.exists(p):
        print(tag, "MISSING", rel)
        continue
    data = open(p, "rb").read()
    im = Image.open(p)
    mk, dqt = markers_and_dqt(data)
    print("=" * 78)
    print("%s | %d B | %s" % (tag, len(data), im.size))
    print("  markers:", " ".join(mk[:8]))
    print("  DQT[0][:24]:", dqt[0][:24] if dqt else None)
    ex = im.getexif()
    got = False
    for k, v in ex.items():
        got = True
        print("  EXIF %s: %s" % (k, repr(v)[:90]))
    if not got:
        print("  EXIF: (无)")
    for k, v in im.info.items():
        if k in ("jfif", "jfif_version", "jfif_unit", "jfif_density"):
            print("  info %s: %s" % (k, v))
