---
name: 印度买家Prashant对话导出_v2续集集成归档
overview: 将新 zip（111 轮完整导出，含 11-09 元昊纠偏原生版 / PI 起草 / 「件号跟之前找的不一样」新议题）解包、忠实转录，并集成进既有 Prashant 归档体系（蒸馏稿 / 客户档案 / 索引 / 总报告），v1 与转录保留溯源。重点：把「件号可能不一致」列为影响未发 PI 的待核红旗。
todos:
  - id: unzip-v2
    content: 解包新 zip 到 `00_Inbox/...印度Prashant背调_v2/`，原 zip 与 v1 不动
    status: completed
  - id: extract-v2
    content: 用 `tools/aistudio_extract.py` 抽 111 轮忠实全量转录到 `_extracted/`
    status: completed
    dependencies:
      - unzip-v2
  - id: read-delta
    content: 通读新增轮次，核实元昊纠偏、PI 起草及「件号不一样」内容
    status: completed
    dependencies:
      - extract-v2
  - id: distill-update
    content: 用 [skill:distill] 更新 06 蒸馏稿：主题索引、§九 续集增量、件号待核
    status: completed
    dependencies:
      - read-delta
  - id: profile-update
    content: 用 [skill:customer-profile-standard] 更新客户档案并跑 profile_lint.py 体检
    status: completed
    dependencies:
      - read-delta
  - id: index-verify
    content: 写 v2 `00_索引.md`、更新总报告 §七，复核 PI 仍 PENDING 未发
    status: completed
    dependencies:
      - unzip-v2
      - distill-update
      - profile-update
---

## 用户需求

用户提供与印度客户 Prashant 同一会话的**最新** Google AI Studio 对话导出（`00_Inbox/drive-download-20261109T033149Z-1-001.zip`，称「这里是最新后续记录」），要求按既有归档体系整理并集成该后续记录，保留原始记录以便溯源。

## 产品概述

该 zip 是同一会话的**更完整重导出**（111 轮，止于 2026-11-09 约 11:26 北京），比已归档 v1（94 轮，止于 11-08）多出 11-09 的元昊号码纠偏原生版、PI 起草上下文、GitHub scrapling 交接指令，以及一条关键新议题「件号跟我们之前找的不一样呀」。将其集成为可检索、可复盘的最新全量归档：v1 与全部原始件并存保留、v2 作为权威全量转录，结构化产物增量更新而非推翻重写。

## 核心功能

- 解包保留原始件（JSON + 6 张 PNG 原样、原 zip 不动）+ 忠实全量转录（v1/v2 双份并存，v2 为权威全量）
- 结构化集成：主题索引/时间线扩至 111 轮、按主题与重要结论分组、标注手动追记已获 v2 原生佐证
- 提取关键需求、待办、决策要点；重点登记「件号不一致」待核红旗及其对**未发 PI** 的影响
- 同步更新蒸馏稿、客户档案、双目录索引与蒸馏总报告，保证检索链与溯源指引一致
- 严守红线：OSINT/供应商信息仅内部、PI 维持 PENDING 未发、件号未决前不替用户锁价或自动改件号

## 技术栈选择

复用现有工作区约定，不新增工具链与依赖：

- Python 3（`zipfile` 解包；既有 `tools/aistudio_extract.py` 抽取 AI Studio JSON → 纯文本 md，图占位、跳思维链）
- 产物格式：UTF-8 Markdown（与 `03_distilled/` 既有蒸馏稿、客户档案、索引格式一致）
- 原始件：无扩展名 JSON + PNG 截图原样保留（只读 + 复制，零破坏性）

## 实现方法

**策略：增量集成 + 双份溯源**。v2 是同会话重导出（首条 chunk 与 v1 完全一致、截屏文件名重叠），不是新项目，因此不覆盖 v1、不重写既有产物：新建 `_v2` 目录承载全量原始件与新转录；结构化产物在既有文件上用 `replace_in_file` 追加节/更新索引。

关键决策与权衡：

1. **v1 保留**：v1 含手动粘贴的元昊纠偏追记与已产出的说明，是溯源链一环；v2 作为权威全量转录，双份并存并在索引中写明映射关系，避免「只留最新」造成证据断链。
2. **转录一次性**：1.9MB / 111 轮 JSON 一次抽取成单个 md，避免重复读盘；解包与抽取均为只读 + 复制。
3. **件号红旗最高优先级**：用户尾条「件号跟我们之前找的不一样呀」直接冲击刚起草的 `PI-ATS-20261109-IN01`（用 7535891、价格 PENDING、未发）。处理方式为**不臆测客户新件号、不自动改 PI**：若 v2 转录中给出新件号则原样照录并标轮次，否则明确标「待核」；只在内部档案与索引登记红旗。
4. **避免技术债**：沿用 `00_蒸馏总报告.md` 的 §编号骨架、v1 目录命名惯例、蒸馏稿范本 `02_意大利石料询盘_客户背调.md` 与客户档案范本 `02_客户_Fabian_Mercado_哥伦比亚.md`。

性能与可靠性：转录 O(n) 一次遍历、空间与正文等长；md 手改（禁止脚本改字）；落盘后回读断言复核（PENDING 计数、双转录路径、PI 未被改动）。

## 实现要点（防回归）

- `feedback_no_script_edits`：所有 md 增删改一律 `replace_in_file`/`write_to_file`；脚本只做解包、转录、实测。
- `feedback_buyer_identity_no_osint`：OSINT 推断的买家身份字段只进内部研究、标「推断·待核」，绝不写进 PI/签署区；PI 买家区地址仍待买家提供后回填。
- 底牌未锁绝不报价 + `feedback_amount_render_assertion`：PI 维持 PENDING 黄底，**件号未决前不锁价、不外发**；不回头改任何已发件。
- 数据可信度分级：USER 发言为口径真源；MODEL 联网/OSINT 产出为待核查草稿；数值/日期原样照录并标轮次；转录底稿为忠实转录，错误以追记/复核段为准，不改写。
- 影响半径控制：v1 目录文件不删不改（仅总报告 §七 与蒸馏稿/客户档案做追加）；原 zip 不动；`11_单据/ATS_Prashant_20261109/` 内 PI 与情报文档不修改，仅在索引与交付说明中增加红旗提示。

## 架构与目录结构

沿用既有三处落点，新增/修改文件如下：

```
00_Inbox/
├── drive-download-20261109T033149Z-1-001.zip          # [保留不动] 原始 zip
├── GoogleAIStudio_20261109_印度Prashant背调/           # [保留] v1 原始件+94轮转录+手动追记，不改
└── GoogleAIStudio_20261109_印度Prashant背调_v2/        # [NEW] 新 zip 全量解包，避免同名覆盖 v1
    ├── 买家背调与采购情报分析                         # [NEW] 111 轮 JSON 原件（无扩展名，原样）
    ├── *.png（6 张：WhatsApp 2 / 微信 3 / image* 2）   # [NEW] 原始截图原样保留
    ├── 00_索引.md                                     # [NEW] v1/v2 双转录映射 + 11-09 增量摘要 + 溯源指引 + 件号红旗
    └── _extracted/买家背调与采购情报分析.md            # [NEW] aistudio_extract.py 抽 111 轮忠实全量转录

03_distilled/
├── AIStudio对话蒸馏/
│   ├── 06_印度买家Prashant_背调与采购情报.md           # [MODIFY] §一 主题索引扩至 111 轮/时间线至 11-09 11:26；新增 §九 续集（v2）增量（元昊原生纠偏、PI 起草、件号差异）；手动追记标注「已获 v2 原生佐证」；§六 待核清单增「7535891 vs 客户新件号待核」
│   └── 00_蒸馏总报告.md                               # [MODIFY] §七 追加规模/结论增量，注明 v2 权威全量、v1 保留，点出件号红旗影响未发 PI
└── 02_客户/
    └── 02_客户_Prashant_Phadatare_印度.md             # [MODIFY] 加「⚠ 件号待核：11-09 11:22 用户称件号与先前不一致，PI 锁定前须确认正确 OEM 件号」+ PI 已起草（PENDING 未发）备注；索引同步

tools/aistudio_extract.py                              # [复用不改] 现成抽取工具
11_单据/ATS_Prashant_20261109/PI-ATS-20261109-IN01_*.xlsx  # [只读复核] 不修改；复核仍 PENDING、未发
```

## Agent Extensions

### Skill

- **distill**
- Purpose：把 v2 导出新增轮次（元昊纠偏原生佐证、PI 起草上下文、件号不一致议题）按「带轮次标注、来源分级」的知识蒸馏规范落到 `03_distilled/`。
- Expected outcome：`06_印度买家Prashant_背调与采购情报.md` 完成 §一 索引扩展、§九 续集增量、§六 件号待核登记，且全部结论可回溯到 v2 转录轮次。
- **customer-profile-standard**
- Purpose：按四类必含 + 十一节骨架 + 命名/索引同步规范更新客户档案，并跑 `scripts/profile_lint.py` 体检。
- Expected outcome：`02_客户_Prashant_Phadatare_印度.md` 新增件号待核红旗与 PI PENDING 备注，客户唯一入口不重复建档、索引同步、体检通过。