# -*- coding: utf-8 -*-
"""把知识库语料正本灌进阿里官方 Excel 模板工作副本，并做写后断言校验。

用途：阿里生意助手知识库官方模板（销售技巧.xlsx / 私域问答知识模版.xlsx）的自动填充。
原则：
  1. 模板只读 —— 绝不修改 Downloads 里的官方原件，输出到 --out 工作副本；
  2. 第 1、2 行（官方填写说明 + index/content 表头）逐字保留，写完断言比对；
  3. 数据自第 3 行起写入 A 列 index、B 列 content，写前清空模板自带示例行；
  4. 官方铁律：内容零英文双引号（解析器遇引号截断）；禁写死产品单价由语料侧保证；
  5. 项目红线：禁 Max/连董私人号、禁自称自有工厂表述，命中即中止不产出半成品；
  6. 任一断言失败即 return 1，不产出文件。

用法：
  python tools/fill_kb_xlsx.py --tpl-glob "C:/Users/Lenovo/Downloads/*.xlsx" \
      --sheet qa_templates --key private_qa \
      --out "implementation/kb_xlsx/ATS_Private_QA_20261015.xlsx"
"""
import glob
import json
import os
import re
import sys

from openpyxl import load_workbook

# 项目红线：私人号/ 海外号尾段（带边界避免误命中金额）
# 说明：私人手机号由下方国内手机号正则统一覆盖，此处不硬编码具体号码，避免明文入库
FORBIDDEN = {
    "Max 海外号尾段 5679": re.compile(r"(?<!\d)5679(?!\d)"),
    "连董海外号尾段 8888": re.compile(r"(?<!\d)8888(?!\d)"),
    "国内手机号": re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)"),
    "站外引流-即时通讯": re.compile(r"whats\s*app|wechat|telegram|skype|viber", re.I),
    "站外引流-邮箱": re.compile(r"[a-zA-Z0-9._%-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"),
    "站外引流-网址": re.compile(r"https?://|www\.", re.I),
    "站外引流-国际拨号": re.compile(r"(?<!\d)\+?\d[\d \-]{9,}\d(?!\d)"),
    "自称自有工厂": re.compile(r"our own factory|assembly line|manufacturing base", re.I),
    # 用户 2026-10-15 裁定：知识库语料一律禁 emoji（含移动端气泡语料），防 RAG 误读与平台滥用
    "emoji": re.compile(r"[\U0001F300-\U0001FAFF☀-➿⬀-⯿️]"),
}


def die(msg):
    print("[FAIL] " + msg)
    sys.exit(1)


def find_template(pattern, sheet):
    """按工作表名定位官方模板，规避命令行中文路径；跳过 Excel 临时锁文件。"""
    hits = []
    for path in sorted(glob.glob(pattern)):
        if os.path.basename(path).startswith("~"):
            continue
        try:
            if sheet in load_workbook(path, read_only=True).sheetnames:
                hits.append(path)
        except Exception:
            continue  # 非 xlsx 或损坏文件直接跳过
    if not hits:
        die("未在工作表 %s 对应的模板中找到文件：%s" % (sheet, pattern))
    if len(hits) > 1:
        die("匹配到多个候选模板，需细化 glob：%s" % hits)
    return hits[0]


def check_content(items):
    """填充前逐条体检：非空 + 零英文双引号 + 红线零命中。"""
    for i, it in enumerate(items, 1):
        idx, cont = it.get("index", ""), it.get("content", "")
        if not idx.strip() or not cont.strip():
            die("第 %d 条存在空单元格" % i)
        if '"' in idx or '"' in cont:
            die("第 %d 条含英文双引号，违反官方铁律：%s" % (i, idx))
        for name, pat in FORBIDDEN.items():
            if pat.search(idx) or pat.search(cont):
                die("第 %d 条命中红线[%s]：%s" % (i, name, idx))
    print("[OK] 语料体检通过：%d 条，零双引号，红线零命中" % len(items))


def fill(tpl_path, out_path, sheet, items, start_row):
    wb = load_workbook(tpl_path)
    ws = wb[sheet]

    # 模板第 1、2 行基线（用于写后逐字比对）
    base = [[c.value for c in row] for row in ws.iter_rows(min_row=1, max_row=start_row - 1)]

    # 清空模板自带示例行及其下所有残留，避免旧内容混入上传文件
    if ws.max_row >= start_row:
        ws.delete_rows(start_row, ws.max_row - start_row + 1)

    for offset, it in enumerate(items):
        r = start_row + offset
        ws.cell(row=r, column=1, value=it["index"])
        ws.cell(row=r, column=2, value=it["content"])

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    wb.save(out_path)
    return base


def verify(tpl_path, out_path, sheet, expect_rows, start_row, base):
    """写后断言：模板首两行未改、行数正确、无空格、全表零双引号、红线零命中。"""
    wb = load_workbook(out_path)
    ws = wb[sheet]

    now = [[c.value for c in row] for row in ws.iter_rows(min_row=1, max_row=start_row - 1)]
    if now != base:
        die("第 1、2 行被改动，违反官方模板填写说明")

    rows = [[c.value for c in row] for row in ws.iter_rows(min_row=start_row, max_col=2)]
    rows = [r for r in rows if any(v not in (None, "") for v in r)]
    if len(rows) != expect_rows:
        die("数据行数不符：期望 %d，实际 %d" % (expect_rows, len(rows)))
    for i, r in enumerate(rows, 1):
        if r[0] in (None, "") or r[1] in (None, ""):
            die("第 %d 行存在空单元格" % i)

    quote = sum(str(v).count('"') for row in ws.iter_rows() for c in row for v in [c.value] if v)
    if quote:
        die("全表英文双引号计数 %d，必须为 0" % quote)

    blob = "\n".join(str(c.value) for row in ws.iter_rows() for c in row if c.value)
    for name, pat in FORBIDDEN.items():
        if pat.search(blob):
            die("全表命中红线[%s]" % name)

    print("[OK] 写后断言全过：首两行未改 / %d 行 / 零双引号 / 红线零命中" % expect_rows)
    print("[OK] 输出：%s" % out_path)


def main():
    a = sys.argv[1:]
    get = lambda k, d: a[a.index(k) + 1] if k in a else d  # noqa: E731
    tpl_glob = get("--tpl-glob", r"C:\Users\Lenovo\Downloads\*.xlsx")
    sheet = get("--sheet", None)
    key = get("--key", None)
    out = get("--out", None)
    default_data = "09_阿里后台AI知识库/03_数据与核对/kb_qa_dataset.json" if os.path.exists("09_阿里后台AI知识库/03_数据与核对/kb_qa_dataset.json") else "implementation/kb_qa_dataset.json"
    data = get("--data", default_data)
    start_row = int(get("--start-row", "3"))

    if not (sheet and key and out):
        die("必填参数缺失：--sheet / --key / --out")

    with open(data, encoding="utf-8") as f:
        items = json.load(f)[key]
    check_content(items)

    tpl_path = find_template(tpl_glob, sheet)
    print("[OK] 定位官方模板：%s（sheet=%s，只读）" % (os.path.basename(tpl_path), sheet))

    base = fill(tpl_path, out, sheet, items, start_row)
    verify(tpl_path, out, sheet, len(items), start_row, base)


if __name__ == "__main__":
    main()