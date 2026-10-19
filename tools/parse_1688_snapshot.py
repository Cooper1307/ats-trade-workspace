# 1688 商品详情页快照解析器（悍象线批量上架用）
# 用途：解析 03_1688页面快照/ 下保存的 1688 详情页 HTML，提取
#       标题 / SKU 规格项与变体（含变体图）/ 阶梯价 / 详情图引用 / 关键属性。
# 输入：HTML 文件路径（可多个）
# 输出：JSON（stdout 或 -o 文件），含每文件的结构化档案
# 复用场景：后续任何 1688 快照建档、候选池盘点。
# 注意：只读解析，不改源文件；价格一律标「1688页面价」非工厂实价。

import json
import re
import sys
import html as html_mod
from pathlib import Path


def extract_title(text):
    m = re.search(r"<title>([^<]*)</title>", text)
    return html_mod.unescape(m.group(1)).strip() if m else ""


def find_json_after(text, key, start=0):
    """从 key 位置开始做括号配对，提取完整 JSON 值（数组或对象）。"""
    i = text.find(key, start)
    if i < 0:
        return None, -1
    j = i + len(key)
    while j < len(text) and text[j] in " \t\r\n:":
        j += 1
    if j >= len(text) or text[j] not in "[{":
        return None, -1
    open_ch = text[j]
    close_ch = "]" if open_ch == "[" else "}"
    depth = 0
    in_str = False
    esc = False
    for k in range(j, len(text)):
        c = text[k]
        if in_str:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_str = False
            continue
        if c == '"':
            in_str = True
        elif c == open_ch:
            depth += 1
        elif c == close_ch:
            depth -= 1
            if depth == 0:
                return text[j : k + 1], k + 1
    return None, -1


def parse_detail(path):
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    out = {"file": str(path), "title": extract_title(text)}

    # 1) SKU 规格项（prop + values[].name/imageUrl）
    props = []
    pos = 0
    seen_prop_keys = set()
    while True:
        raw, pos = find_json_after(text, '"skuProps"', pos)
        if raw is None:
            break
        try:
            arr = json.loads(raw)
        except Exception:
            continue
        for p in arr:
            key = (p.get("prop"), tuple(v.get("name", "") for v in p.get("value", [])))
            if key in seen_prop_keys:
                continue
            seen_prop_keys.add(key)
            props.append(
                {
                    "prop": p.get("prop"),
                    "values": [
                        {"name": v.get("name"), "imageUrl": v.get("imageUrl")}
                        for v in p.get("value", [])
                    ],
                }
            )
        if pos >= len(text):
            break
    out["skuProps"] = props

    # 2) 阶梯价（skuRangePrices）
    prices = []
    pos = 0
    while True:
        raw, pos = find_json_after(text, '"skuRangePrices"', pos)
        if raw is None:
            break
        try:
            arr = json.loads(raw)
        except Exception:
            continue
        for p in arr:
            prices.append({"price": p.get("price"), "beginAmount": p.get("beginAmount")})
        if pos >= len(text):
            break
    out["skuRangePrices"] = prices

    # 3) 单 offer 价（"price":"570.00" 形态，取前几个去重）
    offer_prices = re.findall(r'"price":"([0-9.]+)"', text)
    out["offerPrices_seen"] = sorted(set(offer_prices))

    # 4) 详情图引用（img/ibank 或 _files 相对路径）
    img_urls = re.findall(r"https://cbu01\.alicdn\.com/img/ibank/([A-Za-z0-9_.\-]+\.(?:jpg|png|webp|jpeg))", text)
    out["detailImageTokens"] = sorted(set(img_urls))

    # 5) 页面可见文本中的规格片段（电压/功率/绳径/起升/毛重等），取含中文的表格单元格
    def grab(pattern, limit=12):
        found = re.findall(pattern, text)
        seen, res = set(), []
        for f in found:
            f = html_mod.unescape(f).strip()
            if f and f not in seen:
                seen.add(f)
                res.append(f)
            if len(res) >= limit:
                break
        return res

    out["spec_snippets"] = {
        "voltage": grab(r"(?i)(\d{2,3}\s*[Vv](?:olt)?[/／]?\s*\d{0,3}\s*[Hh]z?)"),
        "power": grab(r"(\d{3,4}\s*[Ww](?:att)?)"),
        "rope_dia": grab(r"(钢丝绳[直直]?径[^<]{0,30})"),
        "lift_height": grab(r"(起升高度[^<]{0,30}|提升高度[^<]{0,30})"),
        "weight": grab(r"(\d{1,3}(?:\.\d)?\s*[Kk][Gg])"),
    }
    return out


def main():
    args = sys.argv[1:]
    out_path = None
    if "-o" in args:
        i = args.index("-o")
        out_path = args[i + 1]
        del args[i : i + 2]
    results = [parse_detail(p) for p in args]
    data = json.dumps(results, ensure_ascii=False, indent=1)
    if out_path:
        Path(out_path).write_text(data, encoding="utf-8")
        print(f"written: {out_path}")
    else:
        print(data)


if __name__ == "__main__":
    main()
