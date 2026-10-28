# `.accio/rules/` · 规则路由

本目录**不存放**业务规则正文。业务规则真源在 `.codebuddy/rules/`。

## 一、按任务找规则

| 我要做 | 读哪个 | 位置 |
| :--- | :--- | :--- |
| 任何交付前的通用红线（保真/分级/英文标准/质量门禁） | `project_rules.md` | `.codebuddy/rules/project_rules.md` |
| 发票 / 装箱单 / PI / 合同审核（R1–R15） | `trade-doc_rules.md` | `.codebuddy/rules/trade-doc_rules.md` |
| 上架方案 / 改图指令 / 报价定价 / 买家回访话术 | `cooper_ops_persona.md` | `.codebuddy/rules/cooper_ops_persona.md` |
| Accio 平台限制（沙箱、权限、渠道、子代理、技能层级） | `accio_deltas.md` | 本目录 |

## 二、冲突优先级

1. **业务事实与红线**：`.codebuddy/rules/` + `03_distilled/` 最高。
2. **平台物理约束**：`accio_deltas.md`——Accio 跑不通的动作不能硬承诺（例如盘外路径写入、未授权发送）。
3. **本目录其余文档**：只做解释，不得反向覆盖。

## 三、写规则的门槛

进 `accio_deltas.md` 的内容必须满足：**只在 Accio 上出现、CodeBuddy 或多工具环境没有**。否则请写进 `.codebuddy/rules/` 对应文件，避免两处维护。

## 四、`cooper_ops_persona.md` 的双轨红线（易串轨，提前提醒）

- **轨道 A**：发品与 Listing 方案——文档全量迭代。
- **轨道 B**：客户回访 / CRM 沉淀 / 商机承接——单气泡交互。

两轨结构互斥。Accio 群聊里 TL 汇总时最容易把 B 轨的单气泡要求套到 A 轨文档上，交付前请自查一遍。
