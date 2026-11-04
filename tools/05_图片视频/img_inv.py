"""图片素材盘点：真实格式（magic）、尺寸、大小、内容重复检测。

用法:
    python -X utf8 tools/05_图片视频/img_inv.py <目录或glob通配符>
    例（中文路径在命令行会乱码，用 ASCII 通配符让 glob 解析）:
    python -X utf8 tools/05_图片视频/img_inv.py "d:\\MyData\\projects\\01-*\\07_*\\01_*\\*\\*FIFO*"
"""
import glob
import hashlib
import os
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

try:
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
except ImportError:
    Image = None

MAGIC = [
    (b"\x89PNG\r\n\x1a\n", "PNG"),
    (b"\xff\xd8\xff", "JPEG"),
    (b"GIF8", "GIF"),
    (b"RIFF", "RIFF"),
    (b"BM", "BMP"),
]


def true_format(path):
    with open(path, "rb") as f:
        head = f.read(16)
    for sig, name in MAGIC:
        if head.startswith(sig):
            if name == "RIFF":
                tag = head[8:12]
                if tag == b"WEBP":
                    return "WEBP"
                if tag == b"AVIF":
                    return "AVIF"
                return "RIFF?"
            return name
    if head[4:12] == b"ftypavif":
        return "AVIF"
    if head[4:8] == b"ftyp":
        return "ISO容器(" + head[8:12].decode("ascii", "replace") + ")"
    return "?"


def md5(path, chunk=1 << 20):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(chunk), b""):
            h.update(b)
    return h.hexdigest()[:12]


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    pat = sys.argv[1]
    hits = [h for h in glob.glob(pat) if os.path.isdir(h)]
    if not hits:
        print(f"未找到目录: {pat}")
        return 1
    if len(hits) > 1:
        print(f"通配符命中 {len(hits)} 个目录，请更精确:")
        for h in hits:
            print("  " + h)
        return 1
    d = hits[0]
    print(f"目录: {d}\n")

    rows = []
    for fn in sorted(os.listdir(d)):
        p = os.path.join(d, fn)
        if not os.path.isfile(p):
            continue
        tf = true_format(p)
        ext = os.path.splitext(fn)[1].lstrip(".").lower()
        w = h = 0
        if Image is not None:
            try:
                with Image.open(p) as im:
                    w, h = im.size
            except Exception:
                pass
        ratio = round(w / h, 3) if h else 0
        rows.append((fn, ext, tf, w, h, ratio, os.path.getsize(p), md5(p)))

    print(f"{'文件名':<62}{'扩展':<6}{'真实':<16}{'宽x高':<14}{'比例':<8}{'MB':<7}{'MD5'}")
    print("-" * 130)
    for fn, ext, tf, w, h, ratio, sz, h5 in rows:
        flag = ""
        if ext not in ("jpg", "jpeg", "png") or tf not in ("JPEG", "PNG"):
            flag = "  <== 非标准格式"
        print(f"{fn[:60]:<62}{ext:<6}{tf:<16}{str(w) + 'x' + str(h):<14}{ratio:<8}{sz / 1048576:<7.2f}{h5}{flag}")

    seen = {}
    for r in rows:
        seen.setdefault(r[7], []).append(r[0])
    dups = {k: v for k, v in seen.items() if len(v) > 1}

    print(f"\n总计 {len(rows)} 个文件")
    print("\n=== 内容重复组（MD5 相同）===")
    for k, v in dups.items():
        print(f"  {k}: {v}")
    if not dups:
        print("  （无）")

    print("\n=== 判定汇总（阿里标准：主图 1:1 / >640x640 / <=1000 / <=5M / jpg|png；详情页 宽>=1200 建议）===")
    print(f"AVIF（阿里不收，需转）: {sum(1 for r in rows if r[2] == 'AVIF')}")
    print(f"名实不符: {sum(1 for r in rows if r[1] != {'JPEG': 'jpg', 'PNG': 'png'}.get(r[2], r[1].lower()))}")
    print(f"1:1 正方形: {sum(1 for r in rows if r[5] and abs(r[5] - 1) < 0.01)}")
    print(f"宽度 >=1200px: {sum(1 for r in rows if r[3] >= 1200)}")
    print(f"单边 >1000 或 >5M（若做主图需缩）: {sum(1 for r in rows if (r[3] > 1000 or r[4] > 1000 or r[6] > 5 * 1048576))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
