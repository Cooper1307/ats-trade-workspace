import io
import os
import re
import sys
from collections import defaultdict

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
BASE = "D:\\MyData\\projects\\01-活跃项目\\07_外贸业务"
KB = os.path.join if False else os.path.join(BASE, "09_阿里后台AI知识库")

METRICS = [
    ("付款比例", re.compile(r"\b(30|50|70|100|40|60)\s*/\s*(70|50|30|0|40|60)\b"), re.compile(r"付款|payment|T/T|advance|预付", re.I)),
    ("交期天数", re.compile(r"\b(\d{1,3})\s*[-~至]\s*(\d{1,3})\s*(个)?\s*(working days?|工作日|days?|天)"), re.compile(r"交期|lead time|发货|production|deliver|排产", re.I)),
    ("质保月数", re.compile(r"\b(\d{1,2})\s*(?:-)?\s*(month|个月)"), re.compile(r"warrant|质保|保修|guarantee", re.I)),
    ("免运费门槛", re.compile(r"\$\s?(\d{3,5})"), re.compile(r"free shipping|免运费|包邮|送仓", re.I)),
    ("MOQ起订量", re.compile(r"(?:MOQ|起订量|最小起订)[^\d]{0,12}(\d{1,5})"), re.compile(r".")),
    ("报价有效期", re.compile(r"\b(\d{1,3})\s*(days?|天|business days|工作日)"), re.compile(r"quotation|报价|valid|有效期", re.I)),
    ("响应时长", re.compile(r"\b(\d{1,3})\s*(hours?|小时)"), re.compile(r"respons|回复|响应|reply", re.I)),
    ("覆盖国家数", re.compile(r"\b(\d{2,3})\s*\+?\s*(countries|nation|个国家|余国)"), re.compile(r".")),
    ("HS编码", re.compile(r"\b(HS[码编]?\s*[:：]?\s*)?(\d{8,10})\b"), re.compile(r"HS|customs|报关|编码", re.I)),
    ("汇率基准", re.compile(r"\b(6\.\d{2,4}|7\.\d{2,4})\b"), re.compile(r"汇率|exchange|USD|美元|CNY|人民币", re.I)),
]


def files():
    out = []
    for f in sorted(os.listdir(KB)):
        if not f.endswith(".md"):
            continue
        if f.startswith(("00_", "README", "_", "kb_product_titles_raw")):
            continue
        out.append(f)
    return out


buckets = defaultdict(lambda: defaultdict(list))
for f in files():
    txt = open(os.path.join if False else os.path.join(KB, f), encoding="utf-8").read()
    for i, line in enumerate(txt.split("\n"), 1):
        for name, rx, near in METRICS:
            if not near.search(line):
                continue
            for m in rx.finditer if False else rx.finditer(line):
                val = m.group(0).strip()
                buckets[name][val].append(f + ":" + str(i))

print("=== 同一指标出现多个不同取值（潜在冲突）===\n")
for name in buckets:
    vals = buckets[name]
    if len(vals) < 2:
        continue
    print("## " + name + " | 不同取值数=" + str(len(vals)))
    for v, locs in sorted(vals.items(), key=lambda x: -len(x[1])):
        print("   [" + v[:28] + "] x" + str(len(locs)) + "  " + ", ".join(locs[:4]))
    print("")
