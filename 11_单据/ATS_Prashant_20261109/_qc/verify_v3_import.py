# -*- coding: utf-8 -*-
"""v3 + WhatsApp 导入落盘回读断言（只读校验）。"""
import os
import re
import hashlib

ROOT = r"d:\MyData\projects\01-活跃项目\07_外贸业务"
os.chdir(ROOT)
results = []

def chk(name, cond):
    results.append((name, bool(cond)))
    print(("PASS" if cond else "FAIL"), name)

# 1) v3 转录轮次（aistudio_extract.py 输出 ### [NNNN] 头，含思维链标记行）
p = r"00_Inbox\GoogleAIStudio_20261109_印度Prashant背调_v3\_extracted\买家背调与采购情报分析.md"
t = open(p, encoding="utf-8").read()
ids = [int(x) for x in re.findall(r"^### \[(\d{4})\]", t, re.M)]
print("transcript heads:", len(ids), "| first/last:", ids[0] if ids else "-", ids[-1] if ids else "-")
# aistudio_extract.py 会给绝大多数媒体块生成 `[媒体 ?]` 占位头；
# 仅纯 inlineImage 且无 text/parts 的块（本版为 [0095]）不生成头，属工具既定行为
import json as _json
_chunks = _json.loads(open(r"00_Inbox\买家背调与采购情报分析", encoding="utf-8").read())["chunkedPrompt"]["chunks"]
_missing = [i for i in range(171) if i not in ids]
print("missing heads:", _missing)
chk("v3 源 JSON 171 轮", len(_chunks) == 171)
chk("转录仅缺纯 inlineImage 块 [0095]",
    _missing == [95] and "inlineImage" in _chunks[95] and "text" not in _chunks[95])
chk("转录首末轮完整 0000/0170", ids[0] == 0 and ids[-1] == 170)
chk("v3 转录体积 >150KB", os.path.getsize(p) > 150000)

# 2) WhatsApp 照录行数 + 7 图
w = r"00_Inbox\WhatsApp_ATSxVirtik_20261109"
imgs = [f for f in os.listdir(w) if f.lower().endswith(".jpg")]
chk("7 张 JPG 在位 (实际%d)" % len(imgs), len(imgs) == 7)
rec = open(os.path.join(w, "照录+复核_WhatsApp群聊_20261109.md"), encoding="utf-8").read()
fence = chr(96) * 3 + "text"
body = rec.split(fence)[1].split(chr(96) * 3)[0].strip().splitlines()
chk("照录 49 行 (实际%d)" % len(body), len(body) == 49)
chk("照录含 8 qty / 6 qty / 14 pcs / 不可互换",
    all(x in rec for x in ["8 qty", "6 qty", "14 pcs", "not interchangeable"]))

# 3) 双目录索引
for f in [os.path.join(w, "00_索引.md"),
          r"00_Inbox\GoogleAIStudio_20261109_印度Prashant背调_v3\00_索引.md"]:
    chk("索引在位 " + os.path.basename(os.path.dirname(f)), os.path.exists(f))

# 4) 蒸馏稿 §十 / §十一 / 主题索引 / 待核 / 溯源
d = open(r"03_distilled\AIStudio对话蒸馏\06_印度买家Prashant_背调与采购情报.md", encoding="utf-8").read()
chk("蒸馏稿 §十", "## 十、v3 增量" in d)
chk("蒸馏稿 §十一", "## 十一、WhatsApp 一手证据" in d)
chk("主题索引新行", "阿里国际站主图/详情图" in d)
chk("§六 新增待核 5 项", all(x in d for x in ["LifTop 主体", "Simon 私人手机", "「Virtik Sales Corporation」法定主体", "接触器选型张力", "7 张买家实拍"]))
chk("§七 溯源 v3", "…_v3/_extracted" in d)

# 5) 客户档案
c = open(r"03_distilled\02_客户\02_客户_Prashant_Phadatare_印度.md", encoding="utf-8").read()
chk("客户档案 14 pcs", "14 pcs" in c and "8 pcs" in c and "6 pcs" in c)
chk("客户档案 型号口径", "SD300A-62" in c and "840563" in c and "MADE IN LIETUVA" in c)
chk("客户档案 Virtik 谨慎判读", "买家在场未否认 ≠ 买家自报法定主体" in c)
chk("客户档案 货源仅指针", "本档案**不铺开**" in c)

# 6) 总报告
r = open(r"03_distilled\AIStudio对话蒸馏\00_蒸馏总报告.md", encoding="utf-8").read()
chk("总报告 §7.6", "### 7.6" in r)

# 7) PI 未变（HTML 仍为信保版，PDF 存在）
pi_pdf = r"11_单据\ATS_Prashant_20261109\PI-ATS-20261109-IN01_EN_英文版PI.pdf"
pi_html = pi_pdf.replace(".pdf", ".html")
md5 = hashlib.md5(open(pi_pdf, "rb").read()).hexdigest().upper()
print("PI PDF MD5:", md5[:12])
chk("PI 仍为信保版 HTML", "Alibaba Trade Assurance" in open(pi_html, encoding="utf-8").read())

# 8) OSINT 未外流到对外件（全 11_单据 文本扫描）
leaks = []
for root, dirs, files in os.walk(r"11_单据"):
    for f in files:
        if f.lower().endswith((".md", ".html", ".txt")):
            fp = os.path.join(root, f)
            try:
                s = open(fp, encoding="utf-8", errors="ignore").read()
            except OSError:
                continue
            if any(x in s for x in ["+86 191 5658 3761", "simon@lifttops.com", "lifttops.com"]):
                leaks.append(fp)
chk("对外件无 Simon/LifTop OSINT 流入 (命中%d)" % len(leaks), not leaks)
if leaks:
    print(leaks)

print()
print("TOTAL:", sum(1 for _, v in results if v), "/", len(results), "PASS")
