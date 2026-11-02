import json, os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

BASE = r"D:/MyData/projects/01-活跃项目/07_外贸业务"
QR = os.path.join(BASE, ".workctl_tmp/local-data/query-results")

FILES = {
    "product": "521e444b-ec96-4923-bcb6-3670deaadc56.json",
    "overview": "b4e61f68-edd6-4004-9e19-9c477b4710c7.json",
    "channels": "05a9bb2c-f563-4864-9021-3e8e04bfa4c6.json",
    "buyers": "c56b9024-3f09-4914-aa12-7ecfe836b22f.json",
    "mix": "28fd25b1-a3cb-4945-9d11-74730ae2687a.json",
}


def load(key):
    with open(os.path.join(QR, FILES[key]), encoding="utf-8") as f:
        d = json.load(f)
    return d["columns"], d["rows"]


def num(v):
    return v if isinstance(v, (int, float)) and v == v else 0


HDR_FILL = PatternFill("solid", fgColor="1F3866")
HDR_FONT = Font(color="FFFFFF", bold=True, size=10)
TITLE_FONT = Font(bold=True, size=12, color="1F3866")
THIN = Border(*[Side(style="thin", color="D9D9D9")] * 4)


def add_sheet(wb, name, columns, rows, headers=None, widths=None, note=None):
    ws = wb.create_sheet(name)
    r = 1
    if note:
        ws.cell(1, 1, note).font = Font(italic=True, size=9, color="A6262D")
        r = 3
    for i, c in enumerate(columns, 1):
        cell = ws.cell(r, i, (headers or {}).get(c, c) if headers else c)
        cell.fill, cell.font, cell.border = HDR_FILL, HDR_FONT, THIN
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    for row in rows:
        r += 1
        for i, c in enumerate(columns, 1):
            v = row.get(c)
            cell = ws.cell(r, i, v)
            cell.border = THIN
            if isinstance(v, float):
                cell.number_format = "#,##0.0000" if abs(v) < 1 else "#,##0.00"
            elif isinstance(v, int):
                cell.number_format = "#,##0"
    for i, c in enumerate(columns, 1):
        ws.column_dimensions[ws.cell(r if r > 1 else 1, i).column_letter].width = (
            (widths or {}).get(c, 16)
        )
    ws.freeze_panes = ws.cell((3 if note else 1) + 1, 1)
    return ws


wb = Workbook()
wb.remove(wb.active)

# ---------- 00 monthly summary recomputed from daily rows ----------
ov_cols, ov_rows = load("overview")
buckets = {"2026-09": [], "2026-10": []}
for r in ov_rows:
    m = r["metric_date"][:7]
    if m in buckets:
        buckets[m].append(r)

ADDITIVE = [
    "exposures", "total_clicks", "search_exposures", "search_clicks",
    "campaign_impressions", "campaign_clicks", "p4p_impressions", "p4p_clicks",
    "qzt_impressions", "qzt_clicks", "page_views", "inquiries", "business_leads",
    "orders", "created_orders", "successful_orders", "gmv_usd",
]
DAILY_UNIQUE = ["visitors", "inquiry_buyers", "tm_inquiry_buyers", "successful_buyers"]
RIVAL_DAILY = [
    "exposures_rival_avg", "exposures_rival_good", "visitors_rival_avg", "visitors_rival_good",
    "inquiries_rival_avg", "inquiries_rival_good", "business_leads_rival_avg",
    "business_leads_rival_good", "search_click_rate_rival_avg", "gmv_usd_rival_avg",
    "total_clicks_rival_avg", "page_views_rival_avg",
]

sums, avgs = {}, {}
for m, rs in buckets.items():
    sums[m] = {k: round(sum(num(r.get(k)) for r in rs), 2) for k in ADDITIVE}
    sums[m]["_days"] = len(rs)
    for k in DAILY_UNIQUE:
        sums[m][k] = round(sum(num(r.get(k)) for r in rs), 0)
    avgs[m] = {k: round(sum(num(r.get(k)) for r in rs) / max(len(rs), 1), 2) for k in RIVAL_DAILY}

LABEL = {
    "exposures": "曝光次数", "total_clicks": "总点击次数", "search_exposures": "搜索曝光",
    "search_clicks": "搜索点击", "campaign_impressions": "营销活动曝光",
    "campaign_clicks": "营销活动点击", "p4p_impressions": "P4P曝光", "p4p_clicks": "P4P点击",
    "qzt_impressions": "全站推广曝光", "qzt_clicks": "全站推广点击", "page_views": "浏览量PV",
    "inquiries": "询盘个数", "business_leads": "商机量", "orders": "信保订单数",
    "created_orders": "创建订单数", "successful_orders": "成功订单数", "gmv_usd": "信保交易额USD",
    "visitors": "访客数(日累加*)", "inquiry_buyers": "询盘人数(日累加*)",
    "tm_inquiry_buyers": "TM咨询人数(日累加*)", "successful_buyers": "成交买家数(日累加*)",
}
RIVAL_LABEL = {
    "exposures_rival_avg": "曝光-同行平均", "exposures_rival_good": "曝光-同行优秀",
    "visitors_rival_avg": "访客-同行平均", "visitors_rival_good": "访客-同行优秀",
    "inquiries_rival_avg": "询盘-同行平均", "inquiries_rival_good": "询盘-同行优秀",
    "business_leads_rival_avg": "商机-同行平均", "business_leads_rival_good": "商机-同行优秀",
    "search_click_rate_rival_avg": "搜索点击率-同行平均", "gmv_usd_rival_avg": "GMV-同行平均",
    "total_clicks_rival_avg": "总点击-同行平均", "page_views_rival_avg": "PV-同行平均",
}

ws = wb.create_sheet("00_月度汇总对比")
ws.cell(1, 1, "ATS International Trading｜国际站店铺经营数据导出｜2026-09 与 2026-10").font = TITLE_FONT
ws.cell(2, 1, "口径：合计值取自数据参谋店铺日级大盘逐日求和；带 * 的「人数」为日去重累加，未做跨日去重，只可看趋势不可当周期人数。").font = Font(italic=True, size=9, color="A6262D")
ws.cell(3, 1, "数据来源：Alibaba.com 数据参谋 LocalData 本地库｜取数日 2026-11-02｜完整数据水位 2026-10-31").font = Font(italic=True, size=9, color="666666")

hdr = ["指标", "2026-09合计(30天)", "2026-10合计(31天)", "环比增减", "环比%"]
for i, h in enumerate(hdr, 1):
    c = ws.cell(5, i, h)
    c.fill, c.font, c.border = HDR_FILL, HDR_FONT, THIN
    c.alignment = Alignment(horizontal="center", wrap_text=True)

rr = 6
for k in ADDITIVE:
    a, b = sums["2026-09"][k], sums["2026-10"][k]
    pct = (b - a) / a if a else None
    vals = [LABEL[k], a, b, round(b - a, 2), (round(pct, 4) if pct is not None else "N/A")]
    for i, v in enumerate(vals, 1):
        c = ws.cell(rr, i, v)
        c.border = THIN
        if i > 1 and isinstance(v, (int, float)):
            c.number_format = "0.00%" if (i == 5) else ("#,##0.00" if abs(v) < 100000 else "#,##0")
    rr += 1
for k in DAILY_UNIQUE:
    a, b = sums["2026-09"][k], sums["2026-10"][k]
    pct = (b - a) / a if a else None
    vals = [LABEL[k], a, b, round(b - a, 2), (round(pct, 4) if pct is not None else "N/A")]
    for i, v in enumerate(vals, 1):
        c = ws.cell(rr, i, v)
        c.border = THIN
        if i > 1 and isinstance(v, (int, float)):
            c.number_format = "0.00%" if i == 5 else "#,##0"
    rr += 1

# derived
sep, octo = sums["2026-09"], sums["2026-10"]
derived = [
    ("搜索点击率 CTR", sep["search_clicks"] / sep["search_exposures"], octo["search_clicks"] / octo["search_exposures"], "0.00%"),
    ("曝光→点击 总CTR", sep["total_clicks"] / sep["exposures"], octo["total_clicks"] / octo["exposures"], "0.00%"),
    ("曝光→询盘 转化率", sep["inquiries"] / sep["exposures"], octo["inquiries"] / octo["exposures"], "0.000%"),
    ("日均曝光", sep["exposures"] / sep["_days"], octo["exposures"] / octo["_days"], "#,##0"),
    ("日均询盘", sep["inquiries"] / sep["_days"], octo["inquiries"] / octo["_days"], "#,##0.0"),
    ("客单价 USD", sep["gmv_usd"] / sep["orders"], octo["gmv_usd"] / octo["orders"], "#,##0"),
]
rr += 1
ws.cell(rr, 1, "派生比率（自行复算，口径见上）").font = Font(bold=True, size=10)
rr += 1
for name, a, b, fmt in derived:
    for i, v in enumerate([name, round(a, 6), round(b, 6), round(b - a, 6), (round((b - a) / a, 4) if a else "N/A")], 1):
        c = ws.cell(rr, i, v)
        c.border = THIN
        if i in (2, 3, 4):
            c.number_format = fmt
        elif i == 5 and isinstance(v, float):
            c.number_format = "0.00%"
    rr += 1

rr += 1
ws.cell(rr, 1, "同行对标（店铺日级大盘返回的同行日均基准，非本店累计）").font = Font(bold=True, size=10)
rr += 1
for k in RIVAL_DAILY:
    a, b = avgs["2026-09"][k], avgs["2026-10"][k]
    for i, v in enumerate([RIVAL_LABEL[k], a, b, round(b - a, 2), (round((b - a) / a, 4) if a else "N/A")], 1):
        c = ws.cell(rr, i, v)
        c.border = THIN
        if i in (2, 3, 4):
            c.number_format = "#,##0.00"
        elif i == 5 and isinstance(v, float):
            c.number_format = "0.00%"
    rr += 1
for col, w in zip("ABCDE", [26, 20, 20, 16, 12]):
    ws.column_dimensions[col].width = w

# ---------- detail sheets ----------
cn = {
    "metric_date": "日期", "visitors": "访客数", "page_views": "浏览量PV", "exposures": "曝光次数",
    "total_clicks": "总点击", "search_exposures": "搜索曝光", "search_clicks": "搜索点击",
    "search_click_rate": "搜索点击率", "campaign_impressions": "营销活动曝光", "campaign_clicks": "营销活动点击",
    "p4p_impressions": "P4P曝光", "p4p_clicks": "P4P点击", "qzt_impressions": "全站推广曝光", "qzt_clicks": "全站推广点击",
    "inquiries": "询盘个数", "inquiry_buyers": "询盘人数", "tm_inquiry_buyers": "TM咨询人数",
    "business_leads": "商机量", "orders": "信保订单", "created_orders": "创建订单", "successful_orders": "成功订单",
    "successful_buyers": "成交买家数", "gmv_usd": "信保交易额USD", "visitor_to_lead_rate": "访客→商机转化率",
    "visitor_to_order_rate": "访客→订单转化率", "five_minute_reply_rate": "5分钟回复率", "first_reply_rate": "首复率",
    "avg_reply_minutes": "平均回复时长(秒)", "valid_product_count": "有效商品数", "good_product_count": "优质商品数",
    "top_product_count": "Top商品数", "channel_type": "流量渠道", "tm_visitors": "TM访客", "inquiry_visitors": "询盘访客",
    "conversion_rate": "渠道转化率", "product_id": "商品ID", "identifier_kind": "ID类型", "product_name": "商品名称",
    "category": "类目", "product_stage": "商品分层", "impressions": "曝光", "clicks": "点击",
    "click_through_rate": "点击率", "inquiry_conversion_rate": "询盘转化率", "tm_inquiry_visitors": "TM询盘访客",
    "business_leads_30d": "近30天商机", "ad_impressions": "广告曝光", "ad_clicks": "广告点击",
    "p4p_spend_amount": "P4P花费", "qzt_spend_amount": "全站推广花费", "is_p4p_product": "是否P4P商品",
    "is_showcase": "是否橱窗", "is_wending": "是否问鼎", "health_score": "健康分",
}
add_sheet(wb, "01_店铺日级大盘", ov_cols, ov_rows, cn, note="数据参谋店铺日级大盘｜2026-09-01~2026-10-31 共%d行" % len(ov_rows))

ch_cols, ch_rows = load("channels")
add_sheet(wb, "02_流量渠道明细", ch_cols, ch_rows, cn, note="店铺日级流量来源及各渠道访客/询盘访客/TM访客（人数为日去重，跨日不可当周期人数）")

pd_cols, pd_rows = load("product")
add_sheet(wb, "03_商品效果明细", pd_cols, pd_rows, cn,
          note="警告：本表为 2026-10-31 单日快照，非 10 月累计！共 %d 个在架商品。" % len(pd_rows))

by_cols, by_rows = load("buyers")
add_sheet(wb, "04_买家地域分布", by_cols, by_rows,
          {"dimension": "指标口径", "region": "国家/地区", "metric_value": "指标值", "active_days": "有数据天数", "pct_of_dimension": "占该口径%"},
          note="dimension: shop_uv=访客人数, comp_imps_cnt=商品曝光, total_bus_cnt=商机量｜2026-10 全月")

mx_cols, mx_rows = load("mix")
hl = [r for r in mx_rows if r["block"] == "health_layer"]
od = [r for r in mx_rows if r["block"] == "order"]
ws = wb.create_sheet("05_商品分层与订单")
for i, h in enumerate(["分层", "商品数", "占比", "层内均值访客(快照)", "层内近30天商机均值"], 1):
    c = ws.cell(1, i, h)
    c.fill, c.font, c.border = HDR_FILL, HDR_FONT, THIN
r = 2
for x in hl:
    for i, v in enumerate([x["k1"], int(x["v1"]), float(x["v2"]), float(x["v3"]), float(x["v4"])], 1):
        c = ws.cell(r, i, v)
        c.border = THIN
        if i == 3:
            c.number_format = "0.0%"
    r += 1
r += 2
ws.cell(r, 1, "近期信保订单（仅平台返回的最近20笔，不代表历史全部订单）").font = Font(bold=True, size=10, color="A6262D")
r += 1
for i, h in enumerate(["创建日期", "买家国家", "订单状态", "金额", "币种", "渠道"], 1):
    c = ws.cell(r, i, h)
    c.fill, c.font, c.border = HDR_FILL, HDR_FONT, THIN
r += 1
for x in od:
    for i, v in enumerate([x["d1"], x["k1"], x["v1"], (float(x["v2"]) if x["v2"] not in ("-", None) else None), x["v3"], x["v4"]], 1):
        c = ws.cell(r, i, v)
        c.border = THIN
        if i == 4 and v is not None:
            c.number_format = "#,##0.00"
    r += 1
for col, w in zip("ABCDEF", [22, 14, 18, 22, 24, 14]):
    ws.column_dimensions[col].width = w

out = os.path.join(BASE, "10_对外交付", "ATS国际站店铺经营数据_2026年9-10月_数据导出.xlsx")
os.makedirs(os.path.dirname(out), exist_ok=True)
wb.save(out)
print("SAVED:", out)
print("sep_days", sep["_days"], "oct_days", octo["_days"])
for k in ADDITIVE:
    print(k, sep[k], octo[k])
for k in DAILY_UNIQUE:
    print(k, sep[k], octo[k])
for name, a, b, f in derived:
    print(name, round(a, 6), round(b, 6))
for k in RIVAL_DAILY:
    print(k, avgs["2026-09"][k], avgs["2026-10"][k])
print("health", [(x["k1"], x["v1"], x["v2"]) for x in hl])
print("orders_n", len(od))
