---
name: token开销优化顶层方案_20261108
overview: 把「每次开局必进上下文的内容」和「按需才读的内容」分开量与分：常驻压到 43KB 以内、工具输出改成先给结论、重复读取消掉，同时用门禁守住不让反弹；质量约束一条不减，响应速度不变。
todos:
  - id: plan-and-measure
    content: 用 [skill:evidence-first-no-guess] 与 [subagent:code-explorer] 复核读数，落盘顶层方案与实测清单
    status: completed
  - id: batch-one
    content: 用 [skill:ai-assistant-workspace] 核实加载边界，外迁两份归档清单并同步13处路径，扩展预算断言
    status: completed
    dependencies:
      - plan-and-measure
  - id: batch-two
    content: 用 [skill:humanize] 合并重复条款、分层变更记录与待办，逐条比对保证条款不减
    status: completed
    dependencies:
      - batch-one
  - id: batch-three
    content: 索引化长期记忆，用 [skill:humanize] 瘦身技能总目录与三个大技能
    status: completed
    dependencies:
      - batch-two
  - id: batch-four
    content: 用 [skill:engineering-ops] 改工具为摘要输出与批量扫描，新增记账工具并接进自检
    status: completed
    dependencies:
      - batch-three
  - id: verify-push
    content: 跑十项验收与耗时对比，同步两侧，用 [skill:repo-sync] 与 [skill:self-improvement] 提交推送并记日记
    status: completed
    dependencies:
      - batch-one
      - batch-two
      - batch-three
      - batch-four
---

## 产品概述

给「07_外贸业务」工作区做一次以省 token 为核心的顶层设计：先摸清每次会话里字到底花在哪，再定一套能长期生效的规矩和自动检查，让助手开局少背东西、找资料少走弯路、工具少说废话，同时该守的规矩一条不少、该多快还是多快。

打个比方：以前助手进门要背整本手册，以后只带一张门禁卡和一张地图；要用哪一章再翻哪一章，仓库里的旧册子不再跟着进门。

## 核心功能

- **消耗清单与量化指标**：列出每次开局必读、按需才读、纯属浪费三类环节，给出可复跑的数字目标，不靠印象估。
- **三层加载**：开局必读层只放硬约束；按需层用短索引指向具体内容；归档层永不进上下文。
- **输出与调用瘦身**：检查工具默认先给结论，明细按需再出；同类重复结果合并成一行；多个查询合成一次扫描。
- **自动防线**：新增记账工具与预算断言，超预算就拦下并给出可执行的下一步，防止日久反弹。
- **质量与时效不降**：所有内容只搬不改、原位留指针、逐批可整笔退回；每项改造前后实测耗时，不达标不合并。
- **落地与收益评估**：四批实施路径、每批验证口径、关键约束与按月估算的节省量。

## 一、技术栈选型

沿用工作区既有做法，不引入新框架、新依赖、新规则目录。

| 项 | 选择 | 依据 |
| --- | --- | --- |
| 文档与配置载体 | Markdown 纯文本、`rules/` 与 `CODEBUDDY.md` 自动加载 | 平台固定行为，实测 `rules/*.md` 与 `CODEBUDDY.md` 每次开局进上下文 |
| 记账与验收脚本 | Python 3，复用 `tools/ux_verify.py`、`config_sync.py`、`skills_sync.py` | 已有十项验收与双侧一致检查，扩展即可 |
| 输出瘦身 | 现有 `pollution_scan.py`、`who_mentions.py`、`inbox_check.py`、`scope_common.py` | 已支持说人话与 `--json`，加摘要层与批量层 |
| 内容搬运 | 按行号整段搬移加 MD5 双端校验（2026-11-05 persona 切片先例） | 那次把 188 行逐字重录移出 `rules/`，80.6 降到 62.5KB，路径已验证 |
| 版本控制 | 精确路径暂存，每批一个提交 | 工作区有并发会话在写，禁 `git add -A` |


## 二、实现思路

**先量、再分层、后上锁**。当前常驻 67.7KB（rules 64.3 + CODEBUDDY 3.4），目标 43KB；技能正文 400KB、CHANGELOG 130KB、日记 215KB 属按需层，问题不在体积而在「找之前先读一大本目录」。

关键决策与取舍：

1. **不靠删约束换 token**。所有迁移都是整段搬走加原位留指针加校验；`ux_verify.py` 现有「11 项约束关键词全在」断言正是防偷工的锁，本轮扩展它而不是绕过它。
2. **归档清单用「移出 rules/」而不是「靠 `_` 前缀不加载」**。平台是否忽略 `_` 前缀至今未验证，把两份清单搬到 `rules_archive/` 才是不依赖假设的做法。
3. **规则单一真本**。`AGENTS.md` 与 `project_rules.md` 重复写目录、索引、红线；合并到跨工具共享的 `AGENTS.md`，另一处只留指针。
4. **工具输出默认摘要化**。一次污染扫描可吐 166 行，其中 50 行是同后缀残渣，信息量约三行。默认给「哪类几处、要不要紧、下一步」，明细走 `--detail`。
5. **批量替代重复全仓扫描**。逐件体检 26 个文件要跑 26 次 `git grep`；改成一次 grep 复用结果，复杂度由 O(件数乘全仓) 降为 O(全仓)。

性能与可靠性：常驻内容按字节实测；工具耗时逐项用计时对比；`token_budget.py` 输出不超过 10 行，避免记账本身变成新开销；每批独立提交，失败可 `git revert` 整笔退回。

## 三、实施要点（防回退）

- 开工前查近十分钟写入与 `git status`；并发在写的 `00_Inbox/2026年10月28日商品优化/`、`00_Inbox/客户档案/`、`.codebuddy/plans/` 一律不碰。
- 改 `.codebuddy/` 后必跑 `config_sync.py --apply` 同步 `.accio/`，再跑 `--check`；技能文件改动后跑 `skills_sync.py --check`。
- 13 处 `rules/_xxx.md` 路径引用要逐处改指 `rules_archive/`，改完用 `who_mentions.py` 复扫归零。
- md 内容一律手写工具改；脚本只做搬运与计数，沿用已登记的例外口径（按行号搬运、零字节改写、回填校验）。
- 记账与日志只输出结论与增减，不打印整份文件内容，不记密钥与个人信息。
- 影响范围控制：不动 `01_原始素材/`、红线区、业务话术、单证字段、价格质保口径；不改技能功能行为，只做分层。

## 四、架构设计

```mermaid
flowchart TD
A[会话开局] --> B[第一层 常驻不超过43KB CODEBUDDY分诊表与规则真本]
B --> C{要做什么}
C -->|查规矩| D[第二层 按需读 AGENTS MEMORY索引 当前待办 技能速查]
C -->|查业务| E[第二层 业务域 00_索引]
D --> F[执行]
E --> F
F --> G[第三层 归档 rules_archive references tools归档 旧日记 旧变更记录]
F --> H[token_budget记账 输出不超过10行]
H --> I{超预算}
I -->|是| J[ux_verify预算断言拦下并给出下一步]
I -->|否| K[通过]
```

数据流一句话：第一层只回答「哪些规矩不能破」，第二层按任务取具体内容，第三层永不进上下文；收尾用 `token_budget.py` 记账，用 `ux_verify.py` 守住不回退。

## 五、目录结构（本轮涉及文件）

```text
07_外贸业务/
├── .codebuddy/
│   ├── CODEBUDDY.md                      # [MODIFY] 39 行分诊表保持不变，仅加一行指向记账命令
│   ├── rules/
│   │   ├── project_rules.md              # [MODIFY] 与 AGENTS 重复的条款改为指针；本地层「说话与动手」保留
│   │   ├── cooper_ops_persona.md         # [KEEP] 已切片去重，正文不动
│   │   ├── trade-doc_rules.md            # [KEEP] 单证硬约束，不动
│   │   ├── _占位符清单.md                 # [MOVE] 6.6KB 归档清单，移出自动加载目录
│   │   └── _填充确认清单.md               # [MOVE] 7.6KB 归档清单，移出自动加载目录
│   ├── rules_archive/                    # [MODIFY] 接收上述两份，原位各留一行指针
│   ├── memory/
│   │   ├── MEMORY.md                     # [MODIFY] 21.5KB 拆成不超过6KB索引层，每条一行加指针
│   │   ├── topics/                       # [NEW] 业务知识点专题层，按需才读
│   │   └── 2026-*.md                     # [KEEP] 26 份日记全量保留，接手只读当日
│   ├── todo.md                           # [MODIFY] 只留当前阶段与未完成项，目标不超过10KB
│   ├── todo_archive.md                   # [NEW] 历史阶段折叠存放
│   ├── CHANGELOG.md                      # [MODIFY] 只留近30天，目标不超过25KB
│   ├── CHANGELOG_archive.md              # [NEW] 旧条目原样搬入
│   ├── skills/
│   │   ├── README.md                     # [MODIFY] 23KB 总目录改为一行一技能加触发词，目标不超过10KB
│   │   ├── skill-creator/SKILL.md        # [MODIFY] 33.5KB 拆速查版与按需细则
│   │   ├── self-improvement/SKILL.md     # [MODIFY] 18.3KB 同上
│   │   ├── skill-finder/SKILL.md         # [MODIFY] 17.7KB 同上
│   │   └── 各技能/references/            # [NEW 部分] 细则落点，技能命中后才读
│   └── safe_commands.json                # [KEEP] 只读白名单，降 token 不牺牲安全
├── .accio/                               # [MODIFY] 由 config_sync.py --apply 同步，内容与真源一致
├── AGENTS.md                             # [MODIFY] 规则单一真本，17KB 降到不超过12KB；§一读文件顺序改按需
├── 00_工作区导航.md                       # [MODIFY] 加一句记账命令入口，保持不超过120行
├── tools/
│   ├── ux_verify.py                      # [MODIFY] 第4项扩为预算制：常驻上限、无归档文件、规则不重复、约束关键词不减、默认输出行数
│   ├── token_budget.py                   # [NEW] 一次跑出开局必读、按需层、与上次增减；不超10行，超预算返回1
│   ├── pollution_scan.py                 # [MODIFY] 默认摘要，明细走 --detail；同类结果合并计数
│   ├── who_mentions.py                   # [MODIFY] 支持多文件名一次 grep 复用结果
│   ├── inbox_check.py                    # [MODIFY] 内部改批量调用，去掉逐件循环
│   ├── config_sync.py / skills_sync.py   # [KEEP] 用于两侧同步
│   ├── scope_common.py                   # [KEEP] 共用清单，供记账工具复用
│   ├── 00_索引.md                         # [MODIFY] 登记 token_budget 与四条常用命令变化
│   └── _archive/                         # [KEEP] 一次性脚本归集处
├── 04_审核记录/
│   ├── 00_索引.md                         # [MODIFY] 登记本轮方案与执行报告
│   └── 01_体检/
│       ├── 方案_token开销优化_20261108.md        # [NEW] 顶层设计：消耗清单、指标、架构、路径、收益
│       ├── 清单_token消耗实测_20261108.md        # [NEW] 每层体积、耗时、重复项与引用普查读数
│       └── 报告_token优化执行_20261108.md        # [NEW] 四批前后对比、耗时对比、验收与回滚
└── .codebuddy/CHANGELOG.md / todo.md / memory/2026-11-08.md  # [MODIFY/NEW] 变更、阶段、日记
```

## 六、量化指标与预期收益

| 指标 | 现状 | 目标 | 口径 |
| --- | --- | --- | --- |
| 开局常驻 | 67.7KB | 不超过43KB | `ux_verify` 实测 `rules/*.md` 与 `CODEBUDDY.md` 之和 |
| 常驻内归档内容 | 14.2KB | 0 | `rules/` 内无 `_` 开头文件 |
| 规则重复 | 两份 | 单一真本 | 关键条款 grep 计数 |
| 体检默认输出 | 166 行以上 | 不超过12 行 | 工具默认输出行数 |
| 全仓扫描次数 | 体检 26 次 | 1 次 | 批量复用 |
| 污染扫描耗时 | 11.9 秒 | 不超过3 秒或改按需触发 | 前后计时 |
| 接手必读量 | 约 60 至 80KB | 不超过35KB | MEMORY 索引加当日日记 |


按中文约每 token 1.6 字符估：每次开局省约 8 至 12K token，一次接手省约 20 至 28K，一次体检查询省约 6 至 9K；每月 60 次会话约省 1.8 至 2.8M token。质量侧用约束关键词与条款逐条比对守，时效侧用逐项计时对比守，任一不达标即不合并该批。

## Agent Extensions

### Skill

- **evidence-first-no-guess**
- Purpose: 复核每层文件体积、工具耗时、重复条款计数与 13 处路径引用，所有数字以实测为准。
- Expected outcome: 产出可复跑的消耗实测清单，每个目标值都能当场验证。
- **ai-assistant-workspace**
- Purpose: 核实 `rules/` 与 `CODEBUDDY.md` 的自动加载范围、`alwaysApply` 取值含义，以及跨平台投喂时本地层的剔除边界。
- Expected outcome: 明确「哪些改动会真正减少开局上下文」，避免把内容搬进另一个仍被自动加载的目录。
- **file-first-deliverable-guard**
- Purpose: 把顶层方案、实测清单与执行报告写成物理文件并登记审核记录索引。
- Expected outcome: 三份正式产物落盘可查，不停留在对话里。
- **engineering-ops**
- Purpose: 处理精确暂存、按行号搬运脚本、中文路径、被忽略文件混入参数导致整条命令失败等已知坑。
- Expected outcome: 零误改零覆盖，每批一个提交可整笔退回，暂存区不含并发会话内容。
- **repo-sync**
- Purpose: 推送前三查（大文件、敏感形态、意外文件）与推送序列。
- Expected outcome: 门禁通过后一次干净推送。
- **self-improvement**
- Purpose: 把「不删约束换 token」「移出目录而非靠前缀」「记账工具自身也要省字」写入当日日记。
- Expected outcome: 11-08 日记含事实、判断依据、教训与后续。
- **humanize**
- Purpose: 让新增的索引层、速查版与方案正文保持短句、有判断、无套话，用词难度与用户一致。
- Expected outcome: 新写内容读起来是工作说明，不是汇报材料。

### SubAgent

- **code-explorer**
- Purpose: 普查 `rules/_xxx.md` 的 13 处引用方、`AGENTS.md` 与 `project_rules.md` 的重叠条款，以及迁移后的残留。
- Expected outcome: 给出改前引用清单与改后残留清单，目标为零残留、零漏条、零断链。