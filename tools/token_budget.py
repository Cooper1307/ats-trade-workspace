# -*- coding: utf-8 -*-
"""记一笔账：每次开局要读多少字，按需层有多大，比上次多还是少。

用法：
    python -X utf8 tools/token_budget.py          # 说人话，≤10 行
    python -X utf8 tools/token_budget.py --json   # 给别的脚本读
    python -X utf8 tools/token_budget.py --save   # 把这次读数存成下次的对照

退出码：0 = 没超预算；1 = 超了（会给出下一步）。
记账本身只输出结论，不打印文件内容，免得记账又变成新开销。
"""

import json
import os
import sys

from scope_common import project_root

ROOT = project_root()
LIMIT_STARTUP_KB = 55       # 开局自动读的上限，与 ux_verify 第 4 项一致
LIMIT_HANDOVER_KB = 35      # 接手一次要读的上限
SNAPSHOT = os.path.join(ROOT, ".codebuddy", "audit", "token_budget_last.json")


def kb(p):
    try:
        return os.path.getsize(p) / 1024
    except OSError:
        return 0.0


def measure():
    rules = os.path.join(ROOT, ".codebuddy", "rules")
    startup = sum(kb(os.path.join(rules, f)) for f in os.listdir(rules)
                  if f.endswith(".md")) + kb(os.path.join(ROOT, ".codebuddy", "CODEBUDDY.md"))

    handover = {
        "长期记忆": kb(os.path.join(ROOT, ".codebuddy", "memory", "MEMORY.md")),
        "当前待办": kb(os.path.join(ROOT, ".codebuddy", "todo.md")),
        "技能速查": kb(os.path.join(ROOT, ".codebuddy", "skills", "README.md")),
        "总入口": kb(os.path.join(ROOT, "00_工作区导航.md")),
    }
    on_demand = {
        "技能正文": sum(kb(os.path.join(ROOT, ".codebuddy", "skills", d, "SKILL.md"))
                      for d in os.listdir(os.path.join(ROOT, ".codebuddy", "skills"))
                      if os.path.isfile(os.path.join(ROOT, ".codebuddy", "skills", d, "SKILL.md"))),
        "变更记录": kb(os.path.join(ROOT, ".codebuddy", "CHANGELOG.md")),
        "长期记忆专题": 0.0,
        "技能完整说明": kb(os.path.join(ROOT, ".codebuddy", "skills", "README_full.md")),
    }
    topics = os.path.join(ROOT, ".codebuddy", "memory", "topics")
    if os.path.isdir(topics):
        on_demand["长期记忆专题"] = sum(kb(os.path.join(topics, f)) for f in os.listdir(topics))
    return {
        "startup_kb": round(startup, 2),
        "handover_kb": round(sum(handover.values()), 2),
        "handover_parts": {k: round(v, 2) for k, v in handover.items()},
        "on_demand_kb": round(sum(on_demand.values()), 2),
        "on_demand_parts": {k: round(v, 2) for k, v in on_demand.items()},
        "rules_files": sorted(f for f in os.listdir(rules) if f.endswith(".md")),
    }


def main():
    d = measure()
    if "--check" in sys.argv:
        over = d["startup_kb"] > LIMIT_STARTUP_KB or d["handover_kb"] > LIMIT_HANDOVER_KB
        if over:
            print(f"[token-guard] WARN 超预算：开局 {d['startup_kb']:.1f}/{LIMIT_STARTUP_KB}KB，"
                  f"接手 {d['handover_kb']:.1f}/{LIMIT_HANDOVER_KB}KB")
        else:
            print(f"[token-guard] OK 开局 {d['startup_kb']:.1f}/{LIMIT_STARTUP_KB}KB，"
                  f"接手 {d['handover_kb']:.1f}/{LIMIT_HANDOVER_KB}KB")
        return 1 if over else 0
    if "--json" in sys.argv:
        print(json.dumps(d, ensure_ascii=False, indent=2))
        # 返回码和 --check 一个口径：开局、接手任一超了都算超
        over = d["startup_kb"] > LIMIT_STARTUP_KB or d["handover_kb"] > LIMIT_HANDOVER_KB
        return 1 if over else 0

    prev = None
    if os.path.isfile(SNAPSHOT):
        try:
            prev = json.load(open(SNAPSHOT, encoding="utf-8"))
        except (ValueError, OSError):
            pass

    print(f"开局自动读：{d['startup_kb']:.1f} KB（上限 {LIMIT_STARTUP_KB} KB，"
          f"{len(d['rules_files'])} 份文件）")
    print(f"接手一次要读：{d['handover_kb']:.1f} KB（上限 {LIMIT_HANDOVER_KB} KB）")
    print(f"按需层合计：{d['on_demand_kb']:.1f} KB，用到才读")
    if prev:
        diff = d["startup_kb"] - prev.get("startup_kb", d["startup_kb"])
        word = "多了" if diff > 0 else ("少了" if diff < 0 else "没变")
        print(f"比上次：开局{word} {abs(diff):.1f} KB；"
              f"接手{'多了' if d['handover_kb'] > prev.get('handover_kb', d['handover_kb']) else '少了或没变'}"
              f" {abs(d['handover_kb'] - prev.get('handover_kb', d['handover_kb'])):.1f} KB")

    over = d["startup_kb"] > LIMIT_STARTUP_KB or d["handover_kb"] > LIMIT_HANDOVER_KB
    if over:
        print("超预算了。下一步：看 .codebuddy/rules/ 是否多放了文件，")
        print("或跑 python -X utf8 tools/ux_verify.py --detail 看第 4 项读数。")
    else:
        print("都在预算内。")

    if "--save" in sys.argv:
        os.makedirs(os.path.dirname(SNAPSHOT), exist_ok=True)
        with open(SNAPSHOT, "w", encoding="utf-8") as fh:
            json.dump(d, fh, ensure_ascii=False, indent=2)
        print("（这次读数已存，下次能比）")
    return 1 if over else 0


if __name__ == "__main__":
    sys.exit(main())
