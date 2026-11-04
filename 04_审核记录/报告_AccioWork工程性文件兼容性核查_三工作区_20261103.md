# 报告 · Accio Work 工程性文件兼容性核查（三工作区）· 20261103

> 类型：报告 ｜ 对象：`07_外贸业务`、`01_翻译业务/中英剧本MTPE`、`02_独立站` ｜ 日期：20261103 ｜ 执行：Accio Work 会话（本机 Windows / PowerShell 7）
> 证据方式：只读遍历目录与文件、比对 Accio Work 实际运行态（`~/.accio/accounts/.../agent-core`、已注入技能清单、定时任务接口返回），未修改任何被检文件，未删除任何文件。

---

## 一、结论先行

| 工作区 | 是否有 `.accio/` | Accio Work 可用性 | 主要问题 |
|---|---|---|---|
| `D:\MyData\projects\01-活跃项目\07_外贸业务` | 有，结构完整 | **可用**，但存在 5 类偏差 | 技能双库分叉、入口文档引用失效、hooks/rules/commands 属其他 IDE 约定不被 Accio 执行、memory 双写分叉 |
| `D:\MyData\projects\01-活跃项目\01_翻译业务\中英剧本MTPE` | **无** | **不可直接协作**（无 Accio 入口） | 只有 `.agent/.antigravity/.codebuddy/.qoder/.trae/.workbuddy*/.writing`，无 Accio 侧口径 |
| `D:\MyData\projects\02_独立站` | **无** | **不可直接协作** | 只有 `.codebuddy/.git/.tools` |

一句话：**外贸业务工作区的 `.accio/` 是"文档型适配层"，不是 Accio Work 的运行态载体**。Accio Work 真正加载的是账号目录下的 agent-core（技能、记忆、反思）与插件目录，工作区 `.accio/` 只作为项目入口说明被"按需读取"。这一点在 `.accio/ACCIO.md` 里被部分写对了，但有四处与实际运行态不符，需修正预期（不改也能用，只是别指望它自动生效）。

## 二、Accio Work 的真实加载面（实测）

| 项目 | 实测位置 | 本次会话证据 |
|---|---|---|
| Agent 工作区 | `C:\Users\Lenovo\AccioWork\2026-11-03-23-33-32-757-4fba9e43` | 环境信息直接给出；本次任务中间产物落此 |
| 技能真源 | `~\.accio\accounts\1789756650\agents\MID-13756650U1789119-D6A076-6967-501B52\agent-core\skills` | 已注入技能清单与此目录一致（49 个条目） |
| 记忆 | 同目录 `MEMORY.md`、`USER.md`、`diary\YYYY-MM-DD.md`、`REFLECTION_MEMORY.md` | 会话注入的记忆条目与 diary 日期（至 2026-10-28）对应 |
| 插件 | `~\.accio\accounts\1789756650\plugins\installed\*` | 国际站生意助手 / Accio Sourcing / 飞书 / GitHub / Gmail / Google Drive / GEO 等 |
| 定时任务 | 账号级 `automations/jobs.json` | 实测 1 条：`ats202505 · icbu 经营数据采集`，**已停用**，`nextRunAt=null` |
| 工作区 `.accio/` | **不会被自动执行** | 本次会话开始时未自动注入 `AGENTS.md` / `.accio/ACCIO.md` 内容，需显式读取 |

## 三、逐项兼容性问题

### A. 技能双库分叉（外贸业务，影响最大）
- 工作区 `.accio/skills/` 有 **45** 个技能，Accio 实际加载的 `agent-core/skills/` 有 **49** 个条目（含 assets/references/scripts/templates 4 个非技能目录）。
- **仅存于工作区、Accio 不会自动命中（6 个）**：`chat-voice-mirror`、`deal-folder-hygiene`、`evidence-first-no-guess`、`plain-idiomatic-copy`、`wiring-diagram-i18n`、`workspace-governance`。
- **仅存于 Accio、工作区没有（6 个）**：`adaptive-chat-conciseness`、`alibaba-im-compliance-guard`、`ats-delivery`、`external-ai-context-handoff`、`message-time-context-guard`、`whatsapp-chat-intake-guard`。
- 结论：**两处技能已经在双向漂移**，工作区 `.accio/skills/` 不能作为技能正本使用。
- **[建议] 处理**：把"技能正本"锁在 agent-core，工作区只留一份 `SKILL_INDEX.md` 索引（含同步时间）；若要恢复那 6 个能力的可用性，通过 Skill 安装流程装回 agent-core，不做手工目录复制。

### B. 入口文档的失效引用（外贸业务）
- `.accio/ACCIO.md` §5 写「默认安装 `.accio/skills/ats-workspace-router/` 一个技能即可覆盖全部 25 个既有技能」——实测 **该目录不存在**，且"25 个"与当前 45/49 的实际情况不符。
- 同文件 §0 称 `AGENTS.md` 在 Accio 会话"按工作区加载"——实测 **未自动加载**（本次会话即为例）。
- **[建议] 处理**：ACCIO.md 改为「会话开头显式让 Accio 读 `.accio/ACCIO.md` + `AGENTS.md`」，删除 router 相关段落或标注为历史方案。本轮**未改写**（属你方文档，待批准）。

### C. 其他 IDE 约定在 Accio 中不生效（外贸业务）
`.accio/hooks/`（`policy.py`、`safe_cmd.py`、`post_cmd.py` + `__pycache__/cpython-313`）、`.accio/rules/`、`.accio/commands/`（斜杠命令卡）、`safe_commands.json` 均为 CodeBuddy 期约定。Accio Work 有自己的 Hook 与门禁机制，**不会加载工作区 hooks**。
影响：你以为在生效的命令白名单/红线拦截，在 Accio 会话里其实没跑。
**[建议] 处理**：在 ACCIO.md 明确标注这些目录为"历史约定，仅 CodeBuddy 生效"，并把关键红线（零度忠实、禁删除、脱敏、汇率唯一源、时间只取系统时间）改写成 Accio 侧可读的入口清单，由会话显式加载；本轮我已通过 `_扩展编写契约_20261103.md` 对知识库任务这样做了。

### D. 记忆双写分叉（外贸业务）
`.accio/memory/` 最后日为 `2026-10-26`；Accio agent-core `diary/` 最后日为 `2026-10-28`；`.codebuddy/memory/` 另有 `2026-11-02.md`。**三处记忆在分叉**，且 `.accio/memory/MEMORY.md`(17867B) 与 `.codebuddy/memory/MEMORY.md`(21597B) 内容已不同。
**[建议] 处理**：定一个唯一真源（建议 `.codebuddy/memory/`，Accio 通过显式读取消费），`.accio/memory/` 归档冻结，避免三写。

### E. 工作区内的运行态垃圾目录（外贸业务）
`.workctl_tmp/`（本地数据查询缓存，含 425KB 单件）、`.scheduled-workflows/generic/traces/`（43 个 trace，最大 578KB）、`.buyer-execution-hooks/`（10 个哈希目录）、`.bgcheck_runs/`。均为工具运行态，已 gitignore，但体积可观且**不含业务真源**。
**[建议] 处理**：按"只归档不删除"原则，把 `traces` 与 `local-data/query-results` 移入 `05_归档/批次_YYYYMMDD_工具运行态/` 并留映射表；本轮**未移动**。

### F. 另两个工作区缺 Accio 入口
- MTPE：无 `.accio/`，且存在疑似历史重复目录 `D:\MyData\projects\大三下\中英剧本MTPE`（仅 `.obsidian/.writing` + 0 字节 `未命名.md`）→ **[建议] 归档**该空壳，不删除。
- 独立站：无 `.accio/`，`工作流.md`/`工程线.md`/`README.md` 为现有真源，缺 Accio 侧口径。
- **[已执行]** 本次已为两者**新增** `.accio/ACCIO.md`（纯新增，不改任何存量文件），内容遵循外贸业务工作区的"单一真源 + 只写差异层"原则。

## 四、可直接粘贴的 Accio 会话开场（三工作区通用）

```
读 <工作区绝对路径>\.accio\ACCIO.md 和根目录 AGENTS.md（或 README.md），
按其中的红线与目录约定执行本次任务；不确定项标【待核实】，禁止删除任何文件。
```

## 五、Accio Work 是什么（本次核查采用的判定基准）

Accio Work 是面向阿里国际站等跨境经营场景的 AI 工作台式 Agent 产品：以 Agent + 插件（Skill/Connector）+ 本地工作区 + 定时任务 + 渠道触达为组合能力，技能与记忆落在账号目录的 agent-core，插件提供平台业务能力（发品、诊断、RFQ、广告、物流、数据参谋等）。判定"是否兼容"的标准因此是**三条实测**：入口是否被加载、技能是否在 agent-core 被注入、定时任务是否进了账号级调度器——而不是工作区里有没有一个 `.accio/` 目录。

## 六、状态汇总

| 动作 | 状态 |
|---|---|
| 三工作区工程性文件遍历与判定 | 已执行（只读） |
| MTPE / 独立站 `.accio/ACCIO.md` 新增 | 已执行（纯新增） |
| 技能/记忆/hooks 三项分叉的整改 | 待批准 |
| 运行态目录归档 | 待批准（不会删除） |
| 联网核对 Accio Work 官方文档 | **未执行**：本次判定全部以本机实测运行态为证据（见第二节与第五节），未引用外部文档。若你要对外解释口径来源，可另行让我补一次官方文档核对并留链接 |
