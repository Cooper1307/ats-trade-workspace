# -*- coding: utf-8 -*-
"""只读 + 生成压缩草案：把每个超 120 字的 SKILL.md description 压到 <=120 中英文字符。

- 不修改任何 md 文档（红线：脚本不改文档），只产出 _desc_compress.json 供主 agent 逐个 replace_in_file。
- 压缩启发式：按中英文句末标点切句，累积到 <=120 字符；若首句已超，则硬截断到 120。
  触发关键词（"当用户/凡…时/用于"）通常在句首，保留前几句即可保住触发。
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from scope_common import project_root  # noqa: E402

ROOT = project_root()
SKILLS = os.path.join(ROOT, ".codebuddy", "skills")

SPLIT_RE = re.compile(r"(?<=[。！？!?；;])")


def extract_raw(text):
    # 返回 `description:` 开头的原始块（保留 >- 折叠与换行），供 replace_in_file 精确匹配
    m = re.search(r"description:.*?(?=\n\S|\n---|\Z)", text, re.S)
    if not m:
        return None
    return m.group(0).rstrip("\n")


def extract_desc(text):
    raw = extract_raw(text)
    if not raw:
        return None
    desc = raw[len("description:"):].replace(">-", "").replace("|", "")
    return re.sub(r"\n\s+", " ", desc).strip().strip("\"'")


def compress(desc, limit=120):
    if len(desc) <= limit:
        return desc
    # 按完整句切分（句末标点），不硬截断单词/字，避免丢字破质量
    sents = [s.strip() for s in SPLIT_RE.split(desc) if s.strip()]
    # 识别触发句（含触发关键词），优先与首句一起保留，保住 skill 触发准确率
    trig_kw = re.compile(r"触发|当.{0,20}(时|启用|使用)|用户说|凡|用于|要求|场景|调用|关键词|触发词")
    trig = [s for s in sents if trig_kw.search(s)]
    head = sents[0] if sents else desc
    ordered, seen = [], set()
    for s in [head] + trig:
        if s not in seen:
            ordered.append(s)
            seen.add(s)
    out = ""
    for s in ordered:
        if len(out) + len(s) <= limit:
            out += s
        else:
            break
    if not out:
        out = head[:limit].rstrip("，。、；;")
    return out.strip()


def main():
    out = {}
    for d in sorted(os.listdir(SKILLS)):
        p = os.path.join(SKILLS, d, "SKILL.md")
        if not os.path.isfile(p):
            continue
        try:
            txt = open(p, encoding="utf-8-sig").read()
        except OSError:
            continue
        raw = extract_raw(txt)
        desc = extract_desc(txt)
        if not desc or len(desc) <= 120:
            continue
        out[d] = {"old": raw, "new": "description: " + compress(desc), "old_len": len(desc)}
    dump = os.path.join(HERE, "_desc_compress.json")
    with open(dump, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    over = sum(1 for v in out.values() if len(v["new"]) > 120)
    print(f"需压缩技能数: {len(out)}；其中压缩后仍>120 的: {over}")
    print(f"草案已写: {dump}")


if __name__ == "__main__":
    main()
