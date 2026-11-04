---
name: Jerry-D&S驱动轮线梳理与订单修正_v2
overview: 在 v1 基础上并入供应商微信证据（书面交期 13 工作日、已索要车间图）与素材归位任务：把 UUID 录屏移出 AI Studio 导出目录、改名归位、粘贴截图落盘，再产出时间线、档案回写与「订单修正 + 回信」可执行方案。
todos:
  - id: asset-relocate
    content: "[skill:asset-filename-guard] 迁出两段录屏与 5 张截图，语义化命名落 D&S 原始素材并写 README"
    status: completed
  - id: archive-paste
    content: "[skill:evidence-first-no-guess] 落 Jerry 回信与 TA 订单页照录稿，附四类复核标注"
    status: completed
  - id: extract-timeline
    content: 解析 Branch 导出 121 段并并入 eml 与微信节点，出五列时间线与价格演进
    status: completed
    dependencies:
      - archive-paste
  - id: sync-records
    content: 回写 05 档、ats_master、单据索引与 v1.1 记忆，旧口径移入已作废小节
    status: completed
    dependencies:
      - asset-relocate
      - archive-paste
      - extract-timeline
  - id: deal-index
    content: "[skill:deal-folder-hygiene] 建 DS_CarWash 一屏化索引，标明 921.20 与 921.00 差额来源"
    status: completed
    dependencies:
      - sync-records
  - id: draft-reply
    content: "[skill:plain-idiomatic-copy] 起草英文回信逐条答五问，附中文对照与发送前检查表"
    status: completed
    dependencies:
      - sync-records
  - id: order-fix-sheet
    content: 出订单修正执行单：改前改后对照、备注新全文、后台步骤与待核项
    status: completed
    dependencies:
      - sync-records
  - id: gate-check
    content: 跑金额断言、copy_lint 与脱敏、厂名零命中，出待批清单
    status: completed
    dependencies:
      - draft-reply
      - order-fix-sheet
---

## 用户需求

把 Jerry（美国 D&S Car Wash）这条线散在四处的素材（Google AI Studio 对话导出 ×2、Jerry 回信 eml、报价单 PDF、供应商微信群录屏与截图）收口成一套可追溯记录，理清时间线与跟进进度，指出当前该做什么；并顺手把供应商聊天素材从 AI Studio 导出目录里挪出来、改成可读命名。

## 产品概述

一条 Deal 从「素材散落 + 档案口径滞后」变成「一屏可复述、当天可执行」：原始素材归位留痕、时间线可回溯、现行事实唯一、对客动作有稿可发。

## 核心功能

- **素材归位**：把 `00_Inbox/ciao-jerry.../供应商聊天记录/` 下两段 UUID 命名的录屏（291 MB / 3:53 / 1080p、36 MB / 3:51 / 960×544，均 11-01 上午录制）移出 AI Studio 导出目录，改成语义化命名，与新粘贴的 5 张微信截图一并落到 D&S 驱动轮的原始素材目录，附来源、录制时间、时长、分辨率、覆盖区间与体积待核的 README。
- **粘贴内容全量留存**：Jerry 2026-10-31 22:33（北京时间）回信与阿里 TA 订单详情页纯文本逐字照录，单独一节写复核结论，不改一字、不并入正文。
- **素材提炼**：解析主线对话导出中 Jerry 相关 121 段，输出「时间点—我方动作—客户反应—产出物—状态」时间线，附价格演进链（42.65 / 285 → 891.20 → 921.20 → 921.00）与模具条款两处并存的说明。
- **进度对齐**：一页看清已定 / 未定 / 已废三态，点明卡点＝订单备注仍是旧版、金额差 0.20、五条确认未答、报价有效期明日到期。
- **事实统一**：头衔按买家本人签名改 Chief Innovation Officer，电话列座机 671-9904 与手机 253-1182，报价口径统一到 DAP 921.00、运费 294.80、有效期 11-03、汇率带 ±2.0%；旧值单列「已作废口径」，只留痕不干扰。
- **对外动作成稿**：英文回信逐条答五问（不报厂名、附脱敏同类件照、交期自定金起算、价格 hold 至订单修正后 7 天）；订单修正执行单含改前改后对照、备注新全文与后台操作步骤。全部在用户批准后才出门。

## 视觉与阅读效果

文档类产出：时间线用五列表格横向铺开，三态用文字标记区分；回信稿左侧英文、右侧中文逐段对照，顶部一张发送前检查表（收件人、主题、金额、附件、承诺项），扫一眼即可判断能否发。

## 技术选型

沿用工作区既有形态，不引入新工具链。

- 解析：Python 标准库 `json`（AI Studio 导出结构 `chunkedPrompt.chunks[{text, role, createTime}]`）、`email`（eml 头与正文）、`fitz`/PyMuPDF（PDF 取字）、`ffprobe`（录屏时长与分辨率，只读）
- 校验：`.codebuddy/skills/plain-idiomatic-copy/scripts/copy_lint.py`、`.codebuddy/skills/asset-desensitization-preflight/scripts/desensitization_lint.py`、`.codebuddy/skills/fx-chinamoney/scripts/fetch_ccpr.py`
- 文件操作：`Move-Item` / `os.rename` 同盘移动，只移不删，不用 `shutil.rmtree`

## 实现方案

分四层单向推进，下游只读上游，不回写原始素材。

**第一层 归位（不可反悔层）**：把两段录屏移出 `00_Inbox/ciao-jerry.../供应商聊天记录/`，落到 `01_原始素材/D&S驱动轮_16WHL001图纸与模型/供应商微信_20261016-1101/`，与既有 `议价证据_20261019/` 并列。命名按「渠道＋录制日期＋时刻＋时长」而不按内容命名（内容未经逐帧核实，不得臆断），如 `供应商微信录屏_20261101_1234_3m53s.mp4`；截图按顺序号 `微信截图_20261016-1101_01..05.png`，内容描述写进 README 而非文件名。原 `供应商聊天记录/` 目录清空后保留空目录并留 `.keep` 说明去向，或直接在 README 注明「已迁出」。

**第二层 留痕**：按 `feedback_save_long_material.md` 协议落 `00_Inbox/20261102_Jerry回信与阿里TA订单详情_照录.md`——上半部逐字照录（Jerry 邮件含签名块、订单详情页纯文本），下半部独立「复核标注」节，写四类结论：与 `03_distilled` 主数据冲突、与已发单证冲突、可执行待办、对外承诺风险，每条挂 `[建议]`。

**第三层 提炼**：只解析 `Branch of ...`（13.5 MB，382 chunks，10-10T12:53Z → 10-19T03:00Z，Jerry 相关 121 段）作主线；另一份（10-10 → 10-13，Jerry 仅 1 段）只取一句背景。关键词过滤后按 `createTime` 排序压缩成五列表；model 段多为自述分析，事实以 user 段与落盘文件为准，推断标「AI 推断」。并入 eml 时间戳与微信 11 条节点，形成端到端时间线。

**第四层 收口**：以 v1.2 报价单 PDF 为唯一金额真源，回写 05 档与主数据；建 Deal 一屏化索引；出回信稿与订单修正执行单。

## 关键决策与取舍

- **交期不下调**：微信 10-19 17:19 已有书面口径「开模 8 工作日 + 轴芯并行 + 包胶 5 工作日 ≈ 从下单到打样 13 个工作日」，比对外承诺 16-18 工作日短 3-5 天。对外仍按 16-18 工作日答（安全垫归我方），不把厂方短交期写进对客件，避免自缚。
- **汇率不涨价**：报价单自带 `±2.0% band (6.5864–6.8552)` 唯一条款；实测 10-19 6.7208 → 11-02 6.7146（−0.09%），未越带，$626.20 折算差约 ¥4。以汇率开口等于自证条款失效，且正卡买家付款窗口，故改为「hold 期锚点 + 引条款原文不动数字」。
- **供应商不点名**：回信只用 `our qualified PU casting partner`；同类件照采用 11-01 12:27 已向对方索要的车间实拍（尚未收到），到手后过脱敏门禁再用，不从 `汽车行业业绩.pdf` 抽图（该件含客户名与商密标）。
- **tooling 条款二选一并写死**：PDF 内「500 pcs 全额抵扣」与「300 pcs 退 $100」并存，回信只能给一个版本（建议阶梯式：300 pcs 抵 $100、500 pcs 抵余下 $185），且订单备注与回信使用完全相同的字符串。
- **订单改单保号**：用户已确认可改金额，走后台修改，不取消重开，保住 RFQ 归因与订单号。

## 实现要点

- 金额硬断言：`626.20 + 294.80 = 921.00`；三个载体（回信、订单备注、索引说明）字符串逐字一致；平台现价 921.20 与 921.00 的 0.20 差额只在执行单出现一次并显式归因。
- 订单号两值（页面 ...28112 / 导出 ...28100）并列登记，注明「登录后台以后台显示为准」，不猜断、不合并。
- 档案改动只增不减：旧口径（CIO / 前 COO、626.20 FOB、891.20/265、500 pcs）移入「已作废口径」小节并标日期，正文现行字段只留一套。
- 体积待核并列登记：`汽车行业业绩.pdf` 工作区 64,336,335 B 与微信显示 6.1M；`上海博盛企业介绍.pdf` 工作区 20,415,613 B 与微信显示 194.7M。只登记不替换。
- 外发件出厂前过 `copy_lint.py`（词数 / 长句 / 禁用词 / 零尾 / 术语混用）与脱敏 lint（err 级即不得外发）；回信 ≤250 词、单句 ≤25 词、无 emoji。
- 全程不动 `00_Inbox` 原始 JSON 与 eml 原件；不向买家披露上海博盛名称；不替公司承诺未获书面确认的事项（$185 抵扣、发票类型、产能）。

## 架构设计

```mermaid
graph LR
  A[原始素材<br/>AI Studio JSON x2 / Jerry eml<br/>供应商录屏与截图 / 报价单 PDF v1.2] --> B[归位层<br/>01_原始素材/供应商微信_20261016-1101]
  A --> C[留痕层<br/>00_Inbox 照录与复核]
  A --> D[提炼层<br/>时间线与三态]
  B --> D
  C --> D
  D --> E[收口层<br/>05 档 / ats_master / 索引 / 记忆]
  E --> F[对外层<br/>回信稿 + 订单修正执行单]
  F --> G{用户批准}
  G -->|批准| H[后台改单 / 发信]
  G -->|驳回| F
```

## 目录结构

```
07_外贸业务/
├── 00_Inbox/
│   ├── ciao-jerry等最初rfq搜寻至最近的google ai studio对话导出/   # [KEEP] 原始 JSON 与 eml 原地不动；其下 供应商聊天记录/ 内容迁出
│   ├── 20261102_Jerry回信与阿里TA订单详情_照录.md        # [NEW] 上半逐字照录（邮件含签名块 + 订单页纯文本），下半「复核标注」四类结论，带行号
│   └── 20261102_Jerry线_素材提炼与时间线.md              # [NEW] 121 段压缩成五列时间线（10-10→11-02），价格演进链、五条待答、三态清单、AI 推断标注
├── 01_原始素材/D&S驱动轮_16WHL001图纸与模型/
│   └── 供应商微信_20261016-1101/                        # [NEW] 录屏 2 段（语义化命名）+ 截图 5 张 + README（来源/时长/分辨率/覆盖区间/与议价证据分工/体积待核/脱敏提示）
├── 03_distilled/
│   ├── ATS业务交接档案/05_业务交接_20261019_美国DS驱动轮议价成交与供应商归档.md   # [MODIFY] §一 头衔与双电话改按本人签名；§2.1 改 v1.2（921.00 / 294.80 / 11-03 / 36.98·34.85）；新增「已作废口径」；新增 10-31 回信与五条待答；补 10-19 17:19 书面交期 13 工作日
│   └── data/ats_master.json                             # [MODIFY] active_deals[DEAL-DS-DW100]：customer_contact 改头衔与双电话；新增 buyer_reply_20261031、ta_order（921.20/unpay/服务费 27.64/实收 893.56/28 自然日）；旧值入 legacy
├── 11_单据/
│   ├── 00_索引.md                                       # [MODIFY] L18 补 TA 订单状态与 921.00 口径；L55 把「首年 100 台」改为「100 pcs 档」
│   └── DS_CarWash/00_索引_README.md                     # [NEW] 一屏化索引：真源/外发件/内部现行件/历史去向，标明 921.20 与 921.00 差额来源
├── 10_对外交付/D&S_DriveWheel_ATS-DW100-280/
│   ├── 回信_Jerry_五条确认_v1_20261102.md               # [NEW] 英文正文 + 中文逐段对照 + 发送前检查表
│   └── 订单修正执行单_20261102.md                       # [NEW] 改前改后对照、备注新全文、后台步骤、待核项、改完需同步的载体清单
└── memory/project_ds_drivewheel_v11.md                  # [MODIFY] 标题与正文改标「v1.1 历史存档，现行以 v1.2 为准」，不再自称底牌
```

## 校验门禁

- 数值：`626.20 + 294.80 = 921.00`；三载体金额字符串一致；禁忌数字（911 / 666）复查零命中。
- 文案：`copy_lint.py` 零 err；回信无 emoji、无装饰零尾；逐条对位 Jerry 五问，缺一条不放行。
- 脱敏：`desensitization_lint.py` 零 err；图片无厂标、客户名、二维码、EXIF 定位。
- 隔离：全部对外件检索「博盛 / Bosheng / PEPSEN / 胡睿强」，零命中才可提交审批。
- 移动：两段录屏与 5 张截图逐一核对字节数与 SHA256 前后一致，确认「移」不是「复制后删」。

## Skill

- **asset-filename-guard**
- Purpose: 把两段 UUID 命名的录屏与 5 张截图按「渠道＋日期＋时刻＋时长」规范命名，内容描述写进 README 而非文件名
- Expected outcome: 目录内不再有哈希名文件，命名与 README 一一对应
- **deal-folder-hygiene**
- Purpose: 为 `11_单据/DS_CarWash/` 建 `00_索引_README.md` 一屏化索引
- Expected outcome: 真源/外发/内部/历史四段齐备，根层不再有歧义件
- **evidence-first-no-guess**
- Purpose: 时间线与档案回写只写实测值，录屏内容未逐帧核实前不臆断，体积不符项标待核
- Expected outcome: 每条时间线带证据出处，未证实项统一标「待核」
- **fx-chinamoney**
- Purpose: 汇率结论可复算，回信与档案中的汇率表述带 CFETS 日期与带值
- Expected outcome: 写明 10-19 6.7208 → 11-02 6.7146，band 6.5864–6.8552
- **commitment-guard**
- Purpose: 交期起算、价格 hold、tooling 抵扣、证书交付四类承诺逐条过闸
- Expected outcome: 输出「承诺核对」块，列明每条承诺的事实依据与授权状态
- **supplier-anonymity-guard**
- Purpose: 全量外发件检索厂名、厂址、联系人，确保供应链隔离
- Expected outcome: 「博盛 / Bosheng / PEPSEN / 胡睿强」零命中报告
- **asset-desensitization-preflight**
- Purpose: 车间同类件照片到手后先过脱敏门禁再外发
- Expected outcome: 图片零 err，附来源页、处理动作与可外发判定
- **plain-idiomatic-copy**
- Purpose: 回信控长控词，跑 copy_lint 消 err
- Expected outcome: ≤250 词、单句 ≤25 词、零禁用词、零装饰零尾
- **bilingual-delivery-guard**
- Purpose: 回信与外发件英文正文一律附中文逐段对照，便于人工核承诺边界
- Expected outcome: 左右对照结构，无裸英文长段