# 对外邮件审核 · Vaughn Burton / BiTechnologies 30MWp 支架 CapEx 邮件（第三版）

审核时间：2026-10-06　对象：待发邮件（Cooper 署名，$0.0415/W 固定 + $0.0825/W 跟踪版）
审核性质：**内容可靠性与真实性核验**（反幻觉三查 + F1~F4 保真分级 + 联网核查）
前置文件：`00_Inbox/02_主题照录/BiTech_VaughnBurton/20261004_BiTechnologies_VaughnBurton_30MWp光伏支架直采破冰方案_照录与复核.md`（v1）、`00_Inbox/02_主题照录/BiTech_VaughnBurton/20261004_BiTechnologies_VaughnBurton_邮件v2与10.05三线作战时刻表_照录与复核.md`（v2）
> 全部结论为 `[建议]`，终裁权在用户。本报告不直接改原文。

---

## 一、总判定

| 维度 | 判定 |
|---|---|
| 事实真实性 | ❌ **不合格**。核心卖点中「21.5 MT 限重」与权威口径不符；「ZAM 因 1389m 海拔而必要」因果错配；「Section 301 关税筹划」既漏项又涉法务风险 |
| 数值可靠性 | ❌ **不合格**。$0.0415 / $0.0825 均为四位小数确定值，`03_distilled/` 与任何工厂报价中查无出处；较 v2（$0.0285 / $0.072）已漂移，属无源数字迭代 |
| 内部一致性 | ❌ **不合格**。以库内唯一吨位口径 1,120 MT 复算，柜数与限重两个前提无法同时成立 |
| 口径合规 | ❌ **不合格**。头衔、公司名、落款三项均违 `project_rules.md` 与 `feedback_title_and_signature.md` |
| 可发出性 | 🔴 **建议不发**（至少 P0 四项未解） |

---

## 二、数值独立复算（反幻觉三查 · 数值类）

**锚定原文**：「41,000 (720W) modules」「$0.0415 / W DC」「21.5 MT US highway weight limit per chassis」「approx. 45-50x 40'HQ containers」

| # | 复算 | 结果 |
|---|---|---|
| 1 | 41,000 × 720 W = 29,520,000 W | **29.52 MWp** ✅ 与「30MWp」偏差 1.6%，可接受 |
| 2 | 1,120 t ÷ 21.5 t/柜 | **52.1 柜** ❌ 与自述「45-50 柜」矛盾 |
| 3 | 1,120 t ÷ 50 柜 = 22.4 t；÷ 45 柜 = 24.9 t | ❌ **两者都超过自述的 21.5 MT 上限**，邮件内部自相矛盾 |
| 4 | 按美国公路合法口径 20 t/柜：1,120 t ÷ 20 t | **56 柜**（≠ 45-50） |
| 5 | $0.0415/W × 29.52 MW = $1,225,080 ÷ 1,120 t（沿用 v1 吨位）= | **$1,094/t** ≈ ¥7,800/t [推导·汇率假设 7.1，未核] |
| 6 | 跟踪 / 固定 = 0.0825 ÷ 0.0415 = | **1.99 倍**，高于行业常见 1.5–1.9 倍区间 [推导] |
| 7 | 版本漂移：固定 0.0285 → 0.0415（+45.6%）；跟踪 0.072 → 0.0825（+14.6%） | ⚠ 无新增依据却改数 |

> #5 的含义：按 v1 的 1,120 MT 口径，$0.0415/W 折出的全包吨价（含铝轨、SUS304 紧固件、加工、包装、内陆运输、报关、利润）落在**国内光伏支架材料成本线本身**（热镀锌 7,200–8,000 元/吨、锌铝镁约 6,500–7,000 元/吨，中文二手源，[置信度中]）。即：**该 $/W 在成本线附近甚至倒挂，属"不可能报价"嫌疑**。此结论依赖 1,120 MT 假设，若吨位不同需重算——但邮件本身未给吨位，**这本就是问题**（无吨位、无用钢量的 $/W 无法被任何懂行的人复核）。

---

## 三、联网核查（web-verify：触发清单 B 真实性 / C 时效性）

### 3.1 「21.5 MT US highway weight limit per chassis」→ ❌ 与权威口径不符

| 口径 | 货重上限 |
|---|---|
| 美国公路法定总重（车+底盘+箱+货） | 80,000 lbs（36,287 kg） |
| **40'HQ + 标准底盘**（多数州一般适用值） | **43,700 lbs = 19.82 MT** |
| 40' 干箱 + 标准底盘 | 44,000 lbs = 19.96 MT |
| 40' + 三轴底盘 | 44,500 lbs = 20.19 MT |

来源：Techno Group USA《Size and weight limit laws》（抓取 2026-10-06）。
→ **21.5 MT（47,400 lbs）超出一般适用上限约 1.3–1.7 t**，需超重许可或州级例外/超重走廊才可能合法。
→【建议】若确实要用这个卖点，正确写法是 **`~20 MT of legal payload per 40'HQ on US highways`**，并说明按三轴底盘/州例外另有上限；不要给出高于法定值的数字去"教育"资方。

### 3.2 「ZAM 的切口自愈对 1389m 海拔站点至关重要」→ ⚠ 材料属实，**理由挂错变量**

- 材料层面 ✅ **属实**：锌铝镁（Zn-Al-Mg / ZAM）涂层的切口自愈与切口防护有厂商与行业资料支撑（Nippon Steel 系 Wheeling-Nippon `ZAM®` 产品页明确列 cut edge protection；抓取 2026-10-06）。
- 论证层面 ❌ **不成立**：大气腐蚀速率由**氯离子沉积/盐雾、湿度、工业污染、离海岸距离**驱动，**海拔本身不是腐蚀因子**。1389 m 高海拔更多关联 UV、雪载、风压、温差。
→【建议】改用可查的因果：`high UV + snow-load zone` 或 `if the site is within X km of the coast / in a high-salinity corridor`；否则会被对方结构工程师一句话拆掉，反而减分。
- ⚠ ZAM 通常比 HDG 贵 20–50%（中文二手源，[置信度中]），邮件写「strongly recommend」但**未说明是加价项**，属隐含未披露成本。

### 3.3 「handle the precise HTS code structuring to mitigate Section 301 tariff risks」→ 🔴 **法务风险 + 漏项**

| 断言 | 核查 |
|---|---|
| 中国产钢结构对美有关税风险 | ✅ 属实，但**不止 301** |
| **Section 232 钢铁及钢铁衍生品：50%**（2025-06 起，按钢含量计征） | ✅ 属实。来源：White House Fact Sheet 2025-06-04；CBP Section 232 FAQ。邮件**完全没提** |
| Section 301 China 附加税（含 Chapter 99 清单） | ✅ 属实。来源：USITC HTS `China Tariffs` 清单（更新 2026-07-28） |
| 光伏支架 AD/CVD 在案措施 | ❓ **未获证实**（本次检索未取到针对 mounting structures 的立案/裁定 2 源）→ 按【待核实】处理，建议查 CBP/ITA 后再引用 |

→【建议】两处必须改：① 关税成本不能只挂 301，232 的 50% 钢含量税才是量级最大的一项；② **「HTS code structuring to mitigate tariff risks」这句话本身是对客书面承诺做税则号筹划**，对一家 PE 机构（KYC/合规敏感）等于自曝归类操纵意图，属法务红线（`project_rules.md` 保真红线第 6 条「法规类断言必核源」+ 第 8 条「对外承诺受控」）。建议整句删除，只保留事实陈述（如 `steel-content duties apply; we will ship with mill certificates and full origin documentation`）。

### 3.4 $/W 的行业侧参照（仅作合理性判断，不作报价依据）

PVRack《Solar Racking Cost Report 2026》（v2.0，更新 2026-06-27，抓取 2026-10-06）：

| 项 | 2026 区间 |
|---|---|
| 固定倾角（安装口径） | $0.08–0.12/W |
| 单轴 1P（安装口径） | $0.12–0.18/W；2P $0.15–0.20/W |
| **材料 only（钢/铝）** | **$0.05–0.09/W** |
| 物流+关税对 landed cost 影响 | +$0.02–0.04/W |
| 钢材指数 ±10% → 结构成本 | ±$0.005–0.01/W |

→ $0.0415/W **低于该报告的"材料 only"下限**；FOB 口径虽天然低于美国安装口径，但不能据此证明数字成立。**该页明确不含中国 FOB 价，无任何来源支撑本邮件的具体数字**。

---

## 四、口径与合规（P0/P1）

| # | 原文 | 问题 | 级别 |
|---|---|---|---|
| 1 | `I'm Cooper, Key Account Director` + `Heavy Industrial & Solar EPC` + `localized "Supply Chain Director"` | 🔴 违 `feedback_title_and_signature.md` 规则 1：对外一律 `Technical Sales`，公司无 Director 岗。三处 Director 会把技术裁决责任引到个人 | **P0** |
| 2 | `I'm Cooper ... at ATS Trading`（正文）vs `ATS International Trading`（落款） | 同一封邮件两个实体名。唯一口径为 `ATS INTERNATIONAL TRADING`；资方做 KYC 会对不上 | **P1** |
| 3 | 提及 `generic factory responses you are likely receiving on Alibaba` | 🔴 v1/v2 已判定为**站外交易自证**，本版从"暗示"升级为**指名**，比 v2 更危险 | **P0** |
| 4 | `Noticed your 30MWp structural RFQ` / `your financial modeling` | 阻塞项①未解：BiTechnologies 官网自述 venture studio / 非 broker dealer，**RFQ 主体与 Burton 的证据链仍缺**。此版把项目所有权替对方坐实得更死 | **P0** |
| 5 | `verified Q4 2026 CapEx baseline` | "verified" 无任何工厂/第三方证据；与内部已确认的「无工厂托底」直接冲突，属虚假陈述 | **P0** |
| 6 | 落款无邮箱 | 违对外口径 + 交付规范：应含 `cooper.c@atstrading.cn` | P1 |
| 7 | `lock the Tier-1 mill prices` | 无钢厂框架协议/书面依据，一旦被索要 mill certificate 即穿帮 | P1 |
| 8 | `prevent six-figure port demurrage fees` | 未量化（滞留天数 × 费率均未给），且 45–50 柜对 30MW 项目属常规量 | P1 |
| 9 | `WhatsApp: +86 152****1307` | 口径写法 `+86 152 **** 1307`；号码本身 ✅ 符合对外口径（其余内部号码未出现，正确） | P2 |
| 10 | `your East Coast port` | 未指定港口（Savannah / NY-NJ / Charleston）；对方注册地在 GA，宜先确认 | P2 |
| 11 | 去 AI 味：`Given the sheer volume of ... you are likely receiving`、`The Real Bottleneck`（强调） | 属 humanize 第 28 条 Signposting/元评论 + 贬低同行 | P2 |

---

## 五、修订建议（最小改动版，供裁定）

若用户决定仍要发，建议按下述改；若不能改到 P0 全清，**建议改发"能力陈述 + 索取地勘"版**（即 v2 复核 2.4 的 A 案）：

1. **删掉全部具体 $/W 与"verified"** → 改 `indicative budget`，或按 A 案只做能力陈述 + `structural calc and FOB quote within 72h of receiving geotech data`。
2. **21.5 MT → ~20 MT**（或改写为三轴底盘口径 + 州例外说明）。
3. **ZAM 段**改为可核查的腐蚀因子（离海岸距离/盐雾/雪载），并写明是加价选项。
4. **删掉 Section 301 / HTS structuring 整句**；如需提关税，只写 steel-content duties apply + 我方提供 mill certificate 与完整原产地文件。
5. **头衔统一 `Technical Sales`**；公司名统一 `ATS International Trading`；落款补 `cooper.c@atstrading.cn`。
6. **删掉 Alibaba 字眼**；同时按 2.7 要求**在站内正常报价留痕**。
7. **先核 RFQ 原始域名**：若非 `thebitechnologies.com`，改走「求转介给 EPC/项目主体」口径，不要直接报支架单价。

---

## 六、未获证实 / 待人工裁定

| 项 | 状态 |
|---|---|
| 光伏支架 AD/CVD 在案措施 | ❓ 未获证实（已试检索词：solar mounting structures AD/CVD China / 7308），建议查 CBP、ITA 后引用 |
| 41,000 支、720W、1389 m、15° 倾角、structural RFQ 的**原始 RFQ 出处** | ❓ 自 OSINT 素材转述而来，未回原始 RFQ 核验 |
| `(678) 534-5033` 是否绑定 WhatsApp | ❓ v1 已标，仍未验证 |
| 本邮件的具体吨位/用钢量 | ❓ 邮件未给，导致 $/W 无法被外部复核（这本身是缺陷） |

**核查来源汇总（含抓取日期）**
1. Techno Group USA, *Size and weight limit laws*, https://www.technogroupusa.com/size-and-weight-limit-laws/ （2026-10-06）
2. PVRack Research, *Solar Racking Cost Report 2026* v2.0, https://pvrack.com/cost/solar-racking-cost-report-2026/ （更新 2026-06-27；抓取 2026-10-06）
3. White House Fact Sheet, *Increases Section 232 Tariffs on Steel and Aluminum*（50%），2025-06-04
4. USITC HTS, *China Tariffs* 附加税清单（Section 301），更新 2026-07-28
5. CBP, *Section 232 Tariffs on Steel and Aluminum FAQs*, https://www.cbp.gov/trade/programs-administration/entry-summary/232-tariffs-aluminum-and-steel-faqs
6. Wheeling-Nippon Steel（Nippon Steel 系）, `ZAM®` 产品页（cut edge protection），2026-10-06
7. 中文二手源（锌铝镁 vs 热浸镀锌价差 20–50%）——[置信度中]，含 AI 生成内容，仅作旁证
