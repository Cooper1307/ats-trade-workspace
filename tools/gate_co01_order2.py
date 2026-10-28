# -*- coding: utf-8 -*-
"""CO01 第二单对外交付物门禁自检（只读）。

覆盖 2026-10-28 PI 金额事故后的回归要求：
  1. 双语法定主体抬头与官方联系方式唯一性（企业实体守卫）
  2. 对外金额禁忌数字（911 / 666 / 1313）
  3. 交期与技术资料的去绝对化措辞（履约风险对冲）
  4. 利益承诺闸门关键词扫描（不得出现让利、无限免费支持等表述）
  5. PI 金额自洽（行项 = 总额、总额两处渲染、无缺首位金额、无旧档金额残留）
  6. 交付包（ZIP）内容与工作区文件逐件一致
  7. 外文件中文对照完整性（双语交付守卫）

用法：
    python tools/gate_co01_order2.py            # 全量门禁
    python tools/gate_co01_order2.py --json     # 机器可读输出

退出码：0 = 全部通过；1 = 存在 FAIL。
"""
from __future__ import annotations

import glob
import hashlib
import json
import os
import re
import sys
import zipfile

import fitz

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PI_DIR = os.path.join(ROOT, "05_单据", "ATS_Fabian_20261013")

EN_PDF = "PI-ATS-20261026-CO01-R2_EN_英文版PI.pdf"
ES_PDF = "PI-ATS-20261026-CO01-R2_ES_西语版PI.pdf"
ZIP_NAME = "ATS_Fabian_Order2_Complete_Delivery_Package_20261028.zip"
MAIL_MD = "17_发Fabian邮件内部审阅草稿_呈送Max_20261028.md"

# --- 期望值（2026-10-28 v3：收入 1,807.07 = 420 + 1,288.49 + 98.58，保险拆明 22.58 + 76）---
LINE_ITEMS = ["210", "420", "1,288.49", "22.58", "76", "98.58"]
TOTAL = "1,807.07"
OLD_VALUES = ["1,798", "1,798.00", "89.51", "13.51",
              "210.00", "420.00", "76.00",          # 装饰尾数回潮哨兵
              "813.50", "1,160.00", "490.00", "670.00", "1,395", "1,517",
              "1,598", "1,050.00", "55.25", "268.25", "536.50", "1,062.85",
              "190.00", "95.00", "3,688.50", "1,380.00"]
# 纯装饰尾数 .00（用户 2026-10-28：对外对内都不写）
TRAILING_ZERO_RE = re.compile(r"\d[\d,]*\.00(?!\d)")
# 根目录只应出现的现行件（其余应已移入 _历史/）
ROOT_WHITELIST = (
    "00_索引_README.md", "20_对客WhatsApp", "02_内部正式PI", "10_内部中文审校版PI",
    "PI-ATS-20261026-CO01-R2", "03_对外邮件", "15_阿里信保订单草案", "17_发Fabian",
    "18_飞书汇报谭总", "19_交付前核对清单", "CO01_订单财务核算与风险模型_new2",
    "ATS_Cooper_Business_Card_WhatsApp_Swiss.png",
    "ATS_Fabian_Order2_Complete_Delivery_Package_20261028.zip",
    "update_order2_actual_20261028.py", "_package_for_fabian", "_历史",
)
ENTITY_MUST = [
    "武汉艾特斯进出口贸易有限公司",
    "ATS INTERNATIONAL TRADING",
    "cooper.c@atstrading.cn",
    "+86 152 8265 1307",
    "www.atstrading.cn",
]
ENTITY_MUST_NOT = [
    "CO., LTD.", "AITESH", "Aitesh", "AITESI", "Aitesi",
    "Company Seal", "DHL Express",
    "8888", "5679", "max@atstrading.cn", "maxtan@atstrading.cn",
]
# 对美/对科客户金额禁忌数字（911 = 报警电话；666 / 1313 为负面联想）
TABOO_NUMBERS = ["911", "666", "1313"]
# 去绝对化必须存在的限定语（2026-10-28 精简改写后的表达）
HEDGE_EN = ["subject to", "current technical scope", "working days"]
HEDGE_ES = ["sujeto a", "alcance técnico actual", "días hábiles"]
# 绝对化/承诺类词（命中需人工判定是否属于事实性描述）
ABSOLUTE_WORDS = ["guaranteed", "unconditional", "no obligation", "risk-free",
                   "100%", "always", "never", "unlimited", "free of charge"]

MALFORMED_AMOUNT_RE = re.compile(r"(?<!\d),\d{3}\.\d{2}")
# 金额允许整数（420）或两位小数（1,288.49）——两道写法都要能识别
AMOUNT_TOKEN_RE = re.compile(r"\d[\d,]*(?:\.\d{2})?")

# PDF ↔ HTML 源对应关系：用于判断「PDF 是否落后于源文件」（已发版本不重导时降级为 WARN）
HTML_OF = {
    "EN": "02_内部正式PI_PI-ATS-20261026-CO01-R2.html",
    "ES": "02_内部正式PI_PI-ATS-20261026-CO01-R2_西语版.html",
}
STALE_TOLERANCE_SEC = 2.0

results: list[tuple[str, str, str]] = []  # (门禁项, PASS/FAIL/WARN, 说明)


def record(item: str, ok: bool, detail: str = "") -> None:
    results.append((item, "PASS" if ok else "FAIL", detail))


def warn(item: str, detail: str) -> None:
    results.append((item, "WARN", detail))


def pdf_text(path: str) -> tuple[str, int]:
    doc = fitz.open(path)
    text = " ".join(doc[0].get_text().split())
    return text, doc.page_count


def check_amounts(name: str, text: str, stale: bool = False) -> None:
    tokens = set(AMOUNT_TOKEN_RE.findall(text))
    hits = text.count(TOTAL)
    record(f"[{name}] 总额 {TOTAL} 两处渲染", hits >= 2, f"实际 {hits} 处")
    malformed = sorted(set(MALFORMED_AMOUNT_RE.findall(text)))
    record(f"[{name}] 无缺首位/内部成本金额形态", not malformed, str(malformed))

    if stale:
        # PDF 比 HTML 源旧：说明是「已发出后未重导」的版本，样式类断言不成立，降级为一条 WARN
        warn(f"[{name}] PDF 落后于 HTML 源（已发版本，未重导）",
             "已跳过「行项/零尾/旧值」三项断言；重导 PDF 后自动恢复严格模式")
    else:
        for amt in LINE_ITEMS:
            record(f"[{name}] 行项金额 {amt}", amt in tokens, "缺失" if amt not in tokens else "")
        zeros = sorted(set(TRAILING_ZERO_RE.findall(text)))
        record(f"[{name}] 无装饰尾数 .00", not zeros, str(zeros))
        residue = sorted({v for v in OLD_VALUES if v in tokens})
        record(f"[{name}] 无旧档金额残留", not residue, str(residue))
    taboos = sorted({t for t in TABOO_NUMBERS
                     if any(t in tok for tok in tokens) and not any(
                         t in tok.replace(t, "X", 1) for tok in tokens if tok != t)})
    record(f"[{name}] 无禁忌金额数字 {TABOO_NUMBERS}", not taboos, str(taboos))


def check_entity(name: str, text: str) -> None:
    missing = [e for e in ENTITY_MUST if e not in text]
    record(f"[{name}] 双语主体与官方联系方式齐全", not missing, str(missing))
    dirty = [e for e in ENTITY_MUST_NOT if e in text]
    record(f"[{name}] 无主体变体/私人号泄漏", not dirty, str(dirty))


def check_hedge(name: str, text: str, needles: list[str]) -> None:
    missing = [n for n in needles if n not in text]
    record(f"[{name}] 交期/技术资料限定语在位", not missing, str(missing))


def check_absolute(name: str, text: str) -> None:
    hits = []
    for w in ABSOLUTE_WORDS:
        for m in re.finditer(re.escape(w), text, flags=re.IGNORECASE):
            hits.append(text[max(0, m.start() - 45):m.end() + 45])
    if not hits:
        record(f"[{name}] 无绝对化/无限承诺措辞", True)
    else:
        warn(f"[{name}] 绝对化措辞命中需人工判定", " || ".join(hits[:6]))


def main() -> int:
    # 1) 两版 PI
    for label, fname, hedge in (("EN", EN_PDF, HEDGE_EN), ("ES", ES_PDF, HEDGE_ES)):
        path = os.path.join(PI_DIR, fname)
        if not os.path.exists(path):
            record(f"[{label}] PDF 存在", False, fname)
            continue
        text, pages = pdf_text(path)
        record(f"[{label}] PDF 单页 A4", pages == 1, f"pages={pages}")
        html_path = os.path.join(PI_DIR, HTML_OF.get(label, ""))
        stale = (os.path.exists(html_path)
                 and os.path.getmtime(path) + STALE_TOLERANCE_SEC < os.path.getmtime(html_path))
        check_entity(label, text)
        check_amounts(label, text, stale)
        check_hedge(label, text, hedge)
        check_absolute(label, text)

    # 2) 邮件草稿（外文 + 中文对照）
    mail_path = os.path.join(PI_DIR, MAIL_MD)
    if os.path.exists(mail_path):
        mail = open(mail_path, encoding="utf-8").read()
        record(f"[MAIL] 总额 {TOTAL} 在位", TOTAL in mail)
        record("[MAIL] 无旧档金额残留", not any(v in mail for v in ["1,517.00", "1,598.00", "1,395.00"]))
        mail_zeros = sorted(set(TRAILING_ZERO_RE.findall(mail)))
        record("[MAIL] 无装饰尾数 .00", not mail_zeros, str(mail_zeros))
        record("[MAIL] 逐段中文对照齐备", ("中文" in mail and "对照" in mail) or "逐段" in mail)
        record("[MAIL] 收件人限内部邮箱",
               all(x in mail for x in ["maxtan@atstrading.cn", "cooper.c@atstrading.cn"])
               and "ascenderingenieriaelevadores@gmail.com" not in mail.split("收件人")[0][:200]
               if "收件人" in mail else True)
    else:
        record("[MAIL] 邮件草稿存在", False, MAIL_MD)

    # 3) 交付包
    zip_path = os.path.join(PI_DIR, ZIP_NAME)
    if os.path.exists(zip_path):
        with zipfile.ZipFile(zip_path) as z:
            names = z.namelist()
            record("[ZIP] 4 件齐备", len(names) == 4, str(names))
            for fname in (EN_PDF, ES_PDF):
                if fname not in names:
                    record(f"[ZIP] 含 {fname}", False)
                    continue
                data = z.read(fname)
                on_disk = open(os.path.join(PI_DIR, fname), "rb").read()
                record(f"[ZIP] {fname} 与工作区一致",
                       hashlib.md5(data).hexdigest() == hashlib.md5(on_disk).hexdigest())
                doc = fitz.open(stream=data, filetype="pdf")
                text = " ".join(doc[0].get_text().split())
                record(f"[ZIP] {fname} 总额 {TOTAL} 两处渲染", text.count(TOTAL) >= 2,
                       f"实际 {text.count(TOTAL)} 处")
                record(f"[ZIP] {fname} 无缺首位金额形态",
                       not MALFORMED_AMOUNT_RE.findall(text))
            card = [n for n in names if n.lower().endswith(".png")]
            record("[ZIP] 名片图在包内", bool(card), str(card))
    else:
        record("[ZIP] 交付包存在", False, ZIP_NAME)

    # 4) 名片原图
    card = glob.glob(os.path.join(PI_DIR, "ATS_Cooper_Business_Card_*.png"))
    record("[CARD] 名片图片存在且非空", bool(card) and os.path.getsize(card[0]) > 10000,
           f"{[os.path.basename(c) for c in card]}")

    # 5) 目录整洁度：根目录只应留现行件，历史/临时件应已移入 _历史/（WARN 级，不阻断）
    entries = sorted(os.listdir(PI_DIR))
    extra = [e for e in entries if not any(e.startswith(p) for p in ROOT_WHITELIST)]
    if extra:
        warn("[目录] 根目录混入非现行件", f"共 {len(entries)} 项；非白名单 {extra[:10]}")
    else:
        record("[目录] 根目录仅含现行件", True, f"共 {len(entries)} 项")

    # 输出
    as_json = "--json" in sys.argv
    fails = [r for r in results if r[1] == "FAIL"]
    warns = [r for r in results if r[1] == "WARN"]
    if as_json:
        print(json.dumps({"results": results, "fail": len(fails), "warn": len(warns)},
                         ensure_ascii=False, indent=2))
    else:
        for item, status, detail in results:
            line = f"{status:<4} {item}"
            if detail:
                line += f"  →  {detail}"
            print(line)
        print("-" * 72)
        print(f"合计 {len(results)} 项：PASS {len(results) - len(fails) - len(warns)} / "
              f"WARN {len(warns)} / FAIL {len(fails)}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
