---
name: plain-idiomatic-copy
description: >-
  对外文案「简明地道」写作与体检门禁。凡写或改西语 / 英语 / 其他外语 / 中文的 PI、形式发票、报价单、合同条款、
  商务邮件、WhatsApp 与 IM 话术、商详卖点、FAQ、产品说明、宣传文案，或用户提出「用词简单精确但要地道」
  「减少生僻词」「减少整页字数」「尽量精简」「别像机翻」「别像合同翻译腔」「风格别突变」「跟之前的语气一致」
  「术语统一」等要求时使用。提供：字数与句长预算、三语术语对照、生僻词/翻译腔禁用清单（写进断言）、
  单文件语言归属规则（一份单证一种语言）、版式与语域防漂移检查、以及可复跑的体检脚本
  scripts/copy_lint.py（词数 / 超长句 / 禁用词 / 术语混用 / 双语混排）。
---

# Plain & Idiomatic Copy · 对外文案「简明地道」门禁

## 0. 一句话宪法

**一句话说一件事，用商人日常说的词，不写合同翻译腔，不堆生僻词，能短就短；只改文字不改版式。**

配套两条不可让渡的底线：
- **信息不减**：精简 ≠ 删条款。该说的四件事必须留（见 §3）。
- **风格不突变**：版式、字号、配色、Logo/印章位置、章节顺序、既有商务口吻全部保持原样。

> 与其他技能的分工：本技能管**怎么说**；`commitment-guard` 管**能不能说**（利益承诺）、`fulfillment-risk-hedging-guard` 管**承诺到哪一步**（去绝对化）、`bilingual-delivery-guard` 管**中文对照必须给**、`enterprise-entity-guard` 管**主体抬头**。冲突时上述守卫优先，本技能只在其允许的范围内做减法。

---

## 1. 触发场景

| 场景 | 触发词 / 判断 |
| :--- | :--- |
| 起草或改写单证 | PI / 形式发票 / 报价单 / 合同条款 / 装箱单 / PO 确认 |
| 起草或改写对外沟通 | 邮件、WhatsApp、阿里 IM、展会跟进、催款、售后 |
| 起草或改写营销文案 | 商详、卖点、标题、FAQ、产品册、落地页 |
| 用户明确提出 | 「简单精确但地道」「减少生僻词」「减少字数」「精简」「别像机翻 / 合同腔」「风格别突变」「术语统一」 |
| 改价 / 改条款后 | 任何数字或条款变动，都要连带过一遍语言与字数体检 |

---

## 2. 七条硬规则

1. **一句一件事**：英文单句 ≤ 25 词，西语单句 ≤ 30 词，中文单句 ≤ 45 字。超了就拆句或删从句。
2. **一份单证一种语言**：英文件只放英文、西语件只放西语；只有**标题行**与**签署行**允许双语（`PROFORMA INVOICE / FACTURA PROFORMA`、`Authorized Signature / Firma Autorizada`）——这是既有风格锚点，不是双语堆叠的通行证。
3. **先删再加**：改稿顺序＝删重复 → 压措辞 → 换常用词 → 调版式；不允许为了"精简"先动字号。
4. **术语三语一一对应**：同一份文件内同一概念只用一个词；DAP / FOB / CIF / DDP 不得混用（见 `references/term_glossary.md`）。
5. **量词短语化**：并列参数用 `·` 分隔成短语而非整句（`J619001A201B · die-cast aluminum · yellow border, 3 sides · 30°`）。
6. **金额不写装饰尾数**（2026-10-28 用户定，对外对内都适用）：`420.00` → `420`、`76.00` → `76`；本身有实小数的照写（`1,288.49`、`98.58`、`1,807.07`、`450.50`）；同一份文件内行项与合计风格必须统一；已发给买家/已上传平台/已收款的老单证**不回头改**。整元金额的大写行可写 `AND NO CENTS`。Excel 等计算文件保留两位小数格，不算交流文本。
7. **改完必须体检**：跑 `scripts/copy_lint.py` + 目检渲染图；只看"替换成功"不算完成。
8. **工程图/图纸标注的例外与补充**（2026-10-30）：图纸格位文字**不受**"整页 ≤500 词、单句 ≤25 词"约束——一个格位就是一句标签（如 `LEVEL SENSORS` / `LÍMITE FINAL SUP. (NC)`）；但 **①同一图内同一概念只用一个词**（不许 EN 用 `DOOR INTERLOCK`、ES 用 `ENCLAVAMIENTO PUERTA` 而别处又出现 `DOOR LOCK`）；**②三语术语与工程规范一致**（限位=limit/límite final、检修=inspection/inspección、光幕=light curtain/cortina de luz、平层=leveling/nivelación、到站=arrival/llegada）；**③金额不写装饰零尾**；**④窄格放不下时自动降字号或改短版，但不许换词义**。图纸改版流程见 `wiring-diagram-i18n`。

---

## 3. 精简不许减掉的信息（单证四件套）

任何 PI / 报价单精简后，以下四条必须仍在文件里，语义不变：

1. **贸易术语与税费归属**：`DAP <指定地点> (Incoterms 2020)`；进口关税与增值税由买方承担（含买方税号）。
2. **运费口径**：按本单金额固定、出运后不再加收（`Fixed price: no extra freight charge after shipment`）。
3. **交期口径**：付款后 N 个工作日出库 + 门到门参考区间，并用 `subject to 航班/清关` 兜住；平台窗口较长的原因一句带过。
4. **技术资料范围**：图纸与数据仅在现有技术范围内配合提供（`within our current technical scope`），不含无限售后。

---

## 4. 字数与结构预算（单页 A4 单证）

| 部位 | 预算 | 说明 |
| :--- | :--- | :--- |
| 整页 | 英文 / 西语 **≤ 500 词**（达标样本：EN 492 词、ES 498 词，`copy_lint` 口径） | 超了先砍修饰与重复 |
| meta 信息区 | **≤ 8 行**（4 组「标签 + 值」，副标签并入主值） | 不要「标签 / 值 / 副标签」三层 |
| 商品行 | desc 一行 + spec **≤ 2 句** | 参数用 `·` 短语化 |
| 条款 | **≤ 4 条**，每条 ≤ 25 词 | 交货 / 包装 / 交期 / 技术资料 |
| 付款段 | **≤ 2 句** | 方式 + 何时发货 |
| 页填充率 | **70%–80%** | 低于 65% → 放大打印缩放；高于 85% → 再压文字 |

> 页填充率由 `tools/export_pi_pdf.py` 打印（`content bottom … page fill`），这是"字少了但版面没塌"的客观证据。

---

## 5. 生僻词与翻译腔禁用清单

完整清单在 `references/term_glossary.md` §3，核心高频替换：

| 别写 | 改写成 |
| :--- | :--- |
| `Consignee` / `consignatario` | buyer / comprador |
| `statutory` / `pursuant to` / `hereinafter` / `whereas` / `thereof` | 直接删，或用 `by law` / `as agreed` |
| `fortified double-wall corrugated cartons` | `one cardboard carton` |
| `Dispatch Protocol` / `Lead Time & Dispatch Protocol` | `Lead time` |
| `demarcación amarilla perimetral` / `guacales` / `Pasarela` | `borde amarillo` / `caja de madera` / `pago` |
| `utilize` / `commence` / `terminate` / `prior to` / `in the event that` | `use` / `start` / `end` / `before` / `if` |
| `robust` / `seamless` / `leverage` / `state-of-the-art` / `best-in-class` | 直接删，或写具体事实 |
| `特此` / `兹` / `鉴于` / `为荷` / `赋能` / `闭环` / `抓手` / `全方位` | 直接删，或写具体动作 |

**允许的 `100%`**：仅限事实性表述（`100% advance payment`、`100% inspection`），不得用于交付、时效、售后结果。绝对化承诺一律按 `fulfillment-risk-hedging-guard` 处理。

---

## 6. 执行流程（改稿标准动作）

```
① 定语言归属（这份文件给谁看 → 只留哪种语言；标题/签署行可双语）
② 瘦身（先删重复段落 → 压长句 → 换常用词；参数改 · 短语）
③ 体检（python .codebuddy/skills/plain-idiomatic-copy/scripts/copy_lint.py <文件>）
④ 出稿（HTML → PDF；记录页填充率与页数）
⑤ 目检（整页渲染图看一眼，数值校验会绕过版面残差）
⑥ 断言（单证：tools/export_pi_pdf.py --profile=…；交付包：tools/gate_co01_order2.py）
```

体检脚本用法：

```powershell
# 对客成品（禁用词 = FAIL）
python .codebuddy\skills\plain-idiomatic-copy\scripts\copy_lint.py --dir "11_单据\ATS_Fabian_20261013" --glob "PI-*.pdf" --lang auto --budget pi

# 内部审阅件（禁用词降为 WARN；双语对照件加 --allow-bilingual）
python .codebuddy\skills\plain-idiomatic-copy\scripts\copy_lint.py "11_单据\...\17_发Fabian邮件内部审阅草稿_呈送Max_20261028.md" --lang es --scope internal --allow-bilingual --budget mail

# 中文件
python .codebuddy\skills\plain-idiomatic-copy\scripts\copy_lint.py "11_单据\...\10_内部中文审校版PI_....html" --lang zh --scope internal
```

脚本检查项：词数/字符数 · 超长句 · 禁用词 · 绝对化词 · 术语混用（DAP/FOB/CIF/DDP）· 双语混排（外语件里出现整段中文）· 句均词长。

---

## 7. 防止风格突变（改稿前后自检表）

- [ ] 版式：页边距、字号、配色、Logo 位置、印章签名位置、表格斑马行——**零改动**
- [ ] 结构：章节顺序、表格列序、签署区左右布局——**零改动**
- [ ] 语域：仍然是对客商务口吻，没有变成"宣传腔"或"朋友聊天腔"
- [ ] 术语：与上一版同名同义（改价不改说法）
- [ ] 数字：改动只发生在被要求的字段，其他数字逐字未动
- [ ] 页填充率：70%–80%，仍单页
- [ ] 四条实质信息（§3）齐全

---

## 8. 案例（本工作区真实改稿）

见 `references/case_20261028_co01_pi.md`：CO01 第二单 PI 两轮精简全过程——英文件删掉整段西语商品描述、条款由 60+ 词长句压成 4 条短句、meta 由 12 行压成 8 行、付款段由 3 句压成 1 句；英文件由 564 词降到 **492 词**（`copy_lint` 口径），打印缩放在文字变少后由 .74 调到 .86，页填充率回到 **74%**（不是靠缩字号硬塞）。

### 本技能上线时的体检实测（2026-10-28）

| 文件 | 结论 | 关键数据 |
| :--- | :--- | :--- |
| `PI-..._EN_英文版PI.pdf` | **PASS** | 492 词 / 47 句 / 句均 10.5 词，无超长句、无禁用词、术语一致（仅 DAP） |
| `PI-..._ES_西语版PI.pdf` | **PASS** | 498 词 / 48 句 / 句均 10.4 词 |
| `10_内部中文审校版PI_..._中文版.html` | **PASS** | 600 字/词 / 56 句 / 句均 10.7 |
| `17_发Fabian邮件...md`（`--scope internal`） | WARN 5 | 禁用词只出现在"改前禁用词"的说明文字里，属正常 |
| `_feishu_mail_body.html`（旧版 1,517 口径） | **FAIL 2** | 抓出 78 字与 55 字的超长句——证明脚本能识别真实病灶 |

---

## 9. 常见误用

| 误用 | 后果 | 正确做法 |
| :--- | :--- | :--- |
| 为了"字数少"把关税责任、运费封顶、交期区间、技术范围删掉 | 履约争议时无据可依 | 四条实质信息必须留，删修饰不删责任 |
| 中英西三语同时塞进一份 PDF | 字数翻倍、买家看不懂 | 一份一种语言，标题/签署行双语即可 |
| 精简后没重导 PDF 就发 | 发出的还是旧文案 | 改 HTML → 重导 → 断言 → 打包 |
| 用"专业感"当理由保留长句 | 买家读不懂，回问变多 | 宁短勿长；专业靠术语准确，不靠句式复杂 |
| 只信替换脚本成功 | 数字/文案残差留着 | 必须跑 lint + 渲染断言 + 目检 |
