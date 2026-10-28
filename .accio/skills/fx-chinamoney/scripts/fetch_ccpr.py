#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
fetch_ccpr.py — 中国货币网（CFETS）人民币汇率中间价抓取
========================================================
权威源：中国货币网 https://www.chinamoney.com.cn （人民银行授权外汇交易中心发布）

输出口径（与 fx.js / effRate 一致）：
    quotes[CODE] = 1 单位外币折合多少人民币(CNY)
    USD 必为锚点（中间价本身即以 USD/CNY 报价）。

用法：
    python fetch_ccpr.py                 # 抓取最新一日中间价，输出 JSON 到 stdout
    python fetch_ccpr.py --pretty       # 美化输出
    python fetch_ccpr.py --date 2026-10-09
                                        # 抓指定日期（接口按日期区间查，单日即 start=end）
    python fetch_ccpr.py --start 2026-10-01 --end 2026-10-09
                                        # 抓区间，输出按日期分组的列表
    python fetch_ccpr.py --out fx.json  # 写文件（同时仍打印摘要）

注意：
    * 最新价走静态文件 ccpr.json，无需 cookie / 防爬 key。
    * 历史价走 POST 接口 CcprHisNew，需先访问一次 bkccpr 页面拿会话 cookie，
      本脚本已自动处理。
    * 仅作核算/参考口径，对外报价请以银行现汇价或公司核算口径为准。
"""
import argparse
import json
import ssl
import sys
import urllib.request
from http.cookiejar import CookieJar

HOST = "https://www.chinamoney.com.cn"
LATEST_URL = HOST + "/r/cms/www/chinamoney/data/fx/ccpr.json"
HISTORY_URL = HOST + "/ags/ms/cm-u-bk-ccpr/CcprHisNew"
REFERRER = HOST + "/chinese/bkccpr/"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) fx-chinamoney-skill"

# 中间价接口返回的 25 个货币对中，仅 100JPY 带 100 倍系数；其余均为 1 单位。
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE


def _opener():
    cj = CookieJar()
    return urllib.request.build_opener(
        urllib.request.HTTPCookieProcessor(cj),
        urllib.request.HTTPSHandler(context=ctx),
    )


def _get(op, url, headers=None, timeout=20):
    req = urllib.request.Request(url, headers=headers or {"User-Agent": UA})
    return op.open(req, timeout=timeout).read().decode("utf-8", "ignore")


def _post(op, url, data, headers=None, timeout=20):
    req = urllib.request.Request(
        url,
        data=data.encode("utf-8"),
        headers=headers or {"User-Agent": UA},
        method="POST",
    )
    return op.open(req, timeout=timeout).read().decode("utf-8", "ignore")


def _normalize_record(rec):
    """把一条中间价记录转成 {CODE: cny_per_unit}。仅返回单币种（按 foreignCName）。"""
    en = rec.get("vrtEName", "")          # 如 USD/CNY、100JPY/CNY、CNY/MOP
    code = rec.get("foreignCName", "")    # 如 USD、JPY、MOP
    price = rec.get("price")
    if not code or price in (None, ""):
        return {}
    try:
        p = float(price)
    except (TypeError, ValueError):
        return {}
    if p <= 0:
        return {}
    mult = 100.0 if en.startswith("100") else 1.0
    if en.endswith("/CNY"):
        # 1 单位外币 = p 人民币（JPY 已按 100 折算，故除以 mult）
        return {code: round(p / mult, 6)}
    if en.startswith("CNY/"):
        # p 个外币 = 1 人民币  =>  1 外币 = 1/p 人民币
        return {code: round(1.0 / p, 6)}
    return {}


def fetch_latest():
    """返回 (data_date, quotes)。"""
    op = _opener()
    raw = _get(op, LATEST_URL)
    d = json.loads(raw)
    data = d.get("data", {})
    data_date = data.get("lastDate", "")
    quotes = {}
    for rec in d.get("records", []):
        quotes.update(_normalize_record(rec))
    return data_date, quotes


def fetch_history(start, end, page_size=50):
    """按日期区间抓中间价，返回 [{date, quotes}, ...]（按日期倒序）。"""
    op = _opener()
    # 先拿会话 cookie（历史接口需要）
    _get(op, REFERRER)
    out = []
    page = 1
    while True:
        q = "startDate={}&endDate={}&currency=&pageNum={}&pageSize={}".format(
            start, end, page, page_size
        )
        h = {
            "User-Agent": UA,
            "Referer": REFERRER,
            "X-Requested-With": "XMLHttpRequest",
        }
        raw = _post(op, HISTORY_URL + "?" + q, "", headers=h)
        d = json.loads(raw)
        head = d.get("data", {}).get("head", [])
        records = d.get("records", [])
        for r in records:
            quotes = {}
            vals = r.get("values", [])
            for name, v in zip(head, vals):
                # head 形如 USD/CNY、100JPY/CNY、CNY/MOP。
                # code 取左侧（X/CNY）或右侧（CNY/X）货币，并去掉 100 前缀，
                # 使与最新价（foreignCName=JPY）保持一致。
                if name.endswith("/CNY"):
                    code = name.split("/")[0]
                    mult = 100.0 if name.startswith("100") else 1.0
                    if code.startswith("100"):
                        code = code[3:]
                    try:
                        quotes[code] = round(float(v) / mult, 6)
                    except (TypeError, ValueError):
                        pass
                elif name.startswith("CNY/"):
                    code = name.split("/")[1]
                    try:
                        quotes[code] = round(1.0 / float(v), 6)
                    except (TypeError, ValueError):
                        pass
            out.append({"date": r.get("date", ""), "quotes": quotes})
        total = d.get("data", {}).get("total", 0)
        if len(out) >= total or not records:
            break
        page += 1
    # 按日期升序
    out.sort(key=lambda x: x["date"])
    return out


def main():
    ap = argparse.ArgumentParser(description="中国货币网人民币汇率中间价抓取")
    ap.add_argument("--date", help="指定日期 YYYY-MM-DD（等价于 start=end）")
    ap.add_argument("--start", help="区间起 YYYY-MM-DD")
    ap.add_argument("--end", help="区间止 YYYY-MM-DD")
    ap.add_argument("--pretty", action="store_true", help="美化 JSON 输出")
    ap.add_argument("--out", help="同时写入该文件")
    args = ap.parse_args()

    if args.date:
        args.start = args.end = args.date

    try:
        if args.start and args.end:
            series = fetch_history(args.start, args.end)
            payload = {
                "source": "中国货币网 chinamoney.com.cn (CFETS)",
                "type": "central_parity_history",
                "start": args.start,
                "end": args.end,
                "series": series,
            }
        else:
            data_date, quotes = fetch_latest()
            payload = {
                "source": "中国货币网 chinamoney.com.cn (CFETS)",
                "type": "central_parity_latest",
                "dataDate": data_date,
                "quotes": quotes,
            }
    except Exception as e:
        sys.stderr.write("抓取失败: %s\n" % e)
        sys.exit(1)

    text = json.dumps(payload, ensure_ascii=False, indent=2 if args.pretty else None)
    print(text)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(text)
        sys.stderr.write("已写入 %s\n" % args.out)


if __name__ == "__main__":
    main()
