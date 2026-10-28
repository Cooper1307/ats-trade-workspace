# `.accio/agents/` · Accio Agent 与群聊角色卡

> CodeBuddy 的 `.codebuddy/agents/*.md` 用 frontmatter 定义子代理（`tools` / `agentMode`），**Accio 不支持这些字段**。
> 本目录把同一角色改写为 Accio 可直接粘贴的**角色描述（Role Description）**，能力边界靠描述＋技能勾选表达。

## 一、怎么用

1. Agents 页面 → 新建 Agent（或群聊时添加成员）
2. 把角色卡顶部「角色描述（粘贴用）」整段贴进 Role Description
3. 在 **管理技能** 里勾选该角色需要用到的技能（见各卡「所需技能」）
4. 群聊时给 TL 的指令写明：读取 `.accio/agents/<卡名>.md` 作为成员设定

## 二、Accio 侧事实约束（写卡时必须遵守）

| 项 | 约束 |
| :--- | :--- |
| 群聊规模 | 上限 9 名成员；建议 2–3 人起步，超过 7 人协调成本明显上升 |
| TL 与成员 | TL 用任务派送工具分配，成员之间不能互相 @；成员可被用户 @ 直接唤起 |
| SubAgent | `explore` / `bash` / `browser` / `general` 四类，最多两层，不能嵌套 |
| 工具继承 | Agent 继承所选模板的工具集；Reviewer 类模板通常只读，需要写入要选带编辑能力的模板 |
| 上下文 | 群聊消息所有成员可见；子代理**看不到**群聊上下文，任务里必须写全路径与目标 |

## 三、现有角色卡

| 角色卡 | 定位 | 所需技能（`.codebuddy/skills/` 或插件） |
| :--- | :--- | :--- |
| `trade-reviewer.md` | 单证与商务英文审核师（字段 / 英文 / 反幻觉三维度） | `alibaba-listing-guard`、`web-verify`、`humanize`、`b2b-email-composer` |
| `listing-ops-operator.md` | 上架操盘手（轨道 A 发品全量文档 / 轨道 B 回访单气泡） | `listing-ops-workflow`、`alibaba-listing-guard`、`image-edit-brief`、`ats-alibaba-kb` + 插件「国际站智能发品」 |

## 四、推荐群聊配置

| 业务场景 | TL | 成员 |
| :--- | :--- | :--- |
| 新产品上架 | 上架操盘手 | 审核师 + 素材/改图（可用 SubAgent `general`） |
| 单证出货把关 | 审核师 | `explore` SubAgent 取主数据；无需额外成员 |
| 客户询盘批量甄别 | 上架操盘手 | 审核师（英文质量）+ 插件「买家背调」 |

> 原则：能用一个 Agent + 技能解决的，不要开群聊。任务拆分不稳定时，群聊只会增加往返。

## 五、维护约定

- 角色描述只写**职责、输入、输出、边界**，不写具体业务数值（数值在 `03_distilled/` 与规则里）。
- 新增角色卡：文件名用英文小写连字符；在第三节表格登记。
- 角色卡与 `rules/` 冲突时，以规则为准。
