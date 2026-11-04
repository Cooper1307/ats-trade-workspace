# -*- coding: utf-8 -*-
"""
从已定稿的 PI HTML 生成「待签署版」：移除签名图，签字栏保留等高留白供手签/盖章。

用途：签名授权尚未取得时，先用这一版发客户；授权到手后仍用主版（带签名）。
留白高度与右侧买方签字区一致（.sign-img 与 .sign-space 同为 38px / 打印态 30px），左右对称。

用法：
    python tools/09_构建与导出/make_unsigned_pi.py [src_html] [dst_html]
"""
import re
import sys
from pathlib import Path

ROOT = Path(r"D:\MyData\projects\01-活跃项目\07_外贸业务")
SRC = ROOT / "11_单据" / "Ascender" / "01_形式发票PI" / "未加价版_切勿发送" / "首版样板_251.50_无踏板" / "PI-ATS-20261005-CO01_Ascender_Ingenieria.html"
DST = ROOT / "11_单据" / "Ascender" / "01_形式发票PI" / "未加价版_切勿发送" / "首版样板_未签署对照版" / "PI-ATS-20261005-CO01_Ascender_Ingenieria_unsigned.html"

SIGN_IMG_RE = re.compile(r'<div class="sign-img"><img src="[^"]*" alt="Authorized Signature"></div>')


def main() -> None:
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else SRC
    dst = Path(sys.argv[2]) if len(sys.argv) > 2 else DST
    html = src.read_text(encoding="utf-8")
    html, n = SIGN_IMG_RE.subn('<div class="sign-img"></div>', html)
    if n == 0:
        print("WARN: signature img not found (already unsigned?)")
    dst.write_text(html, encoding="utf-8")
    print(f"signature block cleared: {n}, saved: {dst} ({len(html.encode('utf-8'))} bytes)")


if __name__ == "__main__":
    main()
