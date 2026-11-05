# -*- coding: utf-8 -*-
"""草稿体检：解析 product_query_information 落盘文件，输出各组件 有/无 + 关键值摘要。"""
import json, sys

def load(path):
    raw = open(path, encoding="utf-8").read().lstrip()
    obj = json.JSONDecoder().raw_decode(raw)[0]
    if isinstance(obj, dict) and "result" in obj and isinstance(obj["result"], str):
        try:
            obj = json.JSONDecoder().raw_decode(obj["result"].lstrip())[0]
        except Exception:
            pass
    if isinstance(obj, dict) and "data" in obj:
        d = obj["data"]
        if isinstance(d, str):
            d = json.JSONDecoder().raw_decode(d.lstrip())[0]
        return d
    return obj

def brief(v, n=200):
    s = v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)
    return s if len(s) <= n else s[:n] + f"...(+{len(s)-n}c)"

def walk(data):
    for section, val in data.items():
        print("=" * 16, section)
        if isinstance(val, dict):
            for k, v in val.items():
                if isinstance(v, list):
                    print(f"  [{k}] list n={len(v)}")
                    for i, item in enumerate(v[:6]):
                        print(f"    #{i}: {brief(item, 260)}")
                    if len(v) > 6:
                        print(f"    ... 其余 {len(v)-6} 项省略")
                elif isinstance(v, dict):
                    for k2, v2 in v.items():
                        print(f"  [{k}.{k2}] {brief(v2, 160)}")
                else:
                    print(f"  [{k}] = {brief(v, 160)}")
        else:
            print(" ", brief(val, 500))

if __name__ == "__main__":
    data = load(sys.argv[1])
    walk(data)
