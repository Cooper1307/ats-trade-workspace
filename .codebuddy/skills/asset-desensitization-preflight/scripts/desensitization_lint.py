#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
desensitization_lint.py — 外发资产脱敏门禁自检（第三方痕迹 / 封底联系方式 / 图片 EXIF / 关系措辞）

用法：
    python desensitization_lint.py --path "10_对外交付/<folder>"
    python desensitization_lint.py --path "a.zip" --names "Gustavo,Esquivel,Sanchez"
    python desensitization_lint.py --path "dir" --json report.json

扫描范围：
    ① 图片 EXIF（Make/Model/Software/Artist/DateTimeOriginal/GPS）——拍摄设备与时间戳残留
    ② 文件名 / 目录名中的设备型号、日期戳、人名片段
    ③ 文本与 PDF 中的：海外人名、带上下文的电话、邮箱、真实网址、二维码/联系页引导
    ④ 关系措辞：代理 / 代工 / 原厂授权 / our agent / authorized manufacturer（无出处不得出现）

误报控制（2026-11-02 调优）：
    · 纯数字串不再当电话（CAD 坐标、料号、年份极多）；
    · 电话必须带上下文词（tel/phone/whatsapp/电话/手机…）且数字 7–15 位；
    · 技术命名空间（w3.org、xmlns、schemas、192.168.*、localhost）不判为对外网址；
    · .dxf / .svg 只查文件名与元数据，不扫正文（CAD 坐标噪声）。

退出码：0 通过；2 有 err 命中（不得外发）；3 参数错误

与 `supplier-anonymity-guard/scripts/anonymity_lint.py` 分工：
    那个扫「我方上游厂家身份是否泄露」；本脚本扫「外发件自身是否带着第三方痕迹与封底联系方式」。
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

TEXT_EXT = {".html", ".htm", ".md", ".txt", ".csv", ".json", ".xml"}
IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff", ".bmp"}
NAME_ONLY_EXT = {".dxf", ".svg", ".dwg", ".zip", ".7z", ".rar"}

IGNORE_DIRS = {".codebuddy", "_历史", "_preview", "_私有", "node_modules", ".git", "__pycache__"}

# 拍摄设备型号（照片水印典型痕迹）→ err
DEVICE_PATTERNS = [
    (r"\biphone\s*\d{0,2}\s*(pro|plus|max)?\b", "苹果设备水印"),
    (r"\bgalaxy\s*(s\s?\d{2}|z\s?fold|z\s?flip|a\s?\d{2})\b", "三星设备水印"),
    (r"\b(motorola\s*(edge|razr|g\s?\d+)|pixel\s*\d|redmi\s*\d{1,2}|huawei\s*p?\d{2}|xiaomi\s*\d{2})\b", "手机型号水印"),
    (r"\b(dslr|sony\s*a\d{2,3}|canon\s*eos|nikon\s*d\d{3,4})\b", "相机机型水印"),
]

# 日期时间戳水印 → err
TIMESTAMP_PATTERNS = [
    (r"\b\d{1,2}\s+(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+\d{4},?\s*\d{1,2}[:.]\d{2}\s*(p\.?\s?m\.?|am|pm)?", "日期时间戳水印"),
    (r"\b(20\d{2})[-/](\d{1,2})[-/](\d{1,2})[, ]+\d{1,2}[:：]\d{2}\s*(p\.?\s?m\.?|am|pm)?", "日期时间戳水印"),
]

# 电话：必须带上下文词 + 7–15 位数字 → err
PHONE_CONTEXT = re.compile(
    r"(tel|tel[eé]fono|phone|mobile|whatsapp|wechat|微信|电话|手机|传真|fax)[^\n]{0,26}", re.I)
DIGIT_RUN = re.compile(r"\d[\d\s\-().]{6,16}\d")

# 邮箱 → err
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]{2,}")

# 网址（排除技术命名空间）→ warn
URL = re.compile(r"https?://[^\s\"'<>)]{4,}", re.I)
URL_NAMESPACE = ("w3.org", "xmlns", "schemas.", "192.168.", "127.0.0.1", "localhost",
                 "example.com", "purl.org", "creativecommons", "ns.adobe", "doi.org")

# 二维码 / 联系页引导 → warn（多为 ATS 自有名片二维码，需人工确认非第三方）
CONTACT_CTA = re.compile(r"(扫码|扫一扫|微信|二维码|scan\s+the\s+qr|whatsapp\s+us|telegram|contact\s+us\s*:|add\s+us\s+on)", re.I)

# 关系措辞（无一手出处不得出现在对外件）→ warn（内部文档常出现）
RELATION_TERMS = ["代理", "代工", "原厂授权", "授权代理", "our agent", "our agency",
                  "authorized manufacturer", "authorized agent", "manufactured by"]

# ATS 自有对外联系方式白名单（工作区口径：对外只留 Cooper 号 + 邮箱；见 memory/project_contact_cooper.md）
ALLOW_EMAILS = {"cooper.c@atstrading.cn"}
ALLOW_PHONE_DIGITS = {"8615282651307", "15282651307"}
ALLOW_URL_SUBSTR = ("atstrading.cn", "atsglobalparts.com")


def iter_files(root: Path):
    if root.is_file():
        yield root
        return
    for dirpath, dirnames, filenames in os.walk(str(root)):
        dirnames[:] = [d for d in dirnames if d not in IGNORE_DIRS]
        for fn in sorted(filenames):
            if fn.startswith("~$") or fn.startswith("."):
                continue
            yield Path(dirpath) / fn


def read_text(p: Path) -> str:
    for enc in ("utf-8-sig", "utf-8", "gbk", "latin-1"):
        try:
            return p.read_text(encoding=enc)
        except (UnicodeDecodeError, OSError):
            continue
    return ""


def is_binary(p: Path) -> bool:
    try:
        with open(str(p), "rb") as f:
            return b"\x00" in f.read(2048)
    except OSError:
        return True


def scan_text(txt: str, where: str, names, report):
    low = txt.lower()
    for pat, label in DEVICE_PATTERNS + TIMESTAMP_PATTERNS:
        m = re.search(pat, txt, re.I)
        if m:
            report.append((where, label, m.group(0)[:40], "err"))
    for m in EMAIL.finditer(txt):
        if m.group(0).lower() not in ALLOW_EMAILS:
            report.append((where, "邮箱", m.group(0)[:50], "err"))
    for m in PHONE_CONTEXT.finditer(txt):
        for d in DIGIT_RUN.finditer(m.group(0)):
            digits = re.sub(r"\D", "", d.group(0))
            if 7 <= len(digits) <= 15:
                # ATS 自有号允许匹配（PDF 抽取常把号码折行，故做双向包含）
                if not any(ok == digits or digits in ok or ok in digits for ok in ALLOW_PHONE_DIGITS):
                    report.append((where, "电话（带上下文）", d.group(0).strip()[:40], "err"))
                break
    for m in CONTACT_CTA.finditer(txt):
        report.append((where, "联系引导/二维码（确认是否 ATS 自有）", m.group(0)[:30], "warn"))
    for m in URL.finditer(txt):
        u = m.group(0)
        low_u = u.lower()
        if any(ns in low_u for ns in URL_NAMESPACE):
            continue
        if any(ok in low_u for ok in ALLOW_URL_SUBSTR):
            continue
        report.append((where, "网址（需确认是否封底残留）", u[:60], "warn"))
    for t in RELATION_TERMS:
        if t.lower() in low:
            report.append((where, "关系措辞（无出处不得对外）", t, "warn"))
    for n in names:
        if n and n.lower() in low:
            report.append((where, "海外人名/公司名", n, "err"))


def scan_image_exif(p: Path, report):
    try:
        from PIL import Image
        from PIL.ExifTags import TAGS
    except ImportError:
        report.append((str(p), "EXIF", "缺少 Pillow，未扫描", "warn"))
        return
    try:
        with Image.open(str(p)) as im:
            exif = im.getexif()
    except Exception as e:
        report.append((str(p), "EXIF 读取失败", str(e)[:50], "warn"))
        return
    if not exif:
        return
    watch = {"Make", "Model", "Software", "Artist", "Copyright", "DateTimeOriginal",
             "DateTime", "ImageDescription", "UserComment", "HostComputer"}
    for tag, val in exif.items():
        name = TAGS.get(tag, str(tag))
        if name in watch:
            s = str(val).strip()
            if s and s.lower() not in ("none", "null"):
                level = "err" if name in ("Make", "Model", "Artist", "DateTimeOriginal", "DateTime") else "warn"
                report.append((str(p), "EXIF " + name, s[:50], level))
    try:
        gps = exif.get_ifd(0x8825)
        if gps:
            report.append((str(p), "EXIF GPS", "含定位信息", "err"))
    except Exception:
        pass


def scan_pdf(p: Path, names, report):
    try:
        import fitz
    except ImportError:
        report.append((str(p), "PDF", "缺少 PyMuPDF，未扫描", "warn"))
        return
    try:
        d = fitz.open(str(p))
    except Exception as e:
        report.append((str(p), "PDF 打开失败", str(e)[:50], "warn"))
        return
    meta = d.metadata or {}
    for k in ("title", "author", "subject", "keywords"):
        v = str(meta.get(k) or "").strip()
        if v:
            report.append((str(p), "PDF 元数据 " + k, v[:50], "warn"))
    for i in range(d.page_count):
        txt = d[i].get_text()
        if txt.strip():
            scan_text(txt, "PDF p%d" % (i + 1), names, report)
    d.close()


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--path", required=True)
    ap.add_argument("--names", default="", help="逗号分隔的海外人名/公司名片段")
    ap.add_argument("--json", default="", help="把结果写成 JSON 文件")
    a = ap.parse_args()

    root = Path(a.path)
    if not root.exists():
        print("路径不存在: %s" % root, file=sys.stderr)
        return 3
    names = [n.strip() for n in a.names.split(",") if n.strip()]

    report = []
    checked = 0
    for p in iter_files(root):
        # 本技能自身目录按设计包含设备型号/姓名等示例文本，跳过自指误报
        if "asset-desensitization-preflight" in str(p):
            continue
        checked += 1
        name_low = str(p).lower()
        for pat, label in DEVICE_PATTERNS + TIMESTAMP_PATTERNS:
            m = re.search(pat, name_low, re.I)
            if m:
                report.append((str(p), "文件名 " + label, m.group(0)[:40], "err"))
        for n in names:
            if n.lower() in name_low:
                report.append((str(p), "文件名 海外人名", n, "err"))

        ext = p.suffix.lower()
        if ext in IMAGE_EXT:
            scan_image_exif(p, report)
        elif ext == ".pdf":
            scan_pdf(p, names, report)
        elif ext in NAME_ONLY_EXT:
            pass                                    # 只查文件名与元数据，不扫正文
        elif ext in TEXT_EXT and not is_binary(p):
            scan_text(read_text(p), "正文", names, report)

    errs = [r for r in report if r[3] == "err"]
    warns = [r for r in report if r[3] != "err"]
    result = {"checked": checked, "pass": not errs, "err": len(errs), "warn": len(warns),
              "hits": [{"file": r[0], "where": r[1], "value": r[2], "level": r[3]} for r in report]}
    if a.json:
        Path(a.json).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    print("扫描文件数: %d" % checked)
    if not errs:
        print("PASS — 无 err 级命中（warn %d 项待人工确认）。" % len(warns))
        for path, where, term, level in warns:
            print("  [!] %s | %s | %s" % (where, term, path))
        print("提示：压在画面上的姓名与时间戳水印需人工目检，脚本只查元数据与文本层。")
        return 0

    print("=== err %d 项（warn %d 项），不得外发 ===" % (len(errs), len(warns)))
    for path, where, term, level in report:
        print("  [%s] %s | %s | %s" % ("X" if level == "err" else "!", where, term, path))
    print("\n处理：A 级切封底联系方式与二维码 / B 级抹水印与元数据 / C 级冠名 ATS；"
          "对内转买家图先裁姓名·设备·时间戳。详见 SKILL.md §3–§4。")
    return 2


if __name__ == "__main__":
    sys.exit(main())
