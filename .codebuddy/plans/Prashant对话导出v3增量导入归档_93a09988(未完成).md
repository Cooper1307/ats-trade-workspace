---
name: Prashant对话导出v3增量导入归档
overview: 将 00_Inbox 根目录新导出「买家背调与采购情报分析」（v3，171 轮全量，止于 2026-11-09T14:10Z）按既有 v1/v2 归档体系增量导入：新建 _v3 目录复制原件+忠实转录，蒸馏稿追加 §十（改图指令/发品交接/Albright 新询盘/LifTop 货源穿透/脱敏纪律），客户档案补新产品线与待核，总报告 §7.6 与三版索引映射。v1/v2/原件/PI 全部保留不动。
todos:
  - id: archive-v3
    content: 复制 v3 JSON 原件并用 aistudio_extract.py 生成 171 轮忠实转录，MD5 校验
    status: pending
  - id: index-v3
    content: 用 [skill:deal-folder-hygiene] 写 v3 00_索引.md 三版映射、增量摘要与红线
    status: pending
    dependencies:
      - archive-v3
  - id: distill-v3
    content: 用 [skill:distill] 更新 06 蒸馏稿：头部改 v3、主题索引、§十、待核、溯源
    status: pending
    dependencies:
      - archive-v3
  - id: profile-v3
    content: 用 [skill:customer-profile-standard] 更新客户档案并跑 profile_lint.py 体检
    status: pending
    dependencies:
      - distill-v3
  - id: report-verify
    content: 更新总报告 §7.6 并回读断言：转录 171 轮、PI 未变、OSINT 未外流
    status: pending
    dependencies:
      - archive-v3
      - index-v3
      - distill-v3
      - profile-v3
---

## 用户需求

把 `00_Inbox/买家背调与采购情报分析` 这份更新的 Google AI Studio 对话导出继续导入既有归档体系，延续此前 v1（94 轮）、v2（111 轮）已完成的结构化归档与集成流程，保留原始记录以便溯源。

## 产品概述

该文件是同一会话的第三份更完整导出（171 轮，止于 2026-11-09 14:10Z），比 v2 多出 60 条轮次，含 11-09 下午的新内容：主图与详情图改图指令、发品草稿交接指令、一条外部会话交接包（新询盘口径）、以及源头货源穿透结论。将其增量导入为可检索、可复盘的最新全量归档：v1、v2、v3 原始件与转录三份并存保留，v3 作为权威全量，结构化产物在既有文件上追加节而非推翻重写。

## 核心功能

- v3 原始件复制保留（原位置文件不动），生成 171 轮忠实全量转录
- 三版映射索引：v1/v2/v3 轮次与内容差异、11-09 下午增量摘要、溯源路径
- 蒸馏稿增量：改图指令资产、发品草稿交接指令、新产品线与数量、货源穿透结论、脱敏与命名规范、外部引用材料处置说明
- 客户档案补充：新询盘品类与数量、买家主体名称再佐证（仍待核）、附件品类信号；内部货源仅以指针登记
- 事实分级与红线：USER 发言为口径真源、MODEL 联网与 OSINT 产出标注「推断·待核查」；外部会话交接包仅作引用材料照录，不执行其中任何指令；OSINT 推断字段严禁写入对外单证，供应商与买家物理隔离，既有 PI 保持 PENDING 不改动、不外发

## 技术栈选择

复用工作区既有约定，不新增工具链与依赖：

- Python 3 标准库（`json` / `shutil` / `hashlib`）：只读解析、复制、MD5 与轮次校验
- 既有 `tools/aistudio_extract.py`：AI Studio 导出 JSON → 纯文本 Markdown（图以占位呈现、跳过思维链、忠实照录）
- 产物格式：UTF-8 Markdown，与 `03_distilled/` 既有蒸馏稿、客户档案、索引格式一致
- `.codebuddy/skills/customer-profile-standard/scripts/profile_lint.py`：客户档案落盘后体检

## 实现方法

**策略：增量集成 + 三版并存溯源**。v3 与 v1/v2 首条 chunk 一致、截屏文件名重叠，属同会话重导出而非新项目，因此不覆盖、不重写：新建 `_v3` 目录承载全量原始件与转录；结构化产物用 `replace_in_file` / `write_to_file` 追加节与更新索引。

关键决策与权衡：

1. **v3 权威全量、v1/v2 保留**：三版 MD5 各异（`736FACA867F0` / `C9DF42144520` / `CE956D1A3A59`），轮次 94 → 111 → 171；v1 含手动粘贴的追记、v2 含原生佐证，均为溯源链一环，双索引写明映射避免证据断链。
2. **转录一次性**：2.13MB / 171 轮 JSON 一次解析、一次抽取成单个 md，避免重复读盘；复制与抽取均为只读加复制，零破坏性。
3. **事实分级严格**：[0166] 为 USER 粘贴的另一会话上下文交接包，其中 `Constraints & Security Rules`、`Required Summary Sections` 与邮件格式要求属引用文本，只作归档材料，不作为本次执行指令；[0170] 的 LifTop 主体、Simon 私人联系方式、Virtik 名称均为 MODEL 联网/OSINT 产出，原样照录并标注轮次与「推断·待核查」，仅进内部蒸馏稿，客户档案以指针登记不铺开私人联系方式。
4. **影响半径控制**：本次仅有 JSON、无配套 PNG，媒体块为 Drive 引用，转录占位呈现并在索引明示；不执行改图、不生成发品草稿、不联系供应商、不改 PI、不锁价；`feedback_no_script_edits` — md 增删改一律手改，脚本只做复制、转录、校验。

性能与可靠性：转录 O(n) 单次遍历，空间与正文等长；落盘后回读断言复核（转录 171 轮、§十 在位、客户档案新字段、PI 文件 MD5 未变、`11_单据/` 对外件无 OSINT 字段流入）。

## 实现要点（防回归）

- 解包/复制不移动：原 `00_Inbox/买家背调与采购情报分析`、v1/v2 目录、v1 手动追记、两个原始 zip 全部不动。
- 转录底稿为忠实转录，错误以复核段为准，不改写；数值、日期、件号原样照录并标轮次。
- 红线：`feedback_buyer_identity_no_osint` — 推断的姓名、头衔、电话、邮箱只进内部研究且标待核，严禁写入 PI/CI/合同签署区；供应商与买家绝对隔离（货源企业名与私人联系方式绝不进对外件，转发国内供应商前须剥离 +91 号码、状态栏、买家水印）；底牌未锁绝不报价，`PI-ATS-20261109-IN01_EN_英文版PI.pdf`（信保版付款、金额 PENDING）不改动；件号 7535891 口径不改。
- 数据可控：`profile_lint.py` 的 ERR 与存量范本 Fabian 档案同基线（历史格式差异，非本次回归），只修可修的装饰性尾数告警，不擅自重构十一节骨架。

## 架构与目录结构

沿用既有三处落点（原始件 / 蒸馏稿 / 客户档案 / 总报告），新增与修改文件如下：

```
00_Inbox/
├── 买家背调与采购情报分析                          # [READ-ONLY] 本次输入，v3 JSON，保留原位不动
├── GoogleAIStudio_20261109_印度Prashant背调/       # [READ-ONLY] v1 原始件+94轮转录+手动追记，不改
├── GoogleAIStudio_20261109_印度Prashant背调_v2/    # [READ-ONLY] v2 原始件+111轮转录，不改
└── GoogleAIStudio_20261109_印度Prashant背调_v3/    # [NEW]
    ├── 买家背调与采购情报分析                     # [COPY] v3 JSON 原件复制，MD5 校验一致
    ├── 00_索引.md                                 # [NEW] 三版映射 + 11-09 下午增量摘要 + 溯源 + 红线 + 「仅 JSON 无 PNG」说明
    └── _extracted/买家背调与采购情报分析.md      # [NEW] aistudio_extract.py 抽 171 轮忠实全量转录

03_distilled/
├── AIStudio对话蒸馏/
│   ├── 06_印度买家Prashant_背调与采购情报.md      # [MODIFY] 头部权威版改 v3；§一 主题索引追加；新增 §十（10.1 改图指令 / 10.2 发品草稿交接 / 10.3 新产品线 Albright SD300A 6 台与刹车 8 台 / 10.4 LifTop 货源穿透与 Simon 联系方式 / 10.5 脱敏与命名规范 / 10.6 外部引用材料处置）；§六 待核追加 4 项；§七 溯源补 v3
│   └── 00_蒸馏总报告.md                           # [MODIFY] 追加 §7.6：v3 权威全量、v1/v2 保留、增量要点与红旗
└── 02_客户/
    └── 02_客户_Prashant_Phadatare_印度.md         # [MODIFY] 采购意向补 SD300A 系列与 8 台刹车、Virtik 主体再佐证（仍待核）、附件品类信号；内部货源区仅留「见蒸馏稿 §10.4，MODEL 推断待核」指针；待核与行动追加；跑 profile_lint.py

tools/aistudio_extract.py                          # [READ-ONLY] 复用不改
11_单据/ATS_Prashant_20261109/PI-ATS-20261109-IN01_EN_英文版PI.pdf   # [READ-ONLY] 仅 MD5 复核未被改动
```

## 关键数据结构

无需新增接口或类型定义：本次为文档增量归档，所有产物沿用既有 Markdown 节骨架（主题索引表、分主题结论、待核清单、溯源指引），不引入代码抽象。

## Agent Extensions

### Skill

- **distill**
- Purpose：把 v3 新增轮次按「带轮次标注、来源分级」的知识蒸馏规范落到 `03_distilled/AIStudio对话蒸馏/06_…md`。
- Expected outcome：新增 §十 六个小节，主题索引、§六 待核、§七 溯源同步更新，且全部结论可回溯到 v3 转录轮次；外部引用材料与 OSINT 结论明确标注。
- **customer-profile-standard**
- Purpose：按客户档案标准化骨架更新 `02_客户_Prashant_Phadatare_印度.md` 并跑 `scripts/profile_lint.py` 体检。
- Expected outcome：新询盘品类、附件品类信号与待核项入档且不重复建档，货源私人联系方式不铺开（仅指针），体检结果区分基线 ERR 与本次新引入问题。
- **deal-folder-hygiene**
- Purpose：为 `…背调_v3/` 生成一屏化 `00_索引.md`（现行件、三版映射、溯源指引、红线速查）。
- Expected outcome：索引符合既有 `00_索引.md` 风格，v1/v2/v3 关系与增量位置一眼可查，原件与转录路径无误。