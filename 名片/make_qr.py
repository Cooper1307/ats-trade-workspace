"""生成名片用的二维码（本地离线生成，不经第三方接口）。
- 品牌深蓝模块 #132442、透明底（便于落在浅灰信息栏上）
- 纠错等级 H：中心要压平台标识，需要约 30% 冗余
- border=1：静区只留 1 模块，其余由名片浅色背景充当，符号本体更大更好扫

输出：名片/qr_whatsapp.png、名片/qr_wechat.png
用法：python make_qr.py
"""
import os
import numpy as np
import qrcode
from qrcode.constants import ERROR_CORRECT_H
from PIL import Image

OUT_DIR = r"D:\MyData\projects\01-活跃项目\07_外贸业务\名片"
COLOR = "#132442"

TARGETS = {
    # 名称: 二维码内容
    "whatsapp": "https://wa.me/8615282651307",
    # 微信个人名片链接（从用户提供的官方名片二维码解码得到，逐字一致）
    "wechat": "https://u.wechat.com/MNAXjaP9CoNNIY9_gO5Tmv4?s=2",
}


def build(url: str) -> Image.Image:
    qr = qrcode.QRCode(error_correction=ERROR_CORRECT_H, box_size=12, border=1)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color=COLOR, back_color="white").convert("RGBA")

    a = np.asarray(img).copy()
    white = (a[..., 0] > 244) & (a[..., 1] > 244) & (a[..., 2] > 244)
    a[..., 3] = np.where(white, 0, 255)      # 白底转透明
    return Image.fromarray(a, "RGBA")


for name, url in TARGETS.items():
    path = os.path.join(OUT_DIR, f"qr_{name}.png")
    img = build(url)
    img.save(path, "PNG")
    print(f"saved: {path}  {img.size}  <- {url}")
