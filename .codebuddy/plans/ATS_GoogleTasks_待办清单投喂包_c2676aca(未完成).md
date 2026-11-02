---
name: ATS_GoogleTasks_待办清单投喂包
overview: 生成一份可直接投喂给 Gemini 的 Google Tasks 待办清单包：JSON（机器执行）+ Markdown（人工核对）双件套，双层范围（Fabián 细项 / 全局粗项）、P0/P1/P2 三级列表、含双时区日历排期，并附执行规格与幂等约束，确保 Gemini 能按 ID 准确建/改/完成任务且不重复创建。
todos:
  - id: lock-calendar-and-matrix
    content: 用 [skill:web-verify] 核实哥伦比亚 11-02 法定假日，锁定 24 条任务的优先级与双时区截止日矩阵
    status: pending
  - id: build-json
    content: 生成 ATS_Tasks_20261029.json 主件：6 列表、24 任务全字段、幂等编号、双时区 due_local、calendar 段落
    status: pending
    dependencies:
      - lock-calendar-and-matrix
  - id: build-markdown
    content: 生成 ATS_Tasks_20261029.md 人读件：六节表格 + 每条三行说明 + 投喂说明节（操作映射 / 禁做清单 / 幂等规则 / 降级改法）
    status: pending
    dependencies:
      - build-json
  - id: verify-and-deliver
    content: 用 [skill:file-first-deliverable-guard] 落盘，跑 jq 十条结构断言并用 [skill:external-ai-context-handoff] 校准边界表述
    status: pending
    dependencies:
      - build-json
      - build-markdown
  - id: register-and-memo
    content: 在 07_工作台/00_索引.md 登记双件套，追加记忆条目固化「备注首行编号幂等 + due 仅作索引」的投喂口径
    status: pending
    dependencies:
      - verify-and-deliver
---

## 用户需求

把当前工作区的活跃待办事项，整理成一份**可被 Gemini 直接读取并执行**的 Google Tasks 任务清单包，使 Gemini 能据此在我的 Google 账号里批量建列表、建任务、改任务、完成任务，并按需在 Google Calendar 排时间块。

## 任务清单要素

每条任务必须包含四类信息：

- **任务标题**：动作开头、一句话说清做哪件事（如「用 IM 单号在 IMILE 查控制板实况」）
- **截止日期**：明确到日，跨时区的任务同时给出北京时间与哥伦比亚波哥大时间两个日期
- **优先级**：P0 / P1 / P2 三级，P0 = 今天必须动、P1 = 本周内、P2 = 排期但可顺延
- **备注**：写明「为什么做这条 / 现在卡在哪 / 怎么算做完」，附单号、金额、文件路径、联系人等可执行细节

## 任务结构与范围

采用**双层结构**：

- **Fabián 细项**（哥伦比亚 ASCENDER 客户，CO01 第二单 + 首单物流）：约 11 条，逐条写细节，可直接照做
- **全局粗项**（其余活跃项目：光伏支架、意大利双线、阿根廷手柄、D&S 驱动轮、上架产品线、电梯产品册、AssetForge、短剧等）：约 13 条，写到"卡点 + 下一步"即可

优先级以**独立列表**承载，即 P0 / P1 / P2 各成一个任务列表，与双层范围交叉形成 6 个列表，列表名统一为 `ATS / Fabián · P0` 这种形式，让我一眼看出哪堆要做命、哪堆是全局。

## 操作范围

允许 Gemini 做的：

- 新建 6 个任务列表
- 按清单新建任务、更新已有任务的标题/日期/备注/优先级
- 满足完成判据时把任务标记为已完成
- 把任务在列表间移动（优先级变化时）
- 为指定任务在日历中创建时间块事件（事件按北京时间建，描述里同时标注波哥大当地时间，防约错点）

不允许 Gemini 做的：

- 删除任何列表或任务
- 未经完成判据验证就标完成
- 触碰「狼王的傲娇小厨娘」短剧项目（执行方未定，禁主动初始化）
- 把内部成本、净利率、让价红线写进任何可能被截图外传的位置

## 执行约束

- **幂等**：每条任务带固定编号，Gemini 创建时把编号写进备注首行，重跑时按编号匹配，已存在就改、不存在才建，避免清单翻倍
- **日期权威性**：备注里写的双时区日期是唯一真源，任务自带的截止日期字段只用于排序和提醒
- **金额口径**：整数金额不写装饰性零尾（420 不写 420.00），实小数照留
- **交付形态**：一份 JSON 供 Gemini 解析执行、一份 Markdown 供我人工核对，两份同源同编号

## 视觉与阅读效果

Markdown 版按 6 个列表分节，每节一张表，列顺序为「编号 / 标题 / 截止（北京 · 波哥大）/ 优先级 / 状态」，表格下方对每条给三行短说明（为什么、卡在哪、怎么算完成），顶部一张汇总卡显示总条数与各级分布，尾部一节「投喂说明」写清 Gemini 该怎么操作。整体是内部工作台文档的调性，密而不乱，一屏能扫完一节。

## 一、交付形态与技术选型

不引入新依赖。沿用工作区既有约定：

- 落盘位置：`07_工作台/`（该目录已有 `shop_status_20260925.json` / `shop_status_20261018.json` 的「日期快照式 JSON + 同名 md」先例，`00_索引.md` 作为目录地图）
- Markdown 体例：对齐 `07_工作台/早会清单_20261008.md` —— 一级标题带日期与星期、blockquote 元信息块（覆盖口径 / 底稿来源 / 标注约定）、`---` 分隔、按优先级分节、表格列含「卡点 / 今天动作」
- JSON 体例：对齐 `shop_status_20261018.json` —— 顶层 `snapshot_version` / `snapshot_timestamp` / `generation_note` 三件套开篇，其余为结构化嵌套
- 校验工具：`jq` 做结构断言（工作区 CLI 铁律：优先通用工具，不写一次性脚本）

**必须明确的前提**：本 agent 无 Google Tasks / Calendar API 凭据，也无对应 MCP。交付物是**投喂包 + 执行规格**，实际写入由 Gemini 在它自己的 Google 授权会话里完成。计划与文档里不得出现"已创建完成"这类表述。

## 二、核心设计决策

### 决策 1：6 个列表，命名即契约

用户的两个选择（双层范围 / P0-P1-P2 三列表）交叉必须落到 6 个列表，否则二者必有一个被违背。命名规范固定为：

```
ATS / Fabián · P0      ATS / 全局 · P0
ATS / Fabián · P1      ATS / 全局 · P1
ATS / Fabián · P2      ATS / 全局 · P2
```

Gemini 用正则 `^ATS / (Fabián|全局) · (P0|P1|P2) 直接解出 `(domain, priority)` 二元组，不靠语义猜测。列表已存在则复用（按标题精确匹配），不存在才 `tasklists.insert`。

**降级路径写进文档**：若 6 个列表太碎，把 JSON 里所有 `list_id` 从 `FAB_P0/GLB_P1` 改成 `P0/P1/P2` 即可切到 3 列表方案，并在任务标题前加 `[FAB]` 前缀；Gemini 侧无需改逻辑。

### 决策 2：编号即幂等键，绝不按标题匹配

- 编号格式：`ATS20261029-FAB-001` … `-011`、`ATS20261029-GLB-001` … `-013`
- Gemini 创建任务时，`notes` 第一行必须是 `[ATS20261029-FAB-001]`
- 执行前先 `tasklists.list` + 逐列表 `tasks.list`，用正则 `^\[(ATS\d{8}-(?:FAB|GLB)-\d{3})\]` 抽出已存在的编号，建 `编号 → taskId` 映射
- 命中 → `tasks.patch`；未命中 → `tasks.insert`
- **禁止**按 title 匹配：标题会随进展改写，按标题匹配会产生重复任务

### 决策 3：`due` 只作索引，备注里的双时区日期是真源

Google Tasks API 的 `due` 只记录日期、丢弃时间部分，且在不同时区显示时可能偏移一天。因此：

- `due` 一律写成 `YYYY-MM-DDT00:00:00.000Z`，日期取**北京时间口径**的日历日
- 备注里固定一段 `截止：2026-10-30（北京）/ 2026-10-29（波哥大）`，作为唯一权威
- 两者的职责分离写进规格：`due` 管排序与到期提醒，备注管"到底哪天交"

### 决策 4：日历事件用确定性 event id 防重复

Google Calendar 的 `events.insert` 支持自定义 `id`（规则：base32hex 小写，字符集 `a-v0-9`，5–1024 字符）。沿用任务编号生成：

```
ats20261029fab001   ats20261029glb003
```

已存在则 `events.patch`，不存在才 `events.insert`。这样重跑不会在日历里堆出两套一样的时间块。

### 决策 5：完成判据前置，不靠感觉勾选

每条任务带 `verification` 数组（可机器判断的条件），例如：

- `FAB-002` → `["已确认 Fabián 在物流气泡之后有新消息", "或已确认超过 24 小时无回复"]`
- `FAB-004` → `["PI R3 的付款条件已改为 85/15", "总额仍为 1807.07", "gate_co01_order2.py 输出 PASS 无 FAIL"]`

Gemini 只有在该数组全部满足时才能 `status=completed`，且必须在回复中逐条说明满足了哪几条。

## 三、执行闭环

```mermaid
flowchart TD
    A[读取 JSON 投喂包] --> B[tasklists.list 拉现有列表]
    B --> C{标题精确匹配 6 列表}
    C -->|缺| D[tasklists.insert]
    C -->|有| E[复用]
    D --> F[逐列表 tasks.list 抽编号]
    E --> F
    F --> G{编号已存在?}
    G -->|是| H[tasks.patch 更新差异字段]
    G -->|否| I[tasks.insert 且 notes 首行写编号]
    H --> J{verification 全满足?}
    I --> J
    J -->|是| K[tasks.patch status=completed]
    J -->|否| L[保持 needsAction]
    K --> M{calendar.needed=true?}
    L --> M
    M -->|是| N{event_id 已存在?}
    N -->|否| O[events.insert]
    N -->|是| P[events.patch]
    M -->|否| Q[结束并回报清单]
    O --> Q
    P --> Q
```

## 四、数据结构定义

顶层骨架：

```
{
  "snapshot_version": "ATS-TASKS-20261029",
  "snapshot_timestamp": "2026-10-29T...+08:00",
  "generation_note": "...",
  "meta": {
    "schema_version": "1.0",
    "id_prefix": "ATS20261029",
    "primary_tz": "Asia/Shanghai",
    "secondary_tz": "America/Bogota",
    "tz_offset_hours": 13,
    "due_authority": "notes 内双时区日期为准，due 仅用于排序与提醒",
    "idempotency": "notes 首行 [编号] 为唯一匹配键，禁止按 title 匹配"
  },
  "lists": [ { "id": "FAB_P0", "title": "ATS / Fabián · P0", "domain": "FAB", "priority": "P0" } ],
  "tasks": [ ... ]
}
```

单条任务对象（这是 Gemini 唯一需要理解的契约，必须逐字段给语义）：

```
{
  "id": "ATS20261029-FAB-001",
  "list_id": "FAB_P0",
  "title": "用 IM 单号在 IMILE 查控制板实况",
  "due": "2026-10-29T00:00:00.000Z",
  "due_local": { "beijing": "2026-10-29", "bogota": "2026-10-28" },
  "priority": "P0",
  "domain": "FAB",
  "status": "needsAction",
  "starred": true,
  "notes": "[ATS20261029-FAB-001]\n截止：2026-10-29（北京）/ 2026-10-28（波哥大）\n\n【为什么】4PX 末节点 Arrived at linehaul office 停在 2026-10-27 13:34，至今日已静默 40-54 小时……\n【卡在哪】……\n【怎么算完成】……",
  "verification": ["已在 IMILE 侧查到 IM10000000757472 的最新节点", "已把节点结论回填到复核档 §5"],
  "links": ["https://www.imile.com/zh/"],
  "contacts": ["IMILE WhatsApp +57 311 5291011", "customerservice-col@imile.me"],
  "depends_on": [],
  "calendar": { "needed": true, "event_id": "ats20261029fab001", "start": "2026-10-29T09:00:00+08:00", "end": "2026-10-29T09:30:00+08:00", "local_note": "波哥大 2026-10-28 20:00-20:30" },
  "source": "00_Inbox/20261029_Fabian_CO01第二单_谈判推进与物流同步_Gemini会话总结_照录与复核.md §3.6",
  "confidence": "高·已核实",
  "sensitivity": "internal",
  "ops": ["create", "update", "complete"]
}
```

`confidence` 三级沿用 Cooper 协议 v2.1：`高·已核实` / `中·行业基准` / `低·待核验`。`sensitivity` 取 `internal` / `public-safe`，`internal` 的 notes 里含成本、净利率、让线等数据，规格中明确"此类任务标题不得含金额"。

## 五、内容矩阵（24 条，已按内容来源核定）

**Fabián 细项 11 条**

| 编号 | 标题 | 优先级 | 截止（北京） | 关键约束 |
| --- | --- | --- | --- | --- |
| FAB-001 | 用 IM 单号在 IMILE 查控制板实况 | P0 | 10-29 | 末节点静默 40-54h，需第三方核实 |
| FAB-002 | 确认 Fabián 是否已回物流气泡 | P0 | 10-29 | 防连发，未回不得直接抛分期 |
| FAB-003 | 发第二颗分期气泡 | P0 | 10-30 | 先问「总额还是一次数」；85%=1536.01 / 80%=1445.66 |
| FAB-004 | 若接受分期则出 PI R3 | P0 | 10-31 | 付款条件 100% advance 改 85/15，总额仍 1807.07，重跑 export + gate |
| FAB-005 | ATS-EC500 接线图 4 项待裁定销号 | P1 | 10-31 | Y21-Y27 语义 / X26 行为 / BCD 切换 / 电压与电机型号 |
| FAB-006 | 草拟 EC500 图纸备份邮件（西语直说体） | P1 | 11-02 | 依赖 FAB-005；红线=稳定 DC 24V 开关电源 |
| FAB-007 | 核实 4PX 主单号归属 | P1 | 10-30 | 4PX3003293406822CN 在 11_单据 全库 0 命中 |
| FAB-010 | 移植 adaptive-chat-conciseness 到本地技能 | P1 | 11-03 | 并入 b2b-email-composer 作 Mode A/B，登记 README |
| FAB-011 | 三条对客禁令固化进 mobile-bubble-pacing-guard | P1 | 11-02 | 不说运费涨 / 不说换主体 / 不断言已抵哥伦比亚 |
| FAB-008 | 核实 Chicago 是否为真实中转点 | P2 | 11-03 | FedEx 879157594027，Deliveryperson 不等于签收 |
| FAB-009 | 两套 Fabián 目录各建 00_索引_README | P2 | 11-05 | Ascender 目录混着 1517 / 813.50 旧版，取错高危 |


**全局粗项 13 条**：Deal 3 光伏（主体核实 / 寻源索吨价）2 条、Deal 10 阿根廷 Diego 报价 1 条、Deal 1-2 意大利（Patrick 电驱 UN3171 危包判定 / Liliana 运价有效期）2 条、D&S 驱动轮 140 pcs 档倒挂 1 条、上架线 A 字架 30T 承重依据 1 条、Deal 6 OTIS 铭牌核实 1 条、Deal 7 胶轮运费行措辞 1 条、Deal 9 学校升降台 6 项待核 1 条、电梯产品册 v3 三个 P1 1 条、Deal 5 AssetForge 原型 1 条、Deal 8 Makro 回盘跟进 1 条、短剧 MTPE 等指派（锁定态）1 条。

## 六、执行约束（写进 Markdown 尾部「投喂说明」节）

**操作映射表**

| 用户要的动作 | 对应 API | 幂等键 | 允许条件 |
| --- | --- | --- | --- |
| 建列表 | `tasklists.insert` | 标题精确匹配 | 6 个标准名之一，不存在时 |
| 建任务 | `tasks.insert` | 备注首行 `[编号]` | 编号未命中 |
| 改任务 | `tasks.patch` | 备注首行 `[编号]` | 编号已命中且字段有差异 |
| 完成任务 | `tasks.patch` + `status=completed` | 备注首行 `[编号]` | `verification` 全部满足 |
| 移列表 | `tasks.move` | 备注首行 `[编号]` | 优先级变更 |
| 建日历 | `events.insert` | `event_id` | `calendar.needed=true` 且 id 不存在 |


**禁做清单**

1. 不得 `tasklists.delete` / `tasks.delete` —— 只移不删
2. 不得按 title 匹配已有任务
3. 不得在 `verification` 未全满足时标 completed
4. 不得修改 `due` 的日期口径（备注里的双时区日期才是真源）
5. 不得为同一编号建第二个日历事件
6. 不得触碰 `ATS20261029-GLB-013`（短剧 MTPE）—— 锁定态，等执行方指派
7. 不得把 `sensitivity=internal` 的任务备注内容复制进任何对外渠道
8. 不得代发任何客户消息（本包只管任务，不管发送）

**金额口径**：整数金额不写装饰性零尾（420 而非 420.00），实小数照留（1807.07 / 1288.49 / 1536.01 / 1445.66）。

**时区**：北京 `Asia/Shanghai` UTC+8，波哥大 `America/Bogota` UTC-5，相差 13 小时。北京 21:30 = 波哥大当日 08:30。

## 七、待核实项（执行前必做）

**[待核] 哥伦比亚 2026-11-02（周一）是否为法定假日**。诸圣节（Día de Todos los Santos）按 Ley Emiliani 从 11-01 移到次周一，2026-11-01 恰为周日。若成立，客户响应、清关、末端派送当日全停，则 FAB-006（11-02）需顺延，且 FAB-003 的"黄金窗口"判断也要避开。此条不得凭记忆断言，须用 `web-verify` 联网核准后再定 due。

## 八、目录结构

```
07_工作台/
├── 00_索引.md                    [MODIFY] 在文件类目下登记新增的双件套，注明「Google Tasks 投喂包，成对使用，JSON 为准」
├── ATS_Tasks_20261029.json       [NEW]   机器执行主件。含 meta / lists(6) / tasks(24) 三段；每条任务带 id、list_id、title、due、due_local、priority、domain、status、starred、notes、verification、links、contacts、depends_on、calendar、source、confidence、sensitivity、ops。notes 为多行文本，首行必须是 [编号]，次行必须是双时区截止日，其后是【为什么】【卡在哪】【怎么算完成】三个短段。strict JSON，2 空格缩进，中文不转义。
└── ATS_Tasks_20261029.md         [NEW]   人读核对件。结构：# 标题带日期星期 → blockquote 元信息（覆盖口径/底稿来源/标注约定/真源声明）→ 汇总卡（24 条，P0 5 / P1 11 / P2 8，6 列表，6 个日历事件）→ 六节按列表分节，每节一张表（编号/标题/截止双时区/优先级/状态）+ 每条三行说明 → 待核实项 → 投喂说明（操作映射表 / 禁做清单 / 幂等规则 / 首次投喂话术模板 / 降级到 3 列表的改法）。
```

## 九、校验与验收

落盘后跑以下断言，任一不通过即返工：

1. `jq empty ATS_Tasks_20261029.json` —— JSON 可解析
2. `jq '[.tasks[].id] | (length == (unique | length))'` —— 编号唯一，输出 `true`
3. `jq '[.tasks[].list_id] - [.lists[].id] | length'` —— 所有 list_id 都在 lists 中，输出 `0`
4. `jq '[.tasks[] | select(.due != null) | select(.due | test("^\\d{4}-\\d{2}-\\d{2}T00:00:00\\.000Z$") | not)] | length'` —— due 格式合规，输出 `0`
5. `jq '[.tasks[].depends_on[]?] - [.tasks[].id] | length'` —— 依赖全部指向存在编号，输出 `0`
6. `jq '[.tasks[] | select(.notes | startswith("[") | not)] | length'` —— notes 首行都是编号，输出 `0`
7. `jq '[.tasks[] | select(.calendar.needed) | .calendar.event_id] | length == (length | ...)'` —— event_id 唯一
8. MD 与 JSON 的编号集合逐条比对完全一致（同源校验）
9. 全文检索 `\d+\.00` 命中为 0（无装饰零尾）
10. 进度分布自检：P0=5 / P1=11 / P2=8 / 合计 24，与汇总卡一致

## Agent Extensions

### Skill

- **file-first-deliverable-guard**
- Purpose: 强制双件套物理落盘到 `07_工作台/`，避免只在对话里输出长文本；落盘后按技能要求完成文件交付动作
- Expected outcome: `ATS_Tasks_20261029.json` 与 `ATS_Tasks_20261029.md` 实际存在于磁盘，且路径在回复中给出

- **external-ai-context-handoff**
- Purpose: 按「交给外部 AI 平台继续执行」的规范校准投喂包的边界表述，强制区分「已核实 / 未确认 / 未执行 / 待批准」，不把计划说成已完成
- Expected outcome: 文档中每条的 confidence 与待核项标注准确，且明确写出「本包由 Gemini 在自有 Google 授权会话内执行，本 agent 无 Google API 凭据」

- **web-verify**
- Purpose: 联网核实哥伦比亚 2026-11-02 是否为法定假日（诸圣节 Ley Emiliani 顺延），据此决定 FAB-006 的截止日是否顺延、以及 FAB-003 的客户响应窗口是否需避让
- Expected outcome: 得到带来源的明确结论；成立则调整受影响任务的 due，不成立则在文档「待核实项」中销号并注明依据

- **commitment-guard**
- Purpose: 校验任务备注里出现的金额、付款条件、交期承诺是否越界（尤其 FAB-003 分期比例、FAB-004 总额不变、GLB-003 阿根廷报价），防止把未获授权的让利写成既定动作
- Expected outcome: 所有涉钱表述标注来源与授权状态；未获谭总/用户核准的动作显式标为「待批准」，不作为可直接执行项

- **mobile-bubble-pacing-guard**
- Purpose: 为 FAB-003（分期气泡）与 FAB-006（西语邮件）提供话术标准锚点，确保备注里写的是可照抄的短气泡，而不是公文体
- Expected outcome: 相关任务备注内含可直接复制发送的西语原文，且符合单气泡单意图、问候前置的规则