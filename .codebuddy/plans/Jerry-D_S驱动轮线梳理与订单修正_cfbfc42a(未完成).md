---
name: Jerry-D&S驱动轮线梳理与订单修正
overview: 把 Jerry（D&S Car Wash）线的四份素材提炼为一条可追溯时间线，逐字照录新建素材，回写档案与主数据；同时产出「平台订单修正 + 英文回信」的可执行方案（含 5 条待答、供应商口径、价格 hold、tooling 条款二选一）。
todos:
  - id: archive-paste
    content: 按照录协议落盘 Jerry 回信与 TA 订单页，附四类复核标注
    status: pending
  - id: extract-timeline
    content: 解析 Branch 对话导出 121 段，产出 Jerry 线时间线与价格演进
    status: pending
  - id: photo-desensitize
    content: 从汽车行业业绩 PDF 抽同类件照并脱敏，过 lint 出可外发图
    status: pending
  - id: sync-records
    content: 回写 05 档、ats_master、单据索引与记忆，旧口径移入已作废小节
    status: pending
    dependencies:
      - archive-paste
      - extract-timeline
  - id: deal-index
    content: 建 DS_CarWash 一屏化索引，标明 921.20 与 921.00 差额来源
    status: pending
    dependencies:
      - sync-records
  - id: draft-reply
    content: 起草英文回信逐条答五问，附中文对照与发送前检查表
    status: pending
    dependencies:
      - sync-records
      - photo-desensitize
  - id: order-fix-sheet
    content: 出订单修正执行单：改前改后对照、备注新全文、后台步骤
    status: pending
    dependencies:
      - sync-records
  - id: gate-check
    content: 跑金额断言、copy_lint、脱敏与厂名零命中，出待批清单
    status: pending
    dependencies:
      - draft-reply
      - order-fix-sheet
---

## 用户需求

把 Jerry（美国 D&S Car Wash）这条线的散落素材收口成一套可追溯的记录，并给出「今天该干什么」的执行方案。

## 产品概述

一条 Deal 线从「素材散落 + 档案口径滞后」变为「单人可复述、可直接执行」：素材逐字留痕、时间线可回溯、现行事实唯一、对客动作有稿可发。

## 核心功能

- **粘贴内容全量留存**：Jerry 2026-10-31 的回信（含签名块）与阿里 TA 订单详情页纯文本，逐字照录落盘，单独一节写复核结论，不改一字、不合并进正文。
- **素材提炼**：从两份 Google AI Studio 对话导出中抽 Jerry 线全部有效信息（121 段），输出「日期—事件—证据出处—状态」时间线与价格演进（42.65/285 → 926.20 系列 → 921.00）。
- **进度对齐**：一页看清「已定 / 未定 / 已废」三态，指出当前卡点＝订单备注仍是旧版、金额差 0.20、五条确认未答。
- **事实统一**：头衔（Chief Innovation Officer）、电话（座机 671-9904 / 手机 253-1182）、报价口径（DAP 921.00、运费 294.80、有效期 11-03、汇率带 ±2.0%）统一到现行字段；旧值保留在独立「已作废口径」小节，单独存放、不干扰阅读。
- **对外动作成稿**：一份英文回信草稿（逐条答 Jerry 五问，不报厂名、附脱敏同类件照），一份订单修正执行单（改前改后对照、备注全文、后台操作步骤）。
- **风险边界**：汇率不动（实测仅 −0.09%，未越 ±2.0% 带）；供应商只讲工艺不点名；所有外发件在批准前不出门。

## 视觉与阅读效果

全部为文档类产出。时间线用表格横向铺开，三态用标记区分；回信稿左侧英文、右侧中文对照，顶部一张发送前检查表（收件人、主题、金额、附件、承诺项），扫一眼即可判断能否发。

## 技术选型

沿用工作区既有形态：Markdown 落盘 + Python 只读解析 + 既有校验脚本。不引入新工具链。

- 解析：`json`（AI Studio 导出结构 `chunkedPrompt.chunks[{text, role, createTime}]`）、`email` 标准库（eml 头与正文）、`fitz`（PyMuPDF，PDF 抽图与取字）
- 校验：`.codebuddy/skills/plain-idiomatic-copy/scripts/copy_lint.py`、`.codebuddy/skills/asset-desensitization-preflight/scripts/desensitization_lint.py`
- 汇率：`.codebuddy/skills/fx-chinamoney/scripts/fetch_ccpr.py`（已实测，10-19 6.7208 → 11-02 6.7146，−0.09%，带内）

## 实现方案

分三层推进，先留痕、再提炼、后对外。

**第一层 留痕（不可反悔层）**：把用户本次粘贴的两段文本按 `feedback_save_long_material.md` 协议落盘——上半部逐字照录（去掉外层花括号与「——」引语壳，保留全部换行与排版），下半部独立「复核标注」节，写四类结论：与 `03_distilled` 主数据的冲突、与已发单证的冲突、可执行待办、对外承诺风险。每条结论前挂 `[建议]`。

**第二层 提炼（只读解析，不改原始素材）**：只解析 `Branch of ...`（13,517,198 B，382 chunks，10-10T12:53Z → 10-19T03:00Z，Jerry 相关 121 段）作为主线；`RFQ开发3＆Caio-...`（3,785,779 B，Jerry 相关仅 1 段）只取 Caio 线一句话背景，不重复抽取。按 keyword 过滤（jerry / canfield / 16whl001 / 洗车 / drive wheel / d&s / dscarwash / 42.65 / 34.85 / 921 / 博盛 / polyurethane）后按 `createTime` 排序，压缩为「时间点—我方动作—客户反应—产出物/文件」四列。注意导出里 model 段多为分析与自述，事实以 user 段与落盘文件为准，推断内容标「AI 推断」。

**第三层 收口（改档案 + 出对外稿）**：以 v1.2 报价单 PDF（已读全文）为唯一金额真源，回写 05 档与主数据；订单备注按 Jerry 要求重写为 626.20 + 294.80 = 921.00 并补齐 tooling 条款；回信逐条对位五问。

**关键决策与取舍**

- 汇率不涨价：报价单自带 `±2.0% band (6.5864–6.8552)` 唯一条款，实测在带内，若以汇率开口等于自证条款失效，且正卡买家付款窗口；改为「hold 期锚点 + 引条款原文不动数字」，风险敞口约 ¥4。
- 供应商不点名：用 `our qualified PU casting partner` 表述，附脱敏同类件照；照片来源只能从 `汽车行业业绩.pdf` 抽图后抹除厂标/客户名/商密标，抽不到合格图则退回「先给图纸 Note 对照 + 待补实拍」，不等图改稿。
- tooling 条款二选一并写死：PDF 内「500 pcs 全额抵扣」与「300 pcs 退 $100」并存，回信只能给一个版本（建议阶梯式：300 pcs 抵 $100、500 pcs 抵余下 $185），并在订单备注与回信中使用完全相同的字符串。
- 订单走后台改单保号（用户已确认可改金额），不取消重开，保住 RFQ 归因与订单号。

## 实现要点

- 金额一致性硬断言：`626.20 + 294.80 = 921.00`；三个载体（回信、订单备注、PDF/索引说明）金额逐字一致；平台现价 921.20 与 PI 921.00 的 0.20 差额必须在执行单里显式写出并只改一次。
- 订单号两值（页面 ...28112 / 导出 ...28100）不合并、不猜断，执行单里并列标注「登录后台以后台显示为准」。
- 档案改动只增不减：旧口径不删，移入「已作废口径」小节，正文现行字段只留一套，避免同一页出现两个数字。
- 照录节一字不动、带行号便于引用；提炼节与照录节物理分离，不互相污染。
- 外发件出厂前过 `copy_lint.py`（词数/长句/禁用词/零尾/术语混用）与脱敏 lint（err 级命中即不得外发）；回信控制在 250 词内、单句 ≤25 词，不用 emoji。
- 全程不动 `00_Inbox` 原始素材与 eml 原件；不向买家披露上海博盛名称；不替公司承诺未获书面确认的事项（$185 抵扣、发票类型、工厂产能）。

## 架构设计

三层单向流动，下游只读上游，不回写：

```mermaid
graph LR
  A[原始素材<br/>两份 AI Studio JSON<br/>Jerry eml<br/>报价单 PDF v1.2] --> B[留痕层<br/>00_Inbox 照录与复核]
  A --> C[提炼层<br/>时间线与进度]
  B --> D[收口层<br/>05 档 / ats_master / 索引 / 记忆]
  C --> D
  D --> E[对外层<br/>回信稿 + 订单修正执行单 + 脱敏图]
  E --> F{用户批准}
  F -->|批准| G[后台改单 / 发信]
  F -->|驳回| E
```

## 目录结构

```
d:/MyData/projects/01-活跃项目/07_外贸业务/
├── 00_Inbox/
│   ├── 20261102_Jerry回信与阿里TA订单详情_照录.md        # [NEW] 双层结构：上半逐字照录（Jerry 2026-10-31 邮件全文含签名块、阿里订单详情页纯文本），下半「复核标注」四类结论。行号可引用，不改一字。
│   └── 20261102_Jerry线_素材提炼与时间线.md              # [NEW] 从 Branch 那份 JSON 抽 121 段压缩成时间线表（时间/我方动作/客户反应/证据出处/状态）；附价格演进链、五条待答、三态清单、AI 推断标注。
├── 03_distilled/
│   ├── ATS业务交接档案/
│   │   └── 05_业务交接_20261019_美国DS驱动轮议价成交与供应商归档.md   # [MODIFY] §一 客户档改头衔/双电话/邮箱并注明来源；§2.1 报价台账改 v1.2（DAP 921.00、运费 294.80、有效期 11-03、Tier2 36.98/34.85）；新增「已作废口径」小节收纳 CIO/前 COO、626.20 FOB、891.20/265 旧值；新增 10-31 买家回信与五条待答。
│   └── data/ats_master.json                             # [MODIFY] active_deals[DEAL-DS-DW100]：customer_contact 改 Chief Innovation Officer + 座机/手机；新增 buyer_reply_20261031、ta_order（id/921.20/unpay/28 自然日/服务费 27.64）字段；旧值收进 legacy 字段。
├── 11_单据/
│   ├── 00_索引.md                                       # [MODIFY] L18 补 TA 订单状态与 921.00 口径；L55 把「首年 100 台」改为「100 pcs 档」，与 PDF 表述对齐。
│   └── DS_CarWash/00_索引_README.md                     # [NEW] Deal 一屏化索引：真源（报价单/PI v1.2）、外发件、内部现行件、历史去向；标明 921.20 与 921.00 的差额来源。
├── 10_对外交付/D&S_DriveWheel_ATS-DW100-280/
│   ├── 回信_Jerry_五条确认_v1_20261102.md               # [NEW] 英文回信（≤250 词，逐条答五问：备注已改/交期自定金起算/供应商只讲工艺+附脱敏图/技术基线四项证书/价格 hold 至订单修正后 7 天并引汇率条款原文）+ 中文对照 + 发送前检查表。
│   └── 订单修正执行单_20261102.md                       # [NEW] 改前改后对照（921.20→921.00、备注 v1.1→新全文）、后台操作步骤、待核项（订单号两值、tooling 条款单选）、改完需同步的载体清单。
└── 01_原始素材/D&S驱动轮_16WHL001图纸与模型/
    └── 外发同类件照片_20261102/                          # [NEW] 从「汽车行业业绩.pdf」抽出的包胶轮实拍，抹除厂标/客户名/商密标后另存；README 记来源页码、处理动作、lint 结果、可外发判定。
```

## 校验门禁

- 数值：`626.20 + 294.80 = 921.00`；三个载体金额字符串一致；禁 911/666 类禁忌数字复查。
- 文案：`copy_lint.py` 零 err；回信无 emoji、无 `.00` 装饰零尾（会计金额沿用单证原文者除外并注明）。
- 脱敏：`desensitization_lint.py` 零 err；图片无厂标、无客户名、无二维码、无 EXIF 定位。
- 内容：回信逐条对位 Jerry 五问，缺一条即不放行；供应商段落全文检索「博盛 / Bosheng / PEPSEN」零命中。

## Agent Extensions

### Skill

- **bilingual-delivery-guard**
- Purpose: 回信稿与外发件一律英文正文 + 中文逐段对照，便于人工核承诺边界
- Expected outcome: 回信 md 内形成左右对照结构，无裸英文长段
- **commitment-guard**
- Purpose: 交期起算、价格 hold、tooling 抵扣、证书交付四类承诺逐条过闸
- Expected outcome: 输出【承诺核对】块，列出每条承诺的事实依据与授权状态
- **plain-idiomatic-copy**
- Purpose: 回信控制长度与用词，跑 copy_lint 消 err
- Expected outcome: ≤250 词、单句 ≤25 词、零禁用词、零装饰零尾
- **asset-desensitization-preflight**
- Purpose: 同类件照片外发前脱敏，抹除厂标与客户名
- Expected outcome: 图片过 lint 零 err，附来源与处理记录
- **supplier-anonymity-guard**
- Purpose: 全量外发件检索厂名/厂址/联系人，确保供应链隔离
- Expected outcome: 「博盛 / Bosheng / PEPSEN」零命中报告
- **deal-folder-hygiene**
- Purpose: 为 DS_CarWash 建 00_索引_README 一屏化索引
- Expected outcome: 真源/外发/内部/历史四段齐备，根层不再有歧义件
- **evidence-first-no-guess**
- Purpose: 时间线与档案回写只写实测值，AI 推断与缺失项显式标注
- Expected outcome: 每条时间线带证据出处，未证实项标「待核」
- **fx-chinamoney**
- Purpose: 汇率结论可复算（已跑一次，落盘时注明数据日期与取数时刻）
- Expected outcome: 回信与档案中的汇率表述带 CFETS 日期与带值