"""实测：渲染结果里的二维码能否正常扫出正确链接。
用 OpenCV 直接解码，不靠肉眼判断。

做法：定位所有二维码位置 → 逐个裁切单独解码。
（OpenCV 整页一次性 detectAndDecodeMulti 在同页多码时会漏检，故先定位再单解；
  detectMulti 找不到时回退 detect()，再回退放大 2 倍重试。）

用法：
    python check_qr.py 截图.png
"""
import sys
import numpy as np
import cv2

EXPECT = {
    "https://wa.me/8615282651307": "WhatsApp",
    "https://u.wechat.com/MNAXjaP9CoNNIY9_gO5Tmv4?s=2": "WeChat",
}

path = sys.argv[1] if len(sys.argv) > 1 else "_qr_1x.png"

# 中文路径用 fromfile + imdecode（cv2.imread 在 Windows 上读不了非 ASCII 路径）
img = cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_COLOR)
if img is None:
    raise SystemExit(f"读不到图片：{path}")
print("image:", img.shape[1], "x", img.shape[0])

det = cv2.QRCodeDetector()


def locate(gray):
    ok, pts = det.detectMulti(gray)
    if pts is not None and len(pts):
        return list(pts)
    ok, pts = det.detect(gray)          # 单码兜底
    return [pts] if ok else []


pts = locate(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY))
if not pts:                              # 放大重试
    big = cv2.resize(img, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    pts = [p / 2.0 for p in locate(cv2.cvtColor(big, cv2.COLOR_BGR2GRAY))]

gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
found, bad = [], []
for p in pts:
    x, y, w, h = cv2.boundingRect(np.asarray(p, np.float32))
    pad = max(10, int(w * 0.08))
    crop = gray[max(0, y - pad):y + h + pad, max(0, x - pad):x + w + pad]
    text = det.detectAndDecode(crop)[0].strip()
    tag = EXPECT.get(text, "未知内容")
    print(f"  QR {w}x{h} -> [{tag}] {text!r}")
    (found if text in EXPECT else bad).append(text or f"(未解码 {w}x{h})")

if not pts:
    print("RESULT: FAIL — 未定位到任何二维码")
elif bad or not found:
    print(f"RESULT: FAIL — 解不出预期链接：{bad}")
elif len(found) == len(pts):
    kinds = "、".join(EXPECT[t] for t in found)
    print(f"RESULT: PASS — 共 {len(pts)} 枚二维码全部解码正确（{kinds}）")
else:
    print(f"RESULT: FAIL — {len(found)}/{len(pts)} 枚解码成功，其余：{bad}")
