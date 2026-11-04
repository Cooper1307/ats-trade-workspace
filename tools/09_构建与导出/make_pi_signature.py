# -*- coding: utf-8 -*-
"""
从历史 PI 模板 xlsx 中提取 CEO 手写签名，做紧裁 + 背景提白，输出到 11_单据/_assets。

要点（踩过的坑）：
- 墨迹阈值必须放宽到 ~185：签名的细笔画/上升弧线灰度落在 110~185，阈值过严会把笔画当背景裁掉；
- 边界用"墨迹累计分位"定位（默认 99.5%），避免零星噪点把画布撑大；
- 背景提白阈值 195：手机拍的白纸背景通常在 170~210，不拉白会在页面上形成可见灰框；
- 只做裁剪与提白，不做边缘硬裁，防止切到笔画。

用法：
    python tools/09_构建与导出/make_pi_signature.py
"""
import io
import zipfile
from pathlib import Path

from PIL import Image

ROOT = Path(r"D:\MyData\projects\01-活跃项目\07_外贸业务")
TEMPLATE = ROOT / r"01_原始素材\ATS-JOY-离职文件整理\报价单\叉车报价\意大利\PDC\ATS20260511.xlsx"
MEDIA = "xl/media/image2.jpeg"
OUT = ROOT / r"11_单据\_assets\ATS_signature.png"

INK_TH = 178        # 判定为墨迹的灰度上限（含细笔画）
BLACK_TH = 140      # 压成纯黑的灰度上限
WHITE_TH = 200      # 提成纯白的灰度下限
PAD = 22            # 裁剪留白（原图像素）
OUT_WIDTH = 640     # 输出宽度
MIN_COUNT = 3       # 行列被视为"有笔画"的最小像素数
MAX_GAP = 200       # 允许的笔画间空隙（原图像素）；签名内部间隙远小于此，远处噪点则远超


def dense_span(counts, min_count=MIN_COUNT, max_gap=MAX_GAP):
    """从墨迹最密集处向两侧扩展，遇到超过 max_gap 的空白即停——避免把远处噪点包进画布。"""
    peak = max(range(len(counts)), key=lambda i: counts[i])
    lo = hi = peak
    gap = 0
    for i in range(peak - 1, -1, -1):
        if counts[i] >= min_count:
            lo, gap = i, 0
        else:
            gap += 1
            if gap > max_gap:
                break
    gap = 0
    for i in range(peak + 1, len(counts)):
        if counts[i] >= min_count:
            hi, gap = i, 0
        else:
            gap += 1
            if gap > max_gap:
                break
    return lo, hi


def main() -> None:
    zf = zipfile.ZipFile(TEMPLATE)
    img = Image.open(io.BytesIO(zf.read(MEDIA))).convert("L")
    w, h = img.size
    px = img.load()

    rowc = [0] * h
    colc = [0] * w
    for y in range(h):
        for x in range(0, w, 2):
            if px[x, y] < INK_TH:
                rowc[y] += 1
                colc[x] += 1

    rl, rr = dense_span(rowc)
    cl, cr = dense_span(colc)
    print(f"signature span: col {cl}-{cr}, row {rl}-{rr}")

    box = (max(0, cl - PAD), max(0, rl - PAD), min(w, cr + PAD), min(h, rr + PAD))
    crop = img.crop(box)
    # 对比度拉伸：细笔画（150~200）也压深，避免视觉上像被截断
    crop = crop.point(
        lambda p: 255 if p >= WHITE_TH else (0 if p < BLACK_TH else int((p - BLACK_TH) * 255 / (WHITE_TH - BLACK_TH)))
    )

    cw, ch = crop.size
    p2 = crop.load()
    edges = {
        "top": sum(1 for x in range(0, cw, 2) if p2[x, 0] < 150),
        "bottom": sum(1 for x in range(0, cw, 2) if p2[x, ch - 1] < 150),
        "left": sum(1 for y in range(0, ch, 2) if p2[0, y] < 150),
        "right": sum(1 for y in range(0, ch, 2) if p2[cw - 1, y] < 150),
    }
    print("edge ink counts (should be ~0):", edges)

    out_h = round(ch * OUT_WIDTH / cw)
    crop = crop.resize((OUT_WIDTH, out_h))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    crop.save(OUT)
    print(f"saved {OUT} {crop.size} ratio {OUT_WIDTH / out_h:.2f}")


if __name__ == "__main__":
    main()
