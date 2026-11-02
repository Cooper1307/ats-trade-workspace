# 交叉参照: 网页AI交付包(FBYS-HA, 10-03) 图片的 JPEG 指纹 vs CUR-05
# 目的: 若 DQT/编码剖面一致 → 14:21 改写用的是同一套网页AI图像工具
import zipfile, io
from PIL import Image

zp = "D:/MyData/projects/01-活跃项目/07_外贸业务/00_Inbox/_网页AI交付包_FBYS-HA_20261003.zip"
cur = "D:/MyData/projects/01-活跃项目/07_外贸业务/01_原始素材/产品发布素材/悍象/01_主机素材/01_主图/悍象-PA电动葫芦-主图-配件全家福-ATS-05.jpg"

def fingerprint(data):
    i, mk, dqt = 2, [], []
    n = len(data)
    while i < n - 1:
        if data[i] != 0xFF:
            i += 1
            continue
        m = data[i + 1]
        if m == 0xD8:
            mk.append("SOI"); i += 2; continue
        if m == 0xD9 or m == 0x01 or (0xD0 <= m <= 0xD7):
            i += 2; continue
        if m == 0xDA:
            mk.append("SOS"); break
        if i + 4 > n:
            break
        ln = int.from_bytes(data[i + 2:i + 4], "big")
        seg = data[i + 4:i + 2 + ln]
        mk.append("FF%02X" % m)
        if m == 0xDB:
            dqt.append(seg[:12].hex())
        i += 2 + ln
    return " ".join(mk[:7]), dqt[0] if dqt else None

print("CUR-05 :", fingerprint(open(cur, "rb").read()))
z = zipfile.ZipFile(zp)
imgs = [n for n in z.namelist() if n.lower().endswith((".jpg", ".jpeg"))]
print("FBYS-HA zip jpg count:", len(imgs))
for n in imgs[:12]:
    data = z.read(n)
    try:
        im = Image.open(io.BytesIO(data))
        mk, d = fingerprint(data)
        print("  %-58s %7d B %s DQT0=%s" % (n.split("/")[-1][:58], len(data), im.size, d))
    except Exception as e:
        print("  ", n, "ERR", e)
