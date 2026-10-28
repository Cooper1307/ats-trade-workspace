# `.accio/` 目录说明

> 本目录是「Accio Work 平台侧」的项目配置层，照 `.codebuddy/` 的结构对齐建立（2026-10-22）。
> 目标不是复制一份，而是**让同一套业务资产在 Accio 里可用**，且不产生第二真源。

## 一、为什么不全量复制

`.codebuddy/` 下有 4 份规则（约 40KB）、25 个技能、61 天的记忆。直接复制到 `.accio/` 会出现三个已知问题：

1. **双份漂移**——本工作区已有先例：`ats-trade-skills/` 导出包与主源不一致，导致两个技能"已建未装"（见 `.codebuddy/skills/README.md` §三）。
2. **Token 浪费**——Accio 按需读文件，双份不会提升命中率，只会放大维护成本。
3. **规则冲突**——同一条红线两份表述，冲突时无优先级可依。

因此本目录的定位是：**入口 + 路由 + 平台差异**。正文一律留在 `.codebuddy/`。

## 二、目录职责

| 目录/文件 | 放什么 | 不放什么 |
| :--- | :--- | :--- |
| `ACCIO.md` | Accio 专属入口、能力对照、硬约束摘要 | 规则全文 |
| `rules/` | Accio 平台差异（沙箱/权限/渠道/子代理） | 业务规则正文（指 `.codebuddy/rules/`） |
| `skills/` | 桥接技能 `ats-workspace-router` + 技能索引 | 25 个技能的副本 |
| `agents/` | Accio Agent / 群聊角色描述卡 | CodeBuddy 的 frontmatter（`tools`/`agentMode` 在 Accio 无效） |
| `automations/` | 定时任务的规范与登记 | 任务实际调度（在 Accio 自动化里创建） |
| `commands/` | 复制粘贴用快捷指令卡 | 斜杠命令定义（Accio 不支持） |
| `memory/` | 记忆分层说明、写入规则 | 长期记忆正文（在 `.codebuddy/memory/`） |
| `plans/` | Accio 侧计划规范与模板 | 既有计划归档 |
| `scripts/` | Accio 专用脚本 | 通用脚本（`.codebuddy/scripts/`） |
| `CHANGELOG.md` | 本目录自身变更 | 业务变更（`.codebuddy/CHANGELOG.md`） |

## 三、冲突优先级

```
业务事实 / 红线  →  .codebuddy/rules/*.md 与 03_distilled/（真源，最高）
平台能力边界    →  .accio/rules/accio_deltas.md（Accio 沙箱/权限限制优先，属"物理约束"）
技能执行细节    →  .codebuddy/skills/<name>/SKILL.md
本目录文档      →  仅解释与路由，不得反向覆盖上述三层
```

## 四、维护约定

1. **新增技能**：只改 `.codebuddy/skills/` 与本目录 `skills/README.md` 的索引，不在 `.accio/` 建副本。
2. **新增规则**：业务规则进 `.codebuddy/rules/`；只有"Accio 平台特有"的约束才进 `rules/accio_deltas.md`。
3. **引号写法**：跨目录引用统一写绝对项目路径或 `.codebuddy/...` 形式，不写 `../` 相对路径（跨工具会失效）。
4. **改完登记**：任何对本目录的结构性变更，追加 `CHANGELOG.md` 一行。
5. **不提交运行时缓存**：`.accio/plugin-state/` 是插件主机写入的缓存，不属配置，不应入库。

## 五、首次接入步骤（Accio 桌面版）

1. 工作目录选 `D:\MyData\projects\01-活跃项目\07_外贸业务`。
2. 会话首条消息：`读 .accio/ACCIO.md 与 AGENTS.md，然后待命`。
3. 技能页 → 安装本地技能 → 选 `.accio/skills/ats-workspace-router`。
4. 需要群聊时，按 `.accio/agents/` 的角色卡创建 Agent（2–3 人起步）。
5. 需要定时任务时，按 `.accio/automations/registry.md` 在自动化页面建，并在登记表回填 job 名。

## 六、可信来源说明

- **Accio 平台能力**（技能三级体系、群聊/子代理、自动化本地执行与补跑、渠道、沙箱）：来自 Accio Work 官方帮助中心，`https://www.accio-ai.com/work/doc`。
- **业务规则与技能清单**：来自本工作区 `.codebuddy/` 与 `03_distilled/`，未经改写。
- 本目录**未验证**的假设已显式标注（例如"Accio 是否自动加载 `ACCIO.md`"——未验证，故按"显式读取"设计）。
