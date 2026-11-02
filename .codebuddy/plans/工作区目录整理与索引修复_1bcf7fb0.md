---
name: 工作区目录整理与索引修复
overview: 修复工作区目录编号重号（两个 04_、两个 05_），删除空/游离目录，把散落的顶层 .md/.csv/.json 归位到对应目录，并全程修复所有交叉引用，确保 MEMORY.md / skills/README.md / 03_distilled/README.md / 各 00_索引.md 等索引零断链（"索引不要断了"）。
todos:
  - id: rename-collision-dirs
    content: 用 [skill:engineering-ops] 将 04_对外交付 重命名为 10_对外交付、05_单据 重命名为 11_单据（内容原样）
    status: completed
  - id: clean-empty-dirs
    content: 先 grep 确认无引用后删除 image/ 与 audit_inventory/，将 generated-images 的图归位至 08_生图工作流 后删除该目录
    status: completed
  - id: relocate-loose-files
    content: 归位散落顶层文件：Patrick 方案入 10_对外交付、PA500/可用性评估/WhatsApp 方案入 04_审核记录、商品列表入 03_distilled/data、AGENTS.md 保留根目录
    status: completed
    dependencies:
      - rename-collision-dirs
  - id: repair-indexes
    content: 更新 MEMORY.md / skills/README.md / 03_distilled/README.md / CODEBUDDY.md 及各级 00_索引.md、project_deal*.md 中的被改路径引用
    status: completed
    dependencies:
      - rename-collision-dirs
      - clean-empty-dirs
      - relocate-loose-files
  - id: verify-refcheck
    content: 跑 tools/refcheck_20261018.py 断链体检并落盘报告（[skill:file-first-deliverable-guard]），确保零断链
    status: completed
    dependencies:
      - repair-indexes
---

## 用户需求

整理并更新本地外贸业务工作区，修复目录编号重号、清理空/游离目录、归位散落的顶层文件，并确保所有交叉引用索引不断链（"索引不要断了"）。

## 产品概述

对 `D:\MyData\projects\01-活跃项目\07_外贸业务` 工作区做一次结构治理：解决顶层目录编号冲突、移除无用空目录、把根目录散落的 `.md/.csv/.json` 归入对应业务目录，并同步更新 MEMORY.md、skills 索引、蒸馏索引、各 `00_索引.md` 及 Deal 记忆中被改路径的引用，最后用断链体检工具验证零断链。

## 核心特性

- 修复编号重号：两个 `04_`（`对外交付`/`审核记录`）与两个 `05_`（`单据`/`归档`）重号，顺延额外两个为 `10_对外交付`、`11_单据`，保留规范口径的 `04_审核记录`、`05_归档`。
- 清理空/游离目录：删除 `image/`、`audit_inventory/`（均空）；`generated-images/` 内唯一图片归位后删除该目录（删除前先确认无外部引用）。
- 归位散落顶层文件：Patrick DDP 方案、PA500 补丁、可用性评估报告、WhatsApp 导出方案归入 `04_审核记录`/`10_对外交付`；ATS 商品列表 csv/json/md 归入 `03_distilled/data/`；`AGENTS.md` 保留根目录。
- 索引同步：全仓检索被改目录路径前缀并替换为新路径，覆盖入口索引与各级 `00_索引.md` 及 Deal 记忆。
- 断链验证：复用 `tools/refcheck_20261018.py` 跑引用存在性体检，产出正式报告，确保零断链。

## 技术栈与既有约束

- 纯文件系统治理（无新代码框架），操作层遵循工作区 `engineering-ops` 工程铁律：删除禁用 `shutil.rmtree`（用 `os.remove`+`os.rmdir` 或 `cmd /c rmdir /s /q`）、中文路径用 `runpy.run_path` 避免乱码、复杂逻辑写 Python 而非内联 `-c`。
- 复用既有工具：`tools/refcheck_20261018.py`（引用存在性/断链体检）、`tools/struct_audit.py`（结构审计）作为"索引不断"的校验基线。
- 工作区是 Git 私有仓库（`ats-trade-workspace`，`main`），改动后 `git status` 复核；提交按 `engineering-ops`+`repo-sync` 三查。

## 实现方案

**策略**：先把两个重号目录整体重命名（内容原样、仅父名变），再清理空目录、归位散文件，然后全仓 `search+replace` 被改路径前缀，最后跑断链体检。

**关键决策与取舍**：

1. **保留 `04_审核记录` 与 `05_归档`**（MEMORY.md「目录与数据流」明列的规范口径），将后续添加的两个重号目录顺延为 `10_对外交付`、`11_单据`。理由：规范口径不动可最小化对 MEMORY.md / 03_distilled/README 的冲击；仅需改 `10`/`11` 两处父名及指向它们的 Deal 记忆路径，改动面最小且语义清晰（末尾追加号而非中间插号，避免连锁重排 06/07/08/09）。
2. **删除前先 grep/refcheck 确认无引用**：`image/`、`audit_inventory/`、`generated-images/` 为空或近空，先搜全仓确认无人引用再删；`generated-images` 的唯一 png 按性质归入 `08_生图工作流/`（确认无重名后），再删目录。
3. **索引同步采用前缀替换而非逐条手改**：被改路径只有 `04_对外交付/`→`10_对外交付/`、`05_单据/`→`11_单据/` 两个前缀，全仓检索这两个字面串并替换即可，再逐文件目检上下文（避免误伤同名子串如 `04_审核记录`）。

## 实现要点（防回归）

- 重命名/移动用 Git 友好的方式（目录重命名 Git 能识别为 rename，利于后续 diff）。
- 先跑一次 `refcheck_20261018.py` 取得"改前基线"，全部改完再跑"改后"，对比断链数应为 0 且新增 0。
- 不在本次范围（用户已排除）：`AccioWork_MVP/`、`deliveries/`、`1008塑料托盘…`、`CHILWEE…`、`名片/` 保持原样。
- `AGENTS.md` 为标准仓库根文件，不动。

## 架构设计

文件系统目录树重排 + 索引层引用同步。索引层分为：①入口索引（`MEMORY.md`、`skills/README.md`、`03_distilled/README.md`、`CODEBUDDY.md`）；②各业务目录内部 `00_索引.md`；③`.codebuddy/memory/project_deal*.md` 等指向 Deal 文件夹的记忆条目。治理后由 `refcheck` 统一校验所有 `相对/绝对` 路径引用有效性。

```mermaid
flowchart LR
    A[改前基线 refcheck] --> B[重命名 04_对外交付→10_ / 05_单据→11_]
    B --> C[删空目录 + 归位 generated-images 图片]
    C --> D[归位散落顶层文件]
    D --> E[全仓替换被改路径前缀]
    E --> F[更新入口索引 + 00_索引 + Deal记忆]
    F --> G[改后 refcheck 体检报告]
```

## 目录结构与受影响文件

```
07_外贸业务/
├── 04_对外交付/                 # [RENAME] → 10_对外交付/（内容原样，仅父名变更）
│   └── 00_索引.md               # [MODIFY] 内部绝对路径更新（若有）
├── 05_单据/                     # [RENAME] → 11_单据/（内容原样）
│   └── 00_索引.md               # [MODIFY] 内部绝对路径更新（若有）
├── image/                       # [DELETE] 空目录
├── audit_inventory/             # [DELETE] 空目录
├── generated-images/            # [DELETE] 其唯一 png 先归位
│   └── SEMI-ELECTRIC_STACKER_左机替换_v1_20260908.png  # [MOVE] → 08_生图工作流/（确认无重名）
├── 20261008_Patrick_车间升级DDP交付方案_双轨执行.md     # [MOVE] → 10_对外交付/Patrick_ATS-SC50_crusher_IT_20261012/
├── 草稿4_PA500_最小改动优化补丁_20261023.md            # [MOVE] → 04_审核记录/
├── 可用性评估报告_workspace_inventory.py.md            # [MOVE] → 04_审核记录/
├── WhatsApp全量导出方案_20261026.md                   # [MOVE] → 04_审核记录/
├── ATS商品列表_价格合规版_20260929.csv/.json           # [MOVE] → 03_distilled/data/
├── ATS商品列表_清洗版.csv/.json                       # [MOVE] → 03_distilled/data/
├── ATS商品列表_清洗说明.md                            # [MOVE] → 03_distilled/data/
├── AGENTS.md                    # [KEEP] 根目录标准文件，不动
├── .codebuddy/memory/
│   ├── MEMORY.md                # [MODIFY] 更新目录清单与路径引用
│   └── project_deal*.md 等      # [MODIFY] 指向 04_对外交付/05_单据 的路径改为 10_/11_
├── .codebuddy/skills/README.md  # [MODIFY] 更新被改路径引用（若有）
├── 03_distilled/
│   ├── README.md                # [MODIFY] 更新路径引用（若有）
│   └── data/                    # [NEW PATH] 接收商品列表文件
├── CODEBUDDY.md                 # [MODIFY] 更新目录引用
├── 04_审核记录/
│   └── 00_索引.md               # [MODIFY] 若含被改路径则更新
└── 04_审核记录/引用存在性体检_<YYYYMMDD>.md  # [NEW] 断链体检交付报告（改后零断链证明）
```

## 智能体扩展

### Skill

- **engineering-ops**
- 用途：安全执行目录重命名、文件移动与目录删除（Git / PowerShell / 删除铁律，中文路径防乱码）。
- 预期结果：重命名与删除不误伤、不改坏 Git 跟踪、中文路径操作稳定，全流程无工程事故。
- **file-first-deliverable-guard**
- 用途：将断链体检结果作为正式工作产出持久化落盘为 md 报告，而非仅在对话中口头说明。
- 预期结果：在 `04_审核记录/` 落盘一份可复核的"引用存在性体检（改后）"报告，证明零断链。