---
name: ats-persona-v2.1-memory-save
overview: 将 Cooper 交办的 System Instructions v2.1 终审稿按「只增不减」追加升版进 `.codebuddy/rules/cooper_ops_persona.md`（v1.1 → v2.1），并新增「客户档案驱动·看人下菜」feedback 记忆与阿根廷 Diego/FAC Celulares 项目记忆，同步登记 MEMORY.md 索引与规则加载描述。
todos:
  - id: persona-v21-clauses
    content: 在 cooper_ops_persona.md 追加 v2.1 增量条款七项与旧新差异并存标注及变更摘要
    status: completed
  - id: persona-v21-verbatim
    content: 追加 v2.1 终审定稿正文照录、扩写 frontmatter 触发词、轨道 B 第一段加「先调买家档案」Step 0
    status: completed
    dependencies:
      - persona-v21-clauses
  - id: feedback-profile-first
    content: 新建「买家档案先行·看人下菜」feedback 记忆并登记记忆索引
    status: completed
    dependencies:
      - persona-v21-verbatim
  - id: deal10-diego
    content: 用 [skill:ats-b2b-memory] 校对编号体例后新建 Deal 10 阿根廷 Diego 项目记忆（事实层/推断层分离）并登记索引
    status: completed
  - id: sync-and-verify
    content: 同步 CODEBUDDY.md 速查行与工作区 MEMORY.md、写当日日志，并断言旧条款未丢、索引可检索
    status: completed
    dependencies:
      - feedback-profile-first
      - deal10-diego
---

## 产品概述
把 2026-10-26 上午 09:47–10:03 的 Diego 手柄单变更（定价重校 + 四条新操盘手法 + 三家货源）固化进系统人设、业务交接档案、项目记忆与机器可读主数据，使后续任何会话开场即带最新口径，不再沿用已被推翻的 $450 周日锚。

## 核心功能
- **人设补录（不跳版本）**：在规则文件末尾追加「2026-10-26 上午补录」节，落地四项——报价前必须先分析清楚对方目标价；未开箱禁说 nueva 改中性 pieza de reemplazo directo；双轨沟通架构（3 人群只谈商务工程，1 对 1 只谈私人客情）；移动端 0 emoji、0 感叹号、无冒号括号斜杠、每条少于 30 词，尾数池补禁 .50 与 .99。
- **业务档案更新节**：06 档案追加「2026-10-26 上午更新」章，记录阿里询盘锚价 597.99 / 596.15、三档报价状态、三家货源、收货时间窗、CRM 公司记录上调、以及「目标价分析尚未完成」这一强制前置卡口。
- **项目记忆改口径**：Deal 10 记忆由单一 450 一口价改为三档并存并标状态，新增目标价分析维度与供应商矩阵指针。
- **主数据回填**：新建两家供应商条目（深圳德普瑞、上海陈工电控），回填 deal 条目的现行报价与锚价字段，保留 450 为历史锚。
- **索引与日志同步**：记忆索引摘要改为 528.35 口径，当日日志补充上午变更流水。
- **落地自检**：旧内容零丢失、三档金额与锚价可检索、JSON 语法合法且条目数正确。

## 技术栈
- 载体：Markdown（规则 / 档案 / 记忆）与 JSON（机器可读主数据），无代码、无构建。
- 编辑手段：`replace_in_file` 做纯追加与定点替换；`write_to_file` 仅用于新建记忆文件；不使用脚本编辑 md（既有铁律 feedback_no_script_edits）。
- 校验手段：`python -c` 配合 `json.load` 校验 JSON 合法性并打印条目数；md 用 `read_file` 定点复核与 `search_content` 关键词断言。命令行先 `cd` 进 data 目录再用相对文件名，规避 `python -c` 内联中文绝对路径的编码坑。

## 实施策略

### 1. 人设规则：追加不改旧
在 `cooper_ops_persona.md` 第 328 行结尾 `---` 之后追加 `# E. 2026-10-26 上午补录（2026-10-26 09:47–10:03 交办）`，四条各自带「用户原话」引证，写明这是补录而非改版，主版本仍为 v2.1，变更摘要里追加一行指向本节。
- 尾数池禁令只在补录节新增，不改 §D 第 3 条原句，避免破坏既有引用的稳定性。

### 2. 业务档案：插章不打乱附录
在 `06_..._阿根廷Diego手柄与五线业务快照.md` 的 `## 附：用户交办稿原文照录（2026-10-25，零改写）` 之前插入 `## 七、2026-10-26 上午更新`，含六个子块：产品与锚价、三档报价与状态、货源矩阵、双轨沟通、物流与清关、置信度与待核。附录留在文末不动，前六节原文一字不删。
- 事实层里 FAC Celulares 由推断层上调：在推断层原句末尾加注「← 2026-10-26 已上调为阿里 CRM 记录在册，见 §七」，既不改写历史判断，也标明状态变化。

### 3. 项目记忆：三档并存
`project_deal10_argentina_diego.md` 的事实层报价行改为三档表格（Option A 528.35 待发 / Option B 568.15 备选 / 周日锚 450 未发出），并在待核项顶部插入最高优先级卡口「必须分析清楚对方目标价后再报」。另新增「目标价分析五维」小节：平台 listing 锚价、他已知的欧洲原厂价区间、替代品比价、停机日损、采购量级与复购潜力。

### 4. 主数据回填
`ats_master.json` 的 `suppliers[]` 在 `SUP-BOSHENG-01` 对象之后追加两条：
- `SUP-DEPRUI-01`：深圳德普瑞工控，朱总 159-7687-3918 / 176-2030-1939，宝安仓，本地自提首选，附「周一上班查库存」原话与空仓风险标注。
- `SUP-CGEC-01`：上海陈工电控（CGEC），周永娟 173-1731-8265 / 021-39967275，嘉定，HJ60/HJ80 系列，全国备选源可顺丰次晨达。

`active_deals[]` 的 `DEAL-AR-DIEGO-JOYSTICK` 内新增 `quote_ladder` 三档对象与 `listing_anchor`（597.99 / 596.15），保留 `all_in_usd: 450.0` 并加 `status: historical_anchor_20261025`；`supplier_side` 改为 `candidates` 数组列出三家，深圳小龙只记总机。全部新条目带 `sensitivity` 与 `confidence` 字段。

### 5. 同步与自检
`memory/MEMORY.md` 索引摘要改 528.35 口径；`ats-b2b-memory` 技能 §3 阿根廷行备注补三档报价；`.codebuddy/memory/2026-10-26.md` 追加「上午变更」小节。最后跑四项断言：persona 中 450 历史锚与 528.35 同时存在、06 档案七章齐全且附录仍在文末、project 记忆三档齐全、JSON 解析成功且 suppliers 为 3 条 deals 为 2 条。

## 关键决策与取舍
- **不跳 v2.2**：用户裁定追加补录节。理由：v2.1 是终审定稿基线，跳版会让「以 v2.1 为准」的众多引用失效；补录节同样可被检索与引用。
- **450 不删**：只增不减是护栏。450 作为历史锚有助于复盘「为什么从 450 抬到 528」，也为后续谈判留出让价叙事空间。
- **528.35 标「待发」而非「已报」**：用户指令是分析目标价后再报，当前报价脚本尚未发出，标错状态会让后续误判进入收款阶段。
- **供应商手机号入主数据**：与 `SUP-BOSHENG-01` 现有体例一致（同样含手机号并标敏感性），保持结构统一比另创格式更可控。

## 风险与边界
- OSINT 边界不放松：业主姓名、DNI、门店地址、邮箱仍为推断层，不得进 PI / CI / 合同签署区；本轮只做内部档案上调，不改对外可用性判断。
- 本轮不生成 PI、不发消息、不推进报价，528.35 保持草案态。
- 禁忌数字自查：拉美单不直接适用 911 断言，但报前仍须过一遍金额禁忌扫描。
- 不触碰 01–05 旧档，不改 `03_distilled` 其他编号文件，不新增技能。

## 目录结构（仅列受影响文件）

```
07_外贸业务/
├── .codebuddy/
│   ├── rules/
│   │   └── cooper_ops_persona.md            # [MODIFY] 文末追加 E 节：目标价前置 / 去修饰词 / 双轨沟通 / 移动端格式加强 / 尾数池禁 .50 与 .99；变更摘要加一行指向
│   ├── memory/
│   │   └── 2026-10-26.md                    # [MODIFY] 追加「上午变更」小节：定价重校、货源锁定、双轨沟通、待办四项
│   ├── skills/ats-b2b-memory/SKILL.md       # [MODIFY] §3 阿根廷行备注补三档报价与目标价前置
│   └── CODEBUDDY.md                         # [MODIFY] 速查行人设行末尾补「报价前先算目标价」一句
├── 03_distilled/
│   ├── ATS业务交接档案/
│   │   └── 06_业务交接_20261025_阿根廷Diego手柄与五线业务快照.md  # [MODIFY] 附录前插入 §七 上午更新（六子块），推断层加注上调
│   └── data/
│       └── ats_master.json                  # [MODIFY] suppliers 追加 SUP-DEPRUI-01 与 SUP-CGEC-01；DEAL-AR 加 quote_ladder 与 listing_anchor，保留 450 历史锚
C:\Users\Lenovo\.codebuddy\projects\d-MyData-projects-01-活跃项目-07_外贸业务\memory\
├── project_deal10_argentina_diego.md        # [MODIFY] 三档报价表、目标价分析五维、待核项加最高优先级卡口、供应商矩阵指针
└── MEMORY.md                                # [MODIFY] Deal 10 索引摘要改为 528.35 口径并提目标价前置
```

## 关键结构（字段契约）

```
quote_ladder:
  option_a: { usd: 528.35, status: "待发", pool: ".35", note: "对标 listing 597.99 的国内交货授权折扣" }
  option_b: { usd: 568.15, status: "备选", pool: ".15" }
  historical_anchor: { usd: 450.0, status: "2026-10-25 周日口径，未发出" }
gate_before_quote:
  - 平台 listing 锚价 597.99 / 596.15
  - 买家已知欧洲原厂价区间 1200 至 1800
  - 替代品同规格比价
  - 停机日损与采购量级
  规则：以上未分析完，不得发正式报价（用户 2026-10-26 指令）
```

## Agent Extensions

### Skill
- **ats-b2b-memory**
  - Purpose: 校对第 06 号档案的续编体例与编号连续性，确认新增「§七 上午更新」不破坏既有六节与附录结构，并检查技能 §2 总览与 §3 路由中的阿根廷行是否需同步三档报价。
  - Expected outcome: 给出可直接套用的插入位置与字段写法建议，确保 06 档案与技能索引口径一致。
