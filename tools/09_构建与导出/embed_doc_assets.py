# -*- coding: utf-8 -*-
"""
把 LOGO / 签名图以 base64 内嵌进单据 HTML，使单文件可直接打印、导出 PDF、发送而不丢图。

用法：
    python tools/09_构建与导出/embed_doc_assets.py <html_path> [--logo LOGO.png] [--sign SIGN.png] [--no-sign]

特性：
- 幂等：已内嵌的 data: URI 会被替换（图片换了就重跑一次即可）；
- 占位符 `__ATS_LOGO_B64__` / `__ATS_SIGN_B64__` 缺失时只告警不报错；
- `--no-sign` 用于出「无签名版」：移除签名 <img> 标签。
"""
import argparse
import base64
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_LOGO = ROOT / r"11_单据\_assets\ATS_logo.png"
DEFAULT_SIGN = ROOT / r"11_单据\_assets\ATS_signature.png"

IMG_TAG = re.compile(
    r'(<img\s+src=")(?:__ATS_(?:LOGO|SIGN)_B64__|data:image/[a-z]+;base64,[A-Za-z0-9+/=]+)(")',
    re.IGNORECASE,
)


def b64(path: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("html", help="目标 HTML 相对或绝对路径")
    ap.add_argument("--logo", default=str(DEFAULT_LOGO))
    ap.add_argument("--sign", default=str(DEFAULT_SIGN))
    ap.add_argument("--no-sign", action="store_true", help="移除签名图，出无签名版")
    args = ap.parse_args()

    html_path = Path(args.html)
    if not html_path.is_absolute():
        html_path = ROOT / html_path
    if not html_path.exists():
        print("ERROR: html not found:", html_path)
        return 1

    html = html_path.read_text(encoding="utf-8")

    if args.no_sign:
        html = re.sub(r'<span class="sign-img"><img[^>]*></span>\s*', "", html)

    logo_path = Path(args.logo)
    sign_path = Path(args.sign)

    n_logo = len(IMG_TAG.findall(html))
    if logo_path.exists():
        html = html.replace("__ATS_LOGO_B64__", b64(logo_path))
    else:
        print("WARN: logo not found:", logo_path)

    if sign_path.exists():
        html = html.replace("__ATS_SIGN_B64__", b64(sign_path))
    elif "__ATS_SIGN_B64__" in html:
        print("WARN: signature not found:", sign_path)

    # 已存在的 data: URI 按 alt 区分重新注入（图片更新后重跑生效）
    def repl(m: re.Match) -> str:
        tag_start = m.string.rfind("<img", 0, m.start())
        tag_end = m.string.find(">", m.end())
        tag = m.string[tag_start : tag_end + 1]
        if "Authorized Signature" in tag and sign_path.exists():
            return m.group(1) + b64(sign_path) + m.group(2)
        if logo_path.exists():
            return m.group(1) + b64(logo_path) + m.group(2)
        return m.group(0)

    html = IMG_TAG.sub(repl, html)
    html_path.write_text(html, encoding="utf-8")

    left = [k for k in ("__ATS_LOGO_B64__", "__ATS_SIGN_B64__") if k in html]
    print("embedded <img> tags:", n_logo)
    print("placeholders left:", left)
    print("html bytes:", len(html.encode("utf-8")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
