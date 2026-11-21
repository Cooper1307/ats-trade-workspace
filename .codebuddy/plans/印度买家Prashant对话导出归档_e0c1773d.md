---
name: 印度买家Prashant对话导出归档
overview: 将 zip 内的 Google AI Studio (Gemini) 对话导出（1 个 4.7MB JSON + 21 张截图：11 阿里卖家 / 6 WhatsApp / 3 微信 / 1 供应商图）结构化归档。产出：①原始件解包保留（溯源）②忠实全量转录（aistudio_extract.py）③主题/时间线/结论分组的蒸馏稿 ④印度买家客户档案 ⑤归档目录索引与摘要。内容涉及 Cooper 对印度买家 Prashant Phadatare（Indusbelt / Virtik Sales Corporation）的背调与采购情报分析，主产品为丰田/BT SWE120 电磁刹车（件号 7535891）与皇冠叉车刹车线圈。
todos:
  - id: unzip-preserve
    content: 解包 zip 到 00_Inbox/GoogleAIStudio_20261109_印度Prashant背调/ 保留原始件，原 zip 不动
    status: completed
  - id: extract-transcript
    content: 用 tools/aistudio_extract.py 抽取 JSON 生成 _extracted 忠实全量转录底稿
    status: completed
    dependencies:
      - unzip-preserve
  - id: read-transcript
    content: 通读转录底稿，按轮次还原主题、时间线与结论
    status: completed
    dependencies:
      - extract-transcript
  - id: distill-report
    content: 用 [skill:distill] 产出 06_印度买家Prashant_背调与采购情报.md（主题索引/结论/需求待办决策/待核）
    status: completed
    dependencies:
      - read-transcript
  - id: customer-profile
    content: 用 [skill:customer-profile-standard] 产出 02_客户_Prashant_Phadatare_印度.md 客户档案（联系方式标推断）
    status: completed
    dependencies:
      - read-transcript
  - id: index-and-summary
    content: 写解包目录 00_索引.md 并在 00_蒸馏总报告.md 追加总索引一节
    status: completed
    dependencies:
      - unzip-preserve
      - distill-report
      - customer-profile
---

## 用户需求

整理并归档一份与印度客户的 Google AI Studio（Gemini）对话导出记录（zip：1 个 4.7MB JSON 会话导出 + 21 张平台截图）。

## 产品概述

将零散的 AI Studio 对话导出（含买家背调与采购情报分析）整理为可检索、可复盘的归档资产，保留原始记录以便溯源。

## 核心功能

- 结构化分类：按对话主题、时间顺序、重要结论三组维度对 94 轮对话分组
- 提取关键需求、待办事项、决策要点，形成可复盘摘要
- 生成清晰的归档目录（原始件解包 + 结构化蒸馏稿 + 客户档案）与索引说明
- 保留全部原始对话记录（JSON + 截图原样不动）用于溯源
- 对内标注 OSINT 推断层与待核查项，区分已证实 / 推断 / 未确认

## 技术栈与工具

- 语言：Python（复用既有 `tools/aistudio_extract.py` 抽取 AI Studio JSON）
- 产物格式：Markdown（与工作区 `03_distilled/` 既有蒸馏稿、客户档案格式一致）
- 归档位置：沿用既有约定目录，不新建工具链

## 实现方法

1. **解包溯源**：将原 zip 解包到 `00_Inbox/GoogleAIStudio_20261109_印度Prashant背调/`，保留全部 PNG 与无扩展名 JSON 原样；原 zip 不删除、不移动（遵循 `00_Inbox` 只读与只增不减红线）。
2. **忠实转录**：用 `tools/aistudio_extract.py` 读取 JSON，产出纯文本 Markdown（图片以 `[图片 driveImage]` 占位、跳过思维链），作为可追溯的原始底稿 `_extracted/买家背调与采购情报分析.md`。
3. **结构化蒸馏**：以 `03_distilled/AIStudio对话蒸馏/02_意大利石料询盘_客户背调.md` 为范本，产出 `06_印度买家Prashant_背调与采购情报.md`，含「主题索引（轮次区间）/ 买家公司背景 / 分主题结论 / 关键需求·待办·决策要点表 / 待核清单（OSINT 标推断）/ 未覆盖说明」。
4. **客户档案**：以 `03_distilled/02_客户/02_客户_Fabian_Mercado_哥伦比亚.md` 为范本，产出 `02_客户_Prashant_Phadatare_印度.md`，含法定主体 / 联系方式（标注推断）/ 采购意向 / 话术 / 待核。
5. **索引与总报告**：解包目录根置 `00_索引.md`（归档说明 + 文件清单 + 溯源指引）；在 `00_蒸馏总报告.md` 轻量追加一节指向本次导出，不重写旧内容。

## 实现要点（防回归）

- 严守 `feedback_no_script_edits`：所有 md 文档用 replace_in_file / write_to_file 手写；脚本只做解包、转录，不改字。
- 严守 `feedback_buyer_identity_no_osint`：买家私人电话、头衔、社交资产等 OSINT 推断值只在内部档案标注「推断 / 待核查」，绝不写入任何对外单证或签署区。
- 数据可信度分级：USER 发言为用户口径真源；MODEL 联网产出为待核查草稿；数值 / 日期原样照录并标轮次。
- 转录大文件（4.7MB）一次性抽取，避免重复读盘；解包与抽取均为只读 + 复制，零破坏性。

## 架构与目录结构

沿用现有三处落点，新增文件如下：

```
00_Inbox/
└── GoogleAIStudio_20261109_印度Prashant背调/   # [NEW] 原 zip 解包（原始件复制，原 zip 不动）
    ├── 买家背调与采购情报分析                   # [NEW] 原 JSON 导出（无扩展名，原样保留）
    ├── S61107-*.png / S61108-*.png (21 张)      # [NEW] 原始截图（阿里/WhatsApp/微信/供应商）
    ├── 00_索引.md                               # [NEW] 归档说明 + 文件清单 + 溯源指引
    └── _extracted/
        └── 买家背调与采购情报分析.md            # [NEW] aistudio_extract.py 忠实全量转录（溯源底稿）

03_distilled/
├── AIStudio对话蒸馏/
│   ├── 06_印度买家Prashant_背调与采购情报.md    # [NEW] 结构化蒸馏稿（主题索引/结论/需求待办决策/待核）
│   └── 00_蒸馏总报告.md                        # [MODIFY] 追加指向本次导出的一节（轻量）
└── 02_客户/
    └── 02_客户_Prashant_Phadatare_印度.md      # [NEW] 客户档案（法定主体/联系方式[推断]/采购意向/话术/待核）
```

## 关键结构说明

- 蒸馏稿与档案均按既有范本的节骨架产出，保证检索一致性与可复盘性。
- 解包目录 `00_索引.md` 是本次归档的「一屏化地图」，列明原始件位置、转录件位置、蒸馏稿与客户档案的对应关系，便于后续快速溯源。

## 可用扩展

### Skill

- **distill**：知识蒸馏·原始素材 → 03_distilled。用于将 AI Studio 对话长文蒸馏为结构化、带来源标注的可操作知识并落到 `03_distilled/`。预期产出：`06_印度买家Prashant_背调与采购情报.md` 的结构化蒸馏稿。
- **customer-profile-standard**：客户档案标准化建档与维护。触发「整理客户档案 / 建档 / 客户画像整理」。预期产出：依范本生成 `02_客户_Prashant_Phadatare_印度.md`，并完成命名、十一节骨架与索引同步。

### Tool（脚本，非 MCP）

- **tools/aistudio_extract.py**：Google AI Studio 导出 JSON 去噪抽取为纯文本 Markdown。预期产出：`_extracted/买家背调与采购情报分析.md` 忠实全量转录（图占位、跳过思维链），作为溯源底稿。