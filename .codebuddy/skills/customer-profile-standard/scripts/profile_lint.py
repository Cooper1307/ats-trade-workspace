#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""客户档案结构体检（profile_lint）

用法：
    python -X utf8 profile_lint.py "00_Inbox/客户档案/xxx.md"
    python -X utf8 profile_lint.py "00_Inbox/客户档案"          # 整目录
    python -X utf8 profile_lint.py <path> --json

检查 8 项（err 必须修，warn 建议修）：
  1. 文件名符合 档案_<客户名>_<限定>_<YYYYMMDD>.md 或存量豁免式      warn
  2. 七个必含节齐全                                                  err
  3. 头部有「最后更新」真实日期                                       err
  4. 有「文件地图」且 ≥2 处互链                                       warn
  5. 分类标签五组齐全                                                err
  6. 跟进状态含 欠账 / 阻塞 / 下一步                                  err
  7. 有「待核」清单                                                  err
  8. 无装饰性 .00 尾数、无 final/定稿/副本 类词                        warn

退出码：0 = 无 err；1 = 有 err。
"""
import sys
import os
import re
import json
import glob
import datetime

REQUIRED_SECTIONS = [
    ("一", "客户基本信息|阿里平台档案|平台档案|买家是谁"),
    ("二", "时间线|沟通时间线|聊天经过"),
    ("三", "动机|心里到底想要什么"),
    ("四", "需求矩阵|需求清单|要买的东西清单"),
    ("八", "速查|聊天一览"),
    ("九", "跟进状态|现在卡在哪"),
    ("十一", "待核|还没弄明白"),
]

TAG_GROUPS = ["客户类型", "决策风格", "需求状态", "风险", "产品线"]

FOLLOWUP_WORDS = ["欠账", "阻塞", "下一步", "还欠他什么", "卡住的地方", "接着做什么"]

BAD_WORDS = ["final", "最终版", "定稿", "副本", "(2)", "（2）"]

NAME_NEW = re.compile(r"^档案_.+_.+_\d{8}\.md$")
NAME_LEGACY = re.compile(r"^.+_.+_.+\.md$")

DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}|\d{8}")


def valid_date(token):
    token = token.replace("-", "")
    try:
        datetime.datetime.strptime(token, "%Y%m%d")
        return True
    except ValueError:
        return False


def heading_index(lines):
    """返回 [(级别, 文本)]"""
    out = []
    for ln in lines:
        m = re.match(r"^(#{1,6})\s+(.*)$", ln.rstrip())
        if m:
            out.append((len(m.group(1)), m.group(2).strip()))
    return out


def check_file(path):
    errs, warns = [], []
    name = os.path.basename(path)

    # 1 命名
    if NAME_NEW.match(name):
        pass
    elif NAME_LEGACY.match(name):
        warns.append("命名：非标准公式 档案_<客户名>_<限定>_<YYYYMMDD>.md（存量可豁免，新建请按公式）")
    else:
        warns.append("命名：不符合 档案_<客户名>_<限定>_<YYYYMMDD>.md")

    with open(path, "r", encoding="utf-8", errors="replace") as f:
        text = f.read()
    lines = text.splitlines()

    # 3 最后更新
    head = "\n".join(lines[:12])
    m = re.search(r"最后更新[：:]\s*([0-9]{4}-[0-9]{2}-[0-9]{2}|[0-9]{8})", head)
    if not m:
        errs.append("头部缺「最后更新：YYYY-MM-DD」")
    elif not valid_date(m.group(1)):
        errs.append("「最后更新」日期非法：%s" % m.group(1))

    hs = heading_index(lines)

    # 2 必含节
    for num, kw in REQUIRED_SECTIONS:
        pat = re.compile(r"^%s[、.]" % re.escape(num))
        hit = False
        for lvl, h in hs:
            if pat.match(h) and re.search(kw, h):
                hit = True
                break
        if not hit:
            errs.append("缺必含节：%s、%s" % (num, kw.split("|")[0]))

    # 4 文件地图
    if not any("文件地图" in h for lvl, h in hs):
        warns.append("缺「文件地图」节（唯一入口声明）")
    else:
        seg = text.split("文件地图", 1)[1][:800]
        if seg.count("`") < 4:
            warns.append("文件地图内互链不足（应含本文件 / 证据源 / 记忆条目至少两处路径）")

    # 5 标签
    miss = [g for g in TAG_GROUPS if g not in text]
    if miss:
        errs.append("分类标签缺组：%s" % "、".join(miss))

    # 6 跟进：三件事各至少出现一种说法（兼容大白话标题与用词）
    seg9 = text
    for key in ["跟进状态", "跟进状态与阻塞", "现在卡在哪"]:
        if key in text:
            try:
                seg9 = text.split(key, 1)[1]
            except IndexError:
                pass
            break
    followup_groups = [
        ("欠账", ["欠账", "还欠他什么"]),
        ("阻塞", ["阻塞", "卡住的地方"]),
        ("下一步", ["下一步", "接着做什么"]),
    ]
    missf = [label for label, aliases in followup_groups
             if not any(a in seg9 for a in aliases)]
    if missf:
        errs.append("跟进状态缺项：%s" % "、".join(missf))

    # 8 尾数与禁词
    bad = []
    for b in BAD_WORDS:
        if b in text:
            bad.append(b)
    if bad:
        warns.append("含禁词：%s" % "、".join(bad))
    z = re.findall(r"(?<![\d,])\.00(?![\d])", text)
    if z:
        warns.append("含 %d 处装饰性 .00 尾数" % len(z))

    return name, errs, warns


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    as_json = "--json" in sys.argv
    if not args:
        print(__doc__)
        return 2

    target = args[0]
    if os.path.isdir(target):
        files = sorted(glob.glob(os.path.join(target, "*.md")))
        files = [f for f in files if os.path.basename(f) != "00_索引.md"]
    else:
        files = [target]

    total_err = 0
    report = []
    for f in files:
        name, errs, warns = check_file(f)
        total_err += len(errs)
        report.append({"file": f, "name": name, "err": errs, "warn": warns})
        if not as_json:
            flag = "FAIL" if errs else ("WARN" if warns else "PASS")
            print("[%s] %s" % (flag, name))
            for e in errs:
                print("    ERR  %s" % e)
            for w in warns:
                print("    WARN %s" % w)

    if as_json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print("\n文件 %d 个，ERR %d 项" % (len(files), total_err))
    return 1 if total_err else 0


if __name__ == "__main__":
    sys.exit(main())
