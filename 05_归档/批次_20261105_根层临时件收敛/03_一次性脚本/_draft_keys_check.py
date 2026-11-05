# -*- coding: utf-8 -*-
import json, sys
sys.path.insert(0, r"D:\MyData\projects\01-活跃项目\07_外贸业务")
from _draft_gap_scan import load

data = load(sys.argv[1])
print("TOP KEYS:", list(data.keys()))
tr = data.get("trade", {})
print("trade keys:", list(tr.keys()))
print("has ladderPrices:", "ladderPrices" in tr, "| has inventory:", "inventory" in tr)
bi = data.get("basicInfo", {})
print("basicInfo keys:", list(bi.keys()))
t = bi.get("productTitle", "")
print("title_len:", len(t), "|", t)
kw = bi.get("productKeywords")
print("productKeywords:", repr(kw)[:200])
print("detail present:", "detail" in data, "| detail =", repr(data.get("detail"))[:200])
ful = data.get("fulfillment", {})
print("fulfillment keys:", list(ful.keys()))
# priceUnit 映射
ds = data.get("agentModel", {})
for it in ds.get("priceUnitDataSource", []):
    if it.get("value") == tr.get("priceUnit"):
        print("priceUnit meaning:", tr.get("priceUnit"), "=", it.get("text"))
# 运费模板核对
tpl_id = ful.get("shippingTemplateId")
opts = {int(x["id"]): x["name"] for x in ds.get("shippingTemplateIdDataSource", [])}
print("shippingTemplateId:", tpl_id, "| valid options:", opts, "| valid:", (int(tpl_id) if tpl_id else None) in opts)
# 属性全表
print("---- attr full ----")
for a in bi.get("attr", []):
    print(f"  {a.get('attrName')} = {a.get('attrValue')}  (vid={a.get('attrValueId')})")
# SKU
print("---- sku ----")
print(json.dumps(tr.get("sku"), ensure_ascii=False)[:600])
