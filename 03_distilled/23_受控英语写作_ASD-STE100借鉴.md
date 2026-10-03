# 23 · 受控英语写作 ASD-STE100 借鉴（对外技术文本用，文学性文本禁）

> 来源：Karpathy 推文（原文未达，⚠【待核-原文未达】）+ ASD-STE100 官方站 / Wikipedia 核查（2026-10-03）+ 社区 Skill `danyuchn/asd-ste100-skill`（MIT，已核实）
> 存档源文件：`98_外部规范存档/ASD-STE100/ASD-STE100_Issue9_核查源文件_20261003.md`（**默认不加载**）
> 本卡是**可执行口径**；与 `rules/project_rules.md` §商务英文写作标准 互补，不替代（现有 §已含单句 ≤25 词、主动语态优先、去 AI 痕迹等项）。
> 官方原文 Issue 9 需申请获取，⚠ 本卡不含逐条规则，不作为"符合 ASD-STE100 官方合规"的证据。

---

## 一、一句话结论

STE 的**纪律**（一句一事、动作执行者明确、同一概念全程同名、不为好看而轮换同义词）值得用到**说明书式技术文本与给 AI 的指令**上；STE 的**词汇管制**（约 900 词表 + 词性词义锁定）**不适用于**本工作区绝大多数对外文本。

## 二、适用范围（必须先判定，见下节禁用表）

**该用（Strict 级）**：
1. 说明书式技术文本：设备安装/操作/保养步骤、接线说明、故障排查步骤、参数表旁的使用说明。
2. 给 AI / 脚本的**指令与提示词**：`.codebuddy/rules/`、skill 正文、Prompt 模板、工具描述、报错信息、Agent 间交接指令。
3. 审核报告的**问题项描述**（结论仍按 `[建议]`，不改事实）。
4. 内部 SOP / 作业指导（`03_distilled` 里的执行类文件）。

**只借句法、不锁词（STE-flavored 级）**：
- 正式商务邮件、开发信、报价邮件、跟进话术（保 F4 可调的语气与寒暄）。
- 阿里平台标题与卖点（受平台字符数/关键词规则约束，见 `10_`、`13_`）。
- 审核报告正文与 `[建议]` 句。

**明确禁用（不得因本卡改写）**：
| 文本类型 | 原因 |
|---|---|
| 三德产品册意语等**本地化文学化文案** | 语言性/文学性表达，STE 天生僵硬（`humanize` 与 F1–F4 口径优先） |
| 详情页卖点文案、社交媒体、开发信正文 | 依赖语气与感染力，压缩会杀掉说服力 |
| 微信/内部中文沟通 | 与英语受控规范无关 |
| 任何**含金额、日期、单号、HS Code** 的文本 | 句法改写会诱发改值风险，一律保真不动（红线第 1 条） |
| 交付前定稿文本 | 改写即引入新错误，只在草稿阶段做 |

## 三、五条可直接落地的借鉴（低风险、收益明确）

1. **一句一事**：一个句子只放一个动作/一个条件。操作步骤禁止"…，然后…，并…"串在一个长句里。
2. **动作执行者必须出现**：`ATS shall issue the PI within 3 working days.` ✅ / `The PI will be issued within 3 working days.` ❌（谁做的？）。负面信息（延误/出错）也点名主体，不用被动弱化主语。
3. **同一概念全程同名**：同一份文件/同一段对话里，产品名、型号、部件名、术语表词、币种写法**不轮换同义词**。⚠ 这条与"去 AI 味/避免同义词堆叠"方向相反——本工作区取**术语一致优先，文采次之**：`project_rules` 的 F2 锁定不译 + 本条合并执行。
4. **不省成分**：不因句子短而省主语、动词、冠词（`Do not operate the forklift without the seat belt installed.`）。
5. **长句拆点**：超过 25 词的句子优先拆分；一段只讲一件事，段落 ≤ 6 句（与现有 §商务英文第 1 条同向，可直接引用）。

**STI 式反例 → 正例（工作区场景）**

| 场景 | ❌ | ✅ |
|---|---|---|
| 保养步骤 | `Before operating, the battery must be charged and the connector must be checked, otherwise damage may occur.` | `Charge the battery. Check the connector. If you do not check the connector, the charger may fail.` |
| 交期说明 | `Delivery is expected to be completed within approximately 25–30 days after receipt of the deposit, subject to production schedule.` | `We complete delivery in 25 to 30 days. We count from the day that we receive the deposit. Production schedule can change this date.` |
| 审核意见 | `The information provided appears to be inconsistent with the attached documents and should be verified.` | `Field 9 does not match Field 3. Verify Field 9 against Field 3.` |

## 四、给 AI 的指令文本：可直接用的三条硬要求

写进 `rules/` / skill / prompt 模板时追加：

- 一条指令只要求一个动作；不把三件事塞进一条 prompt 要求里。
- 明确执行者与触发条件（"当 X 时，先 A，再 B"）。
- 输出格式用**垂直列表/表**呈现，不要用长串复合名词描述（如"出口包装箱填充物缓冲方案"→ 用表头 + 行列）。

## 五、表达形式选择（Karpathy 观点，已按工作区改写）

STE 之外的补充建议：**能用图/表就别用长段文字；能用交互页就别用静态图**。本工作区已有落地形态，直接复用不新建工具：

| 需求 | 复用现成资产（不要另写一次性脚本） |
|---|---|
| 需要看改动/对比 | `07_工作台` 审校 + `04_审核记录/` 报告 |
| 需要看图解/接线/结构 | `tools/` 下 SVG 调优脚本 + `08_生图工作流/` |
| 需要交互演示（例：阶梯价怎么算） | 单页 HTML（工作区已有 `render_spec.html`、工作台单页应用范式） |
| 技术报告 | Markdown / 静态 HTML，公式用 TeX 记法，导出 PDF |

⚠ 结论：**不为单次讲解专门做视频/动画**。工作区交付对象是买家与单证，3Blue1Brown 式投入产出不成立——除非用户点名。

## 六、自查清单（写完技术类英文后过一遍）

- [ ] 有没有一句话塞了多个动作或条件？
- [ ] 每句的动作执行者是不是明确的（不是 "the machine" / "it"）？
- [ ] 同一概念有没有换过名字？
- [ ] 有没有为了短而省主语/动词/冠词？
- [ ] 有没有 > 25 词或含多重条件的句子？
- [ ] 有没有被动弱化主语来掩盖责任方？
- [ ] 有没有把数值、日期、单号、单位顺手"优化"？（发现即停，按红线处理）

## 七、核查与不确定项

| 项 | 状态 |
|---|---|
| Issue 9 / 2025-01-15 / ASD STEMG / 官方申请入口 | ✅ 已核实（asd-ste100.org） |
| 53 条规则、约 900 批准词、句长 20/25 词、被动仅执行者未知时使用、段 ≤ 6 句、复合名词 ≤ 3 词 | ✅ 已核实（Wikipedia + 官方页面） |
| "约 1200 个建议避免词" | ⚠【待核】官方与 Wikipedia 均无此数字，对外勿引 |
| 完整 Part 1–5 / Rule 1–16 逐条目录 | ⚠ 未获取，需官方 PDF |
| Karpathy 推文原文与其"80% ASD-STE100"表述 | ⚠【待核-原文未达】，X 需登录；本卡按二手转载口径使用，标注为经验性借鉴 |
| 社区 Skill 的两模式划分与 linter 能力边界 | ✅ 已核实（github.com/danyuchn/asd-ste100-skill，2026-10-03） |
