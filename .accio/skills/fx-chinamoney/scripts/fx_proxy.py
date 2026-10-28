#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
fx_proxy.py — 中国货币网汇率本地代理（解决纯前端 CORS 跨域）
============================================================
纯前端工作台（07_工作台/index.html）的 fetch 直连 www.chinamoney.com.cn
会被浏览器 CORS 拦截。本脚本在本机起一个 HTTP 服务做反向代理，并放行跨域，
前端只需请求 http://127.0.0.1:PORT/fx/latest 即可。

端点：
    GET /fx/latest                -> {source, type, dataDate, quotes{CODE: cny_per_unit}}
    GET /fx/history?start=&end=   -> {source, type, start, end, series:[{date, quotes}]}

用法：
    python fx_proxy.py                 # 默认 127.0.0.1:8787
    python fx_proxy.py --port 9000
    python fx_proxy.py --host 0.0.0.0  # 同局域网其他设备也可访问（注意安全）

退出：Ctrl+C

前端接入（fx.js 改写示意）：
    const j = await fetchJSON('http://127.0.0.1:8787/fx/latest', 12000);
    const quotes = j.quotes;            // 已是 {USD:6.733, EUR:7.5323, ...}
    S.rates = {quotes, src:'中国货币网', updated:nowStamp(), offline:false, dataDate:j.dataDate, failInfo:''};
"""
import argparse
import json
import ssl
import urllib.request
from http.cookiejar import CookieJar
from http.server import BaseHTTPRequestHandler, HTTPServer

HOST = "https://www.chinamoney.com.cn"
LATEST_URL = HOST + "/r/cms/www/chinamoney/data/fx/ccpr.json"
HISTORY_URL = HOST + "/ags/ms/cm-u-bk-ccpr/CcprHisNew"
REFERRER = HOST + "/chinese/bkccpr/"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) fx-chinamoney-proxy"

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE


def _opener():
    cj = CookieJar()
    return urllib.request.build_opener(
        urllib.request.HTTPCookieProcessor(cj),
        urllib.request.HTTPSHandler(context=ctx),
    )


_OPENER = None


def get_opener():
    global _OPENER
    if _OPENER is None:
        _OPENER = _opener()
    return _OPENER


def _norm_record(rec):
    en = rec.get("vrtEName", "")
    code = rec.get("foreignCName", "")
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
        return {code: round(p / mult, 6)}
    if en.startswith("CNY/"):
        return {code: round(1.0 / p, 6)}
    return {}


def get_latest(op):
    raw = op.open(urllib.request.Request(LATEST_URL, headers={"User-Agent": UA}), timeout=20).read()
    d = json.loads(raw.decode("utf-8", "ignore"))
    quotes = {}
    for rec in d.get("records", []):
        quotes.update(_norm_record(rec))
    return {
        "source": "中国货币网 chinamoney.com.cn (CFETS)",
        "type": "central_parity_latest",
        "dataDate": d.get("data", {}).get("lastDate", ""),
        "quotes": quotes,
    }


def get_history(op, start, end, page_size=50):
    op.open(urllib.request.Request(REFERRER, headers={"User-Agent": UA}), timeout=20)
    series = []
    page = 1
    while True:
        q = "startDate={}&endDate={}&currency=&pageNum={}&pageSize={}".format(
            start, end, page, page_size
        )
        h = {"User-Agent": UA, "Referer": REFERRER, "X-Requested-With": "XMLHttpRequest"}
        req = urllib.request.Request(HISTORY_URL + "?" + q, data=b"", headers=h, method="POST")
        d = json.loads(op.open(req, timeout=20).read().decode("utf-8", "ignore"))
        head = d.get("data", {}).get("head", [])
        records = d.get("records", [])
        for r in records:
            quotes = {}
            for name, v in zip(head, r.get("values", [])):
                try:
                    if name.endswith("/CNY"):
                        code = name.split("/")[0]
                        mult = 100.0 if name.startswith("100") else 1.0
                        if code.startswith("100"):
                            code = code[3:]
                        quotes[code] = round(float(v) / mult, 6)
                    elif name.startswith("CNY/"):
                        quotes[name.split("/")[1]] = round(1.0 / float(v), 6)
                except (TypeError, ValueError):
                    pass
            series.append({"date": r.get("date", ""), "quotes": quotes})
        total = d.get("data", {}).get("total", 0)
        if len(series) >= total or not records:
            break
        page += 1
    series.sort(key=lambda x: x["date"])
    return {
        "source": "中国货币网 chinamoney.com.cn (CFETS)",
        "type": "central_parity_history",
        "start": start,
        "end": end,
        "series": series,
    }


class Handler(BaseHTTPRequestHandler):
    def _send(self, obj, status=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?")[0]
        try:
            if path == "/fx/latest" or path == "/fx/latest/":
                self._send(get_latest(get_opener()))
            elif path == "/fx/history" or path == "/fx/history/":
                from urllib.parse import urlparse, parse_qs

                qs = parse_qs(urlparse(self.path).query)
                start = (qs.get("start") or [""])[0]
                end = (qs.get("end") or [""])[0]
                if not start or not end:
                    self._send({"error": "需要 start 与 end 参数，如 ?start=2026-10-01&end=2026-10-09"}, 400)
                    return
                self._send(get_history(get_opener(), start, end))
            elif path in ("/", "/health"):
                self._send({"ok": True, "service": "fx-chinamoney-proxy"})
            else:
                self._send({"error": "unknown endpoint"}, 404)
        except Exception as e:
            self._send({"error": str(e)}, 502)

    def log_message(self, fmt, *args):
        pass  # 静默


def main():
    ap = argparse.ArgumentParser(description="中国货币网汇率本地 CORS 代理")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8787)
    args = ap.parse_args()
    srv = HTTPServer((args.host, args.port), Handler)
    print("fx-chinamoney 代理已启动: http://%s:%d/fx/latest" % (args.host, args.port))
    print("按 Ctrl+C 停止。")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\n已停止。")
        srv.shutdown()


if __name__ == "__main__":
    main()
