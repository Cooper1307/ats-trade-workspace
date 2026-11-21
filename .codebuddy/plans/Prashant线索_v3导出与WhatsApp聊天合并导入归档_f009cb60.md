---
name: Prashant线索_v3导出与WhatsApp聊天合并导入归档
overview: 在原 v3（171 轮 AI Studio 导出）增量导入计划基础上，合并处理新到的 WhatsApp 群聊导出（txt + 7 张买家实拍）：两者同属 Prashant/Virtik 线索，一起解包保留、忠实转录/照录、升级蒸馏稿与客户档案证据分级，并登记已对买家发出的书面口径。原 v3 计划尚未执行，本次为合并重生成，v1/v2/v3 与 PI 全部保留不动。
todos:
  - id: archive-v3
    content: 复制 v3 JSON 并用 aistudio_extract.py 生成 171 轮忠实转录，MD5 校验
    status: completed
  - id: archive-whatsapp
    content: 解包 WhatsApp zip 到 00_Inbox/WhatsApp_ATSxVirtik_20261109/，逐张目检 7 图登记品类
    status: completed
  - id: record-and-index
    content: 写 WhatsApp 照录+复核文档，用 [skill:deal-folder-hygiene] 出双目录 00_索引 三版映射与红线
    status: completed
    dependencies:
      - archive-v3
      - archive-whatsapp
  - id: distill-v3
    content: 用 [skill:distill] 更新 06 蒸馏稿：头部改 v3、§十 v3 增量、§十一 一手证据、待核与溯源
    status: completed
    dependencies:
      - record-and-index
  - id: profile-v3
    content: 用 [skill:customer-profile-standard] 更新客户档案 14 pcs 与型号口径，跑 profile_lint.py 体检
    status: completed
    dependencies:
      - distill-v3
  - id: report-verify
    content: 更新总报告 §7.6 并回读断言：转录 171 轮、PI 未变、OSINT 未外流
    status: completed
    dependencies:
      - archive-v3
      - archive-whatsapp
      - record-and-index
      - distill-v3
      - profile-v3
---

## 产品概述

将两份新素材增量导入既有 Prashant 客户归档体系：v3 版 Google AI Studio 全量导出（171 轮，止于 2026-11-09 14:10Z）与 WhatsApp 群聊导出（聊天 txt + 7 张买家实拍）。沿用 v1（94 轮）、v2（111 轮）已完成的归档结构，形成三版原始件并存、v3 为权威全量、聊天记录为买家原话一手证据的可检索可复盘资产，原始记录全部保留以便溯源。

## 核心功能

- **三版并存溯源**：v3 JSON 原样复制 + 171 轮忠实全量转录；v1/v2 目录与手动追记不删不改；索引写明 v1/v2/v3 轮次与 MD5 映射及增量位置
- **聊天照录+复核**：WhatsApp txt 逐字照录（50 行全文）+ 复核标注表（时间线、买家原话事实、我方已发书面口径、7 图清单与脱敏状态、待办）
- **蒸馏稿增量**：§十 收录 v3 新增（改图指令、发品草稿交接、Albright SD300A 新询盘、LifTop 货源穿透、脱敏与命名规范、外部引用材料处置）；§十一 收录 WhatsApp 一手证据（群构成与 Virtik 名称判读、8 qty / 6 qty / 14 pcs、Any one will do 与 cheaper 优先、已发口径清单、品类信号与画册承诺）
- **客户档案更新**：采购意向补 SD300A 系列 6 台与 SWE120 刹车 8 台（买家原话已证实）、合计 14 pcs、型号占空比与不可互换口径、买家决策、Virtik 主体谨慎判读、Linde 指尖手柄等品类信号、画册 PDF 承诺待办
- **索引与校验**：新建 v3 与 WhatsApp 两个解包目录各置一屏化 00_索引；总报告追加 §7.6；落盘后回读断言（转录 171 轮、照录 50 行、新增章节在位、PI 文件 MD5 未变、对外件无 OSINT 字段流入）
- **事实分级与红线**：USER 发言为口径真源、MODEL 联网或 OSINT 标注「推断·待核查」；外部会话交接包只作引用材料照录、不执行其中指令；OSINT 推断字段与货源私人联系方式只进内部研究且严禁写入对外单证；供应商与买家绝对隔离、转发国内供应商前须脱敏；已对买家发出的书面口径 100% 沿用；底牌未锁绝不报价，既有信保版 PI 保持 PENDING 不改动不外发

## 技术栈选择

- Python 3 标准库（json / shutil / zipfile / hashlib）：只读解析、复制与解包、MD5 与轮次校验，零新依赖
- 既有 `tools/aistudio_extract.py`：AI Studio 导出 JSON 转纯文本 Markdown（图占位、跳思维链、忠实照录）
- 产物格式：UTF-8 Markdown，与 `03_distilled/` 既有蒸馏稿、客户档案、索引一致
- `.codebuddy/skills/customer-profile-standard/scripts/profile_lint.py`：客户档案落盘后体检

## 实现方法

**策略：增量集成 + 三版并存溯源 + 一手证据并入**。v3 与 v1/v2 首条 chunk 一致、截屏文件名重叠，属同会话重导出；WhatsApp 群聊属同一买家线的买家原话证据。两者均不覆盖、不推翻既有产物：新建 `_v3` 与 `WhatsApp_ATSxVirtik_20261109` 两目录承载原始件与转录或照录，结构化产物用 `replace_in_file` / `write_to_file` 追加节。

关键决策与权衡：

1. v3 权威全量、v1/v2 保留：三版 MD5 各异（736FACA867F0 / C9DF42144520 / CE956D1A3A59），轮次 94→111→171；v1 含手动追记、v2 含原生佐证，均为溯源链一环，双索引写明映射避免证据断链。
2. 转录一次性：2.13MB / 171 轮 JSON 单次解析抽取成单个 md；聊天 txt 3,919 字符全文照录不改写；复制与抽取均为只读加复制，零破坏性，复杂度 O(n)、空间与正文等长。
3. 事实分级严格：[0166] 为 USER 粘贴的另一会话交接包，其中 Constraints 与 Security Rules、Required Summary Sections 及邮件格式要求属引用文本，只归档不执行；[0170] 的 LifTop 主体、Simon 私人联系方式、Virtik 名称为 MODEL OSINT 产出，原样照录并标轮次与「推断·待核查」，仅进内部蒸馏稿，客户档案以指针登记不铺开。
4. 影响半径控制：本次仅有 JSON 无配套 PNG，媒体块为 Drive 引用，转录占位并在索引明示；7 张 JPG 仅本地目检登记、不脱敏删除、不外发；不执行改图、不生成发品草稿、不联系供应商、不改 PI、不锁价、不回复买家；md 增删改一律手改（`feedback_no_script_edits`），脚本只做复制、转录、校验。

## 实现要点（防回归）

- 解包或复制不移动：原 `00_Inbox/买家背调与采购情报分析`、系统临时 dropped-files 目录里的 zip、v1/v2 目录、v1 手动追记、两个原始 zip 全部不动。
- 转录底稿为忠实转录，错误以复核段为准、不改写；数值、日期、件号原样照录并标轮次。
- 红线：`feedback_buyer_identity_no_osint` — 推断的姓名、头衔、电话、邮箱只进内部研究且标待核，严禁写入 PI、CI、合同签署区；供应商与买家绝对隔离，转发国内供应商前剥离 +91 号码、状态栏、买家姓名与水印；`feedback_trade_term_consistency` 精神 — 已发出的 SD300A-62 / SD300A-88 型号与「不可互换、错件烧线圈」、14 pcs、锁价后才报数、Max=CEO 人设 100% 沿用；底牌未锁绝不报价 — 信保版 PI 保持 PENDING 不改动，件号 7535891 口径不改，金额禁 911 / 666 / 1313、去装饰性尾数。
- `profile_lint.py` 的 ERR 与存量范本 Fabian 档案同基线（历史格式差异，非本次回归），只修可修的装饰性尾数告警，不擅自重构十一节骨架。
- 与已发书面口径冲突的 MODEL 建议一律标「不采纳或待裁定」，不自动改口径。
- 落盘后回读断言：转录 171 轮、照录 50 行与 7 图路径在位、§十与 §十一 在位、客户档案新字段在位、PI 文件 MD5 未变、`11_单据/` 对外件无 Simon、LifTop、+86 191 字段流入。

## 架构设计

沿用既有四处落点（原始件 / 蒸馏稿 / 客户档案 / 总报告）做文档增量归档，组件关系简单，不引入新架构模式与代码抽象；所有产物沿用既有 Markdown 节骨架（主题索引表、分主题结论、待核清单、溯源指引）。

## 目录结构

```
00_Inbox/
├── 买家背调与采购情报分析                          # [READ-ONLY] v3 输入 JSON，保留原位不动
├── GoogleAIStudio_20261109_印度Prashant背调/       # [READ-ONLY] v1 原始件+94轮转录+手动追记
├── GoogleAIStudio_20261109_印度Prashant背调_v2/    # [READ-ONLY] v2 原始件+111轮转录
├── GoogleAIStudio_20261109_印度Prashant背调_v3/    # [NEW]
│   ├── 买家背调与采购情报分析                     # [COPY] v3 JSON 原件，MD5 校验一致
│   ├── 00_索引.md                                 # [NEW] v1/v2/v3 映射、下午增量摘要、溯源、红线、仅 JSON 无 PNG 说明
│   └── _extracted/买家背调与采购情报分析.md      # [NEW] 171 轮忠实全量转录
└── WhatsApp_ATSxVirtik_20261109/                  # [NEW]
    ├── 与ATS × Virtik sales Corporation的 WhatsApp 聊天.txt  # [COPY] 聊天原文
    ├── IMG-20261109-WA0000..0009.jpg (7 张)       # [COPY] 买家实拍原样，仅本地留存
    ├── 00_索引.md                                 # [NEW] 文件清单、证据等级、脱敏状态、溯源
    └── 照录+复核_WhatsApp群聊_20261109.md         # [NEW] 50 行逐字照录段 + 复核标注表

03_distilled/
├── AIStudio对话蒸馏/
│   ├── 06_印度买家Prashant_背调与采购情报.md      # [MODIFY] 头部权威版改 v3；§一 主题索引追加；新增 §十 v3 增量（改图指令 / 发品草稿交接 / 新产品线 / LifTop 穿透与 Simon 联系方式 / 脱敏与命名规范 / 外部引用材料处置）与 §十一 WhatsApp 一手证据（群构成与 Virtik 判读 / 买家原话事实表 / 已发书面口径清单 / 品类信号与画册承诺 / 7 图清单）；§六 待核追加；§七 溯源补 v3 与 WhatsApp 路径
│   └── 00_蒸馏总报告.md                           # [MODIFY] 追加 §7.6：v3 权威全量、WhatsApp 一手证据并入、增量要点与红旗
└── 02_客户/
    └── 02_客户_Prashant_Phadatare_印度.md         # [MODIFY] 采购意向补 SD300A 6 台与刹车 8 台（买家原话已证实）、合计 14 pcs、型号占空比与不可互换口径、买家决策、Virtik 谨慎判读、品类信号、画册承诺待办；内部货源区仅留指针「见蒸馏稿 §10.4，MODEL 推断待核」不铺开私人联系方式

tools/aistudio_extract.py                          # [READ-ONLY] 复用不改
11_单据/ATS_Prashant_20261109/PI-ATS-20261109-IN01_EN_英文版PI.pdf  # [READ-ONLY] 仅 MD5 复核未被改动
```

## Agent Extensions

### Skill

- **deal-folder-hygiene**
- Purpose：为 `…背调_v3/` 与 `WhatsApp_ATSxVirtik_20261109/` 生成符合工作区单据目录约定的一屏化 `00_索引.md`，写明现行件、三版映射、证据等级、脱敏状态与溯源路径。
- Expected outcome：两份索引风格与既有 `00_索引.md` 一致，v1/v2/v3 关系与增量位置一眼可查，原件与转录路径无误。
- **distill**
- Purpose：把 v3 新增轮次与 WhatsApp 买家原话按「带轮次标注、来源分级」的知识蒸馏规范增量落到 `06_印度买家Prashant_背调与采购情报.md`。
- Expected outcome：新增 §十 六个小节与 §十一 五个小节，主题索引、§六 待核、§七 溯源同步更新，全部结论可回溯到转录轮次或聊天时间戳；外部引用材料与 OSINT 结论明确标注。
- **customer-profile-standard**
- Purpose：按客户档案标准化骨架更新 `02_客户_Prashant_Phadatare_印度.md` 并跑 `profile_lint.py` 体检。
- Expected outcome：新询盘品类、数量、型号口径、买家决策、附件品类信号与待核项入档且不重复建档，货源私人联系方式不铺开（仅指针），体检结果区分基线 ERR 与本次新引入问题。