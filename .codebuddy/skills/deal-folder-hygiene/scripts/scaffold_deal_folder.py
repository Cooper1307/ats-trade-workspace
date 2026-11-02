# -*- coding: utf-8 -*-
"""scaffold_deal_folder.py —— 为新 Deal 单据目录生成「一屏化」骨架。

配套技能：.codebuddy/skills/deal-folder-hygiene/SKILL.md

生成物（幂等：已存在则跳过，绝不覆盖）
  <deal-dir>/00_索引_README.md      # 唯一真源地图（四段模板，占位符已填）
  <deal-dir>/_历史/README.md         # 归因表模板
  <deal-dir>/_历史/旧稿/             # 被取代的稿子
  <deal-dir>/_历史/_临时/            # 一次性产物

用法
  python scaffold_deal_folder.py --deal-dir "11_单据/ATS_NewDeal_20261101" --code NEW01 --customer "Carlos"
  python scaffold_deal_folder.py --deal-dir "..." --code NEW01 --customer Carlos \
         --amount "1,240.50" --order "#319535443001025958" --date 2026-11-01 --dry-run

参数缺失时用 <待填> 占位，避免编造金额与订单号。
"""
from __future__ import annotations

import argparse
import os
import sys
from datetime import date

INDEX_TMPL = """# {code} · 目录索引（唯一真源地图）

> **状态**：{status}
>
> **唯一真源**：订单 `{order}` ｜ 金额 **USD {amount}** ｜ PI 源文件 `{pi_src}`
>
> **规矩**：金额不写装饰性零尾；对外只发客户母语版 PI；客户或报关行/银行索取另一语种时再补发，数字照抄。

---

## 一、外发件（客户只看这几件）

| 文件 | 用途 | 状态 |
| :--- | :--- | :--- |
| `PI-…_<客户语种>_PI.pdf` | 形式发票 | <待填> |
| `ATS_Cooper_Business_Card_WhatsApp_Swiss.png` | 电子名片 | 在用 |
| `…Delivery_Package_<日期>.zip` | 交付包 | <待填> |

## 二、内部现行件（改稿只动这些）

| 文件 | 是什么 | 备注 |
| :--- | :--- | :--- |
| `02_…PI….html` | PI 源文件 | 改价改这里，再重导 PDF |
| `03_对外邮件….md` | 对外邮件正文 | <待填> |
| `20_…WhatsApp….md` | 对客话术（按聊天原话提取语气指纹后写） | <待填> |
| `18_飞书汇报…` / `19_交付前核对清单…` | 内部汇报与核对 | <待填> |
| `…财务核算与风险模型.xlsx` | 成本利润模型 | 计算载体，保留两位小数格 |

## 三、历史与临时件去哪了

| 目录 | 内容 | 为什么在这 |
| :--- | :--- | :--- |
| `_历史/旧稿/` | 被取代的汇报、话术、草案、旧交付包 | 旧口径，已被现行金额取代 |
| `_历史/_临时/` | 测试件、截图裁切、临时二维码、旧模型、一次性脚本 | 一次性产物 |
| `_历史/README.md` | 逐条「原文件名 → 归历史原因」 | 取回前先看这里 |

## 四、已知状态（别被吓到）

1. <待填>：例如"PI PDF 是发送时版本，源文件后来改过但未重导"
2. 门禁若报「PDF 落后于 HTML 源」，属已发版本未重导，重导后自动恢复严格模式。

---

## 五、这个目录以后怎么用

**只改价 / 重出单据**（三步，缺一不可）

```powershell
# 1) 改 HTML 源
# 2) 重导 PDF（带断言）
python tools\\export_pi_pdf.py "<html>" "<pdf>" --profile=<档位>
# 3) 重打包 + 跑门禁
python tools\\gate_<单号>.py
```

**保持整洁的三条**

1. 新文件按编号递增（`21_`、`22_`…），不另起命名风格；
2. 被取代的稿子移入 `_历史/旧稿/`，不留在根目录，也不删；
3. 根目录突然多出东西，跑一次门禁的「根目录白名单」就会点名。
"""

HIST_TMPL = """# _历史 · 归档说明

> **规则**：只移不删、原文件名不动。取回时按本表查到文件名，`Move-Item` 回根目录即可。
> 根目录只留现行件，索引见 `../00_索引_README.md`。

## 一、旧稿

| 文件 | 当时口径 | 为什么归历史 |
| :--- | :--- | :--- |
| <待填> | <待填> | 已被 <现行口径> 取代 |

## 二、_临时

| 类别 | 文件 | 说明 |
| :--- | :--- | :--- |
| 测试件 / 截图 / 二维码 / 旧模型 / 一次性脚本 | <待填> | 一次性产物，与业务无关 |

## 三、取回办法

```powershell
Move-Item -LiteralPath "_历史\\旧稿\\<文件名>" -Destination "."
```

取回后请顺手在 `../00_索引_README.md` 里登记一行。
"""


def write_if_absent(path: str, content: str, dry_run: bool, created: list[str], skipped: list[str]) -> None:
    if os.path.exists(path):
        skipped.append(path)
        return
    created.append(path)
    if dry_run:
        return
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="为新 Deal 目录生成一屏化骨架")
    ap.add_argument("--deal-dir", required=True, help="目录路径，如 11_单据/ATS_NewDeal_20261101")
    ap.add_argument("--code", required=True, help="单号代号，如 CO02 / NEW01")
    ap.add_argument("--customer", required=True, help="客户简称，如 Fabian / Carlos")
    ap.add_argument("--order", default="<待填阿里订单号>")
    ap.add_argument("--amount", default="<待填>")
    ap.add_argument("--pi-src", default="`02_…PI….html`（EN）/ `…_西语版.html`（ES）")
    ap.add_argument("--date", default=date.today().isoformat())
    ap.add_argument("--status", default="开单中：单据未定稿，对外未发送")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    deal_dir = os.path.abspath(args.deal_dir)
    created: list[str] = []
    skipped: list[str] = []

    index_md = INDEX_TMPL.format(
        code=args.code, customer=args.customer, order=args.order,
        amount=args.amount, pi_src=args.pi_src, date=args.date, status=args.status,
    )
    write_if_absent(os.path.join(deal_dir, "00_索引_README.md"), index_md, args.dry_run, created, skipped)
    write_if_absent(os.path.join(deal_dir, "_历史", "README.md"), HIST_TMPL, args.dry_run, created, skipped)

    for sub in ("_历史/旧稿", "_历史/_临时"):
        p = os.path.join(deal_dir, sub)
        if os.path.isdir(p):
            skipped.append(p)
        else:
            created.append(p)
            if not args.dry_run:
                os.makedirs(p, exist_ok=True)

    head = "【预演，未落盘】" if args.dry_run else "【已生成】"
    print(f"{head} 目标目录：{deal_dir}")
    for p in created:
        print(f"  + {os.path.relpath(p, deal_dir)}")
    for p in skipped:
        print(f"  = 已存在，跳过：{os.path.relpath(p, deal_dir)}")
    print("-" * 60)
    print(f"新建 {len(created)} 项 / 跳过 {len(skipped)} 项")
    if not args.dry_run:
        print("下一步：把现行件放进根目录 → 在 00_索引_README.md 里逐行登记 → 旧稿移入 _历史/旧稿/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
