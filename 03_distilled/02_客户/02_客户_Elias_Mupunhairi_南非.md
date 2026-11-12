# 客户档案 · Elias Mupunhairi（阿里国际站询盘 · 南非 `[推断]`）

> 建档：2026-11-03 ｜ 载体：阿里国际站 TM 聊天 + 询盘卡 ID `20514736715`
> 买家 ID：`za29104228912yzdc` ｜ 注册：2023-09-25 ｜ 历史订单：无 ｜ 近 90 天站内行为：无数据
> 状态：**需求沟通中 · 待买家回细节** ｜ 定价与承诺**未放行**（见 §五）
> **2026-11-04 增补（§十）**：公网身份与位置已核实（南非德班 · lift installer · 18 年 · 为 Vision 分包）；**公网无手机/邮箱**，仅 BeBee 站内信通道。⚠ 外部背调稿把「Monarch NICE3000 / 门式起重机」当成他的采购动机，**与 §一 买家原话（3 层液压家用梯控制板）冲突，已在 §10.3 校准** —— 对客一律以 §一 原话为准。

---

## 一、需求时间线（逐字留痕）

| 时间（北京） | 方 | 内容 |
| :--- | :--- | :--- |
| 11-03 21:27 | 买家 | 询盘卡 ATS-EC500，正文：`I am interested in elevator control panels and related controller boards for home lifts, including options compatible with 220V and 380V systems and suitable for multi-floor setups. Please provide product details, specifications, and pricing.` |
| 11-03 21:40:05 | 买家 | `hie` |
| 11-03 21:40:57 | 我方 | `how many floors is it for?`（已读） |
| 11-03 21:41:32 | 买家 | **`house lift hydraulic 3 floors`** |
| 11-03 21:41:53 | 我方 | `received` |
| 11-03 21:41:57 | 我方 | `wait a sec I will the you all the details` |

**平台侧买家画像**（询盘面板原文）：活跃度低；近期关注①门式起重机（0.5–15t、1–15m、遥控、移动式）②电梯零部件（适用品牌 Monarch、电梯主板、酒店场景、ISO9001、1 年保修）。→ 画像更像**电梯安装/维保个体户或小型贸易商**，不是终端业主；起重浏览说明他会横向采购设备件。

**国家判定**：`[推断·未核实]` 买家 ID 前缀 `za` → 南非（平台 ID 国别前缀惯例）。工作区无该买家档案、无后台国别截图。
- 姓氏形似津巴布韦/绍纳（前缀应为 `zw`）；无论 ZA 或 ZW：**同为英语区、同为 220V 单相 / 380V 三相电网、均不在平台"国别化价格"开放名单**（东南亚 7 国 + 美加英）→ 走全球统一价，**报价结论不受此歧义影响**。
- 待办：后台询盘详情页看国别字段截图留档（P2）。

---

## 二、产品适配判断（核心：别把别墅梯板硬卖给液压梯）

| 项 | ATS-EC500（买家点进来的这款） | ATS-HYD300（液压泵逻辑板） |
| :--- | :--- | :--- |
| 定位 | 别墅梯 / 客梯一体化微机控制器 | 液压泵站专用控制板（防挤压、下降电磁阀） |
| 层站 | 2–9 层（本机出厂配置 5 层） | 案例单为 **3 停靠层** |
| 门 | **Y20 开门 / Y21 关门自动门机**、X20 红外光幕 | 案例单为**手动平开门**（无自动门机） |
| 液压专用功能 | **图纸无下降电磁阀、无 12V DC 应急低速下降记录** | `泵组升降管理 + 下降电磁阀 + 12V DC 应急救援（rescate de emergencia a 12V DC）+ 安全回路/门锁/限位输入`（FM04 报价单原文） |
| 电压 | 板体供电 AC 200–240V（产品册，**牌面待核**），控制回路 24V DC | 同产品线口径；应急下降 12V DC |
| 证据 | `核验表_电梯控制板_参数与证据_20261028.md` §二 | `11_单据/Ascender/02_正式报价单CO/FM04_公立学校升降平台/…Colegio_Kit.html` 明细行 |

**判断**：买家是 **hydraulic house lift / 3 floors**，与 HYD300 的 3 停靠层液压方案几乎同构（FM04 就是同一形态的成套报价先例）。EC500 只在**带自动门机/光幕**的场合才是对的答案。因此：
1. **主推**：ATS-HYD300 或其**3 层成套控制包**（客单价高、装配一次到位，也避免"装不上再退货"的争议）；
2. **EC500 只作为备选**，并说明它是给自动门别墅梯用的；
3. **必须追问门机型式与泵站铭牌**后再定案（§四）。

> 内部红线（`fulfillment-risk-hedging-guard`）：不得写 100% compatible / fully universal；一律 `designed for`、`subject to nameplate cross-check`。
> 供电红线：必须**稳定 DC 24V 开关电源**，禁用简单变压器或未滤波整流桥（会烧板），此条要写给客户做免责前置。

---

## 三、市场行情与同行正常价（外部证据，全部带日期）

### 3.1 同行 / 平台正常价（可比对象：控制板与控制柜）

#### A. 本轮已打开原页核实（A 级 · 2026-11-03 抓取 [Alibaba · lift-controller](https://www.alibaba.com/showroom/lift-controller.html)，同页 1,774 条产品列表）

| 挂牌对象 | 挂牌价（USD） | MOQ | 同页位置 |
| :--- | :--- | :--- | :--- |
| YS-K01 门机变频器 / 门机控制器 | **80–84** | 1 件 | 原页 L1031-1035 |
| Monarch NICE-D-A-SOP2/SOP4 门机控制器 | **90–110** | 2 件 | L901-905 |
| 电梯主板 MPK 708C（门机/主控） | **165–187.50** | — | L875-877 |
| 同页其他单板／控制器簇 | 200–255｜210–290｜242–257｜323–350 | — | L723/773/821/1059 |
| LOP 外呼盒（不锈钢 keypad） | **24–25** | 2 件 | L747 |
| Monarch **NICE3000** 电梯控制器 | **800** | 2 件 | L1449-1453 |
| 整柜／成套类 | 500–510｜660–700｜1,000–2,000｜1,000–5,000 | — | L1191/1165/1139/981 |

#### B. 仅搜索摘要、**未打开原页**（C 级 · 不作为定价依据）

| 条目 | 摘要显示 | 状态 |
| :--- | :--- | :--- |
| "Home Lift Control Panel and Door Parts for Villa" | 80–100，MOQ 2 sets | ❌ **已撤回**：该条目不在 11-03 抓到的原页内，疑为搜索缓存旧结果 |
| 通用控制器 | 205｜599–650 | ⚠️ 摘要级，未核实，不进报价依据 |
| A-FLY CTRL80 NSPB06 品牌兼容板 | 370–405 | ⚠️ 摘要级（elevator-door-control-board 页未打开） |

#### C. 在档旧调研（2026-10，本轮未复核）

`方案_电梯控制板_区域国别定价_20261028.md` §2.1 记：通用主板 260–280、门机控制器 62–74、整柜 500–3,000、**NICE3000 1,150–1,200**。
> ⚠ **冲突**：在档 NICE3000 = $1,150–1,200，本轮同页核实 = **$800（MOQ 2）**。两者不同卖家/不同配置，**不取平均**；对外话术只用"整柜与品牌一体机在数百到数千美元区间"，不写具体 NICE3000 数字，除非当场开页截图。

**读法（改用 A 级数据）**：可核实的单块板/控制器簇在 **$80–350**，品牌一体机 **$800**，成柜 **$500 起**。→ ①单块 HYD300 **$78.95 已在核实带的下边界之外**（比最便宜的核实项 $80–84 还低），**再降就是自伤**；②EC500 $145.15 低于同类主板 $165–187.50；③成套 $564.11 与成柜 $500–510／$660–700 同带，且我们含 3 外呼 + 1 COP + 接触器组，逻辑站得住。
> **反向风险**：同行 LOP 挂牌 **$24–25**，我们产品册 $35.15（+41%）；COP $58.28 本轮无同级核实锚。→ **单卖 LOP/COP 会被这两个数字压价，必须坚持成套卖**（与 `commercial-framing-guard` 一致）。

### 3.2 当地（南非 / SADC）市场参照

| 参照 | 数字 | 来源与日期 | 置信度 |
| :--- | :--- | :--- | :-: |
| 中国厂商面向南非的家用梯整机报价 | **US$5,000–6,000**（2 层基础款，不含安装） | [lifcorelift · South Africa 2 story domestic elevators](https://lifcorelift.com/product/south-africa-2-story-domestic-residential-elevators/) | C（厂商自述） |
| 南非家用梯整梯分档 | 液压 8,000–12,000；曳引 20,000–30,000 | [lifcorelift SA cost 文](https://lifcorelift.com/how-much-does-a-home-lift-cost-in-south-africa/)（2022-08） | D（陈旧） |
| 本地整梯工程实报价（4 站担架梯，不含 VAT） | **R 650,000** | 4x4community.co.za 论坛（2019-04） | D（陈旧，仅作量级） |
| 汇率 | **1 USD ≈ R16.60** | [investing.com USD/ZAR 16.6171](https://www.investing.com/currencies/usd-zar)（2026-11-04）／[exchangerates.org.uk 0.0601](https://www.exchangerates.org.uk/ZAR-USD-spot-exchange-rates-history-2026.html)（2026-11-03） | B |
| **南非同类控制板本地零售价** | **无可靠来源 → `[待核]`** | 本轮检索仅得整机与论坛级参照 | **D** |

> 结论：南非**没有可引用的控制板本地零售价**，所以本轮不按"当地零售天花板"倒推，改按**同行挂牌价下半区 + 内部极端风险净利闸门**定价。缺口保留在 §六。
> 南非侧税费不写进报价：关税与 VAT 按目的国实收、由买方承担（沿用 10-28 定价文件红线，本轮未核到 8537.10 的南非税则具体数字）。
>
> **取证方式披露（2026-11-03）**：
> - 表中市场数字**全部来自 web_search 结果摘要**，未逐条打开原页，故按 C/D 级使用（汇率例外：两源相互独立且数值一致，记 B）；
> - `stiltzlifts.co.za` 南非定价指南**抓取失败（HTTP 403）**，未从该页取任何数字；
> - 南非 8537.10 进口关税率**未查到可用来源**（freightnews 税则页只返回章节说明），因此对外**不写税率**；
> - USD/ZAR 16.60 为摘要级双源（investing.com 11-04 16.6171／exchangerates.org.uk 11-03 0.0601），**换算结果按近似值使用**，写进书面单据前须换成当日 CFETS 中间价。

---

## 四、报价方案（含毛利闸门 · **待 Cooper 批准，未放行**）

### 4.1 成本与底线（沿用 `crossborder-risk-pricing-guard` 口径：扣减 11%，净利 ≥30%）

| 产品 | 采购成本 | 折算 USD（6.6） | 落地成本 | 底线价 | 现行定价池 | 净利 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| ATS-EC500 | ¥480 | $72.73 | $74.73 | **$119.95** | 挂牌 $145.15 | **42.2%** ✅ |
| ATS-EC500（旧） | ¥480 | $72.73 | $74.73 | — | 产品册 $108.15 / 草稿 $109.85 | 22.4% / 23.6% ❌ |
| ATS-HYD300 + LOP/COP/接触器/变频器 | **无采购成本记录** | — | — | **算不出** | 产品册价 $78.95 / $35.15 / $58.28 / $51.65 / $268.95 | **未核算** |

### 4.2 成套构成与现价（**已用脚本核算**，非手算）

按 FM04 同构 3 停靠层方案，换成产品册 2026 涨价后的价格池：

| 组成 | 现价 USD | 备注 |
| :--- | ---: | :--- |
| ATS-HYD300 液压逻辑板 ×1 | 78.95 | 产品册价 |
| 不锈钢外呼 LOP（带显示+钥匙）×3 | 105.45 | 35.15 × 3 |
| 轿厢操纵箱 COP ×1 | 58.28 | 产品册价 |
| CHINT 静音交流接触器 + 电机保护组 ×1 | 52.48 | **口径修正**：FM04 归档 HTML 为 v1 旧值 $51.65；现行 v2.0 定稿见 `04_审核记录/02_审核/报价单_ATS-CO-20261019-FM04_20261019_审核.md` L96（$52.48）。仍未进涨价池 → 待核 |
| **小计（不含变频器）** | **295.16** | ≈ R 4,900 |
| K-DRIVE KD700-2T-4.0GB 矢量变频器（200–240V 三相 / 4.0kW） | 268.95 | 按需加 |
| **小计（含变频器）** | **564.11** | ≈ R 9,364 |

> 对照（内部）：FM04 同构成硬件 FOB 现行 v2.0 为 $426.38（2026-10-19），换成 2026 涨价池为 $564.11（**+32.3%**，脚本算得）。
> 对照（外部 A 级，11-03 原页）：单块 HYD300 $78.95 **低于**同页最便宜的核实项 YS-K01 门机控制器 $80–84；成套 $564.11 落在同页整柜簇 $500–510 与 $660–700 **之间**。→ **不激进、也没有降价空间**。
> ⚠ **v1 旧值风险**：FM04 的 `…_Kit.html` 磁盘版仍是 v1（$24.85/$51.65/$422.55/$616.83），审核记录 L120 已把 616.85/422.70/24.85/74.55/51.80/194.15 列为**禁止回潮哨兵**。引用 FM04 数字一律以 `04_审核记录/02_审核/报价单_ATS-CO-20261019-FM04_20261019_审核.md` 的 v2.0 为准（$25.85/$52.48/$426.38/$192.47/**$618.85**）。

### 4.3 让步与红线

| 台阶 | 触发 | EC500 | 说明 |
| :-: | :--- | ---: | :--- |
| 1 | 首轮报价 | $145.15 | 挂牌价，净利 42.2% |
| 2 | ≥10 件 / 复购 | $136.15 | −6.2%，38.3% |
| 3 | **需 Cooper 点头** | $120.15 | −12%，30.1%，**底价不谈破** |

- **不承诺运费**：CO01 血的教训（运费吃掉毛利、整单净现金流 −¥716.55）。运费单独按实测重量 + 货代当前价报；南非线路**本轮无报价**，需向货代询价。
- **单件空运经济性提示**：10-28 文件实测单板合包 0.767kg（两板），单板重量仍待称。若按 F 元运费，客户到手 = 板价 + F（F=$60 时板价仅占到手的 71%）→ **优先引导成套或 2 件以上合包**。
- 报价有效期 15 天（沿用 FM04 条款口径）；汇率基准若对外书面化，须按当日 CFETS 中间价并注明。

---

## 五、承诺闸门（`commitment-guard` · 三条放行前不得外发）

| # | 待批准事项 | 影响 | 状态 |
| :-: | :--- | :--- | :--- |
| 1 | 板价与成套价是否按 §四外发（HYD300 $78.95 / 成套 $295.16 或 $564.11） | 直接决定毛利 | ⏸ **待 Cooper** |
| 2 | **是否写 12 个月保修**：阿里 KB Q19 对机械核心件（含控制器）写 12 个月，但 PCB 未单独确认过，且无 CE/测试报告 | 法律与售后敞口 | ⏸ **未放行**（暂不写） |
| 3 | 后台 EC500 在售链接价格与聊天是否一致（产品册 $108.15 / 草稿 $109.85 vs 方案 $145.15） | 报价与页面打架 = 掉信任 | ⏸ **先改链接再报 $145.15** |
| 4 | 运费与时效是否给数字 | 亏损敞口 | ⏸ **不写数字**，"确认清单和城市后单独报" |

---

## 六、待办（补齐才闭环）

> 2026-11-04 增补：**#4 已有公网双源佐证但仍保留**（后台截图未做）；**#5 已被 §10.3 改写**（NICE3000 非买家主动询价）；另有 **§10.7 新增 #9~#14**，两表须一起看。

| # | 缺项 | 找谁 | 优先级 |
| :-: | :--- | :--- | :-: |
| 1 | HYD300 / LOP / COP / 接触器 / KD700 的**采购成本**，按 ≥30% 净利闸门重算成套底线 | 采购台账 + `tools/price_region_matrix.py` | **P0** |
| 2 | 南非（或哈拉雷）单板与成套的**空运门到门实价**（4PX / DHL / FedEx） | 货代 | **P0** |
| 3 | 接触器组 $51.65 是否进涨价池 | Cooper | P1 |
| 4 | 后台买家国别字段截图（ZA 还是 ZW） | 后台 | P2 |
| 5 | 买家是否要 Monarch NICE3000 品牌件（他会给件号/板子照片）→ 走三级寻源，不裸报价 | 买家回复 | P1 |
| 6 | 南非本地控制板零售价锚点（等买家给出本地报价截图或同行链接） | 买家 | P2 |
| 7 | **1688 货源取数被授权卡死**：`ALI1688_STORE_UNAVAILABLE`，本轮 0 条候选。须在宿主完成 1688 账号授权与店铺绑定后重跑同一查询 | 你在宿主里授权 | **P0（阻塞）** |
| 8 | 在等授权期间，先用 §九 的在档供应商直接问价（微信/电话在库），把 HYD300、LOP、COP、接触器组、KD700 的出厂底价拿回来 | 你 + 供应商 | **P0** |

---

## 七、对客回复（英文可直接粘贴 · 附中文对照）

### Bubble 1（先发，接住话）
```
hi elias, got it — hydraulic house lift, 3 floors

that actually changes which board fits, so let me put the right one in front of you instead of the priciest one
```
**中文对照**：收到——液压家用梯、3 层。这个信息很关键，因为它决定哪块板才对，所以我把**对的那块**给你，而不是最贵的那块。

### Bubble 2（主回复 · 规格 + 价格）
```
1) ATS-HYD300 — board built for hydraulic lift logic
- 3 stops: pump up / descend solenoid control, safety chain, door lock and limit inputs
- 12V DC emergency lowering, so the car can be brought down off a battery when mains fail
- pluggable terminals, coin-battery-free (air express compliant)
- English + Spanish wiring diagram and terminal table printed in the carton
- US$78.95 per set, EXW China, MOQ 1

2) Complete 3-stop control kit (same layout we supplied recently)
- ATS-HYD300 logic board
- 3 x stainless landing stations with floor display and key switch
- 1 x car operating panel with STOP and alarm
- silent AC contactor and motor protection set
- kit without inverter: US$295.16 | with K-DRIVE vector inverter for smooth pump start/stop: US$564.11
- freight to your door quoted separately once you confirm the list and your city

The ATS-EC500 you enquired on is the villa / passenger board with automatic door operator and light curtain. It fits if your car has power doors; for manual swing doors the HYD300 is the correct one.

Quote valid 15 days. Import duty and taxes are per your customs, for buyer's account.
```
**中文对照**：
1）**ATS-HYD300 —— 液压梯专用逻辑板**：3 层停靠；管理泵组上升/下降电磁阀、安全回路、门锁与限位输入；**12V DC 应急下降**（停电时可靠电池把轿厢放下来）；全插拔端子、无纽扣电池（空运合规）；随箱附英/西双语接线图与端子表。**单套 US$78.95，EXW 中国，1 件起订**。
2）**3 层成套控制包**（我们近期供过的同款形态）：HYD300 逻辑板 + 3 个不锈钢外呼盒（带楼层显示与钥匙开关）+ 1 个轿厢操纵箱（带 STOP 与报警）+ 静音交流接触器与电机保护组。**不含变频器 US$295.16；配 K-DRIVE 矢量变频器（泵组软启软停）US$564.11**。运费待你确认清单和到货城市后单独报。
你点进来的 **ATS-EC500 是别墅/客梯板，带自动门机与光幕接口**——轿厢是**电动门**才用它；**手动平开门应选 HYD300**。报价有效期 15 天；进口关税与税费按你方海关实收、由买方承担。

### Bubble 3（追问 · 定案前置，缺这三项不给最终价）
```
to lock the spec, three things:
1) doors on each floor — manual swing or automatic sliding?
2) photo of the pump unit and motor nameplate: kW, and voltage (220V single phase / 220V 3 phase / 380V 3 phase)
3) is this a retrofit of a dead board? if yes, send the board photo and the part number on it

one thing upfront: this board needs a stable 24V DC switching supply. A simple transformer or unfiltered rectifier will damage it, and that falls outside our responsibility.
on your 220V / 380V question: the board itself runs on AC 200-240V control supply. A 380V pump motor is handled through contactors or an inverter — the vector drive we stock is the 200-240V three phase version, so if your motor is 380V we check availability before we quote it.
```
**中文对照**：为把规格锁死，需要三件事：①各层门是**手动平开**还是**自动滑动**？②**泵站与电机铭牌照片**：功率 kW、电压（220V 单相 / 220V 三相 / 380V 三相）。③这是不是一块**坏板替换**？如果是，请拍板子照片和上面的件号。
先讲清楚一件事：这块板必须用**稳定 DC 24V 开关电源**，用简单变压器或未滤波整流桥会烧板，那种情况不在我方责任范围内。
关于你问的 220V/380V：**板体本身是 AC 200–240V 控制供电**；380V 泵电机是通过接触器或变频器驱动的，我们**在册的矢量变频器是 200–240V 三相版本**，所以如果你的电机是 380V，我们要先确认货源再报价。

### Bubble 4（可选 · 客单价拉升，等买家回门机型式后再发）
```
if you want, I can also put the whole car side together — landing stations, COP, light curtain and door operator — as one kit with a single wiring drawing, so your installer wires once instead of chasing parts
```
**中文对照**：如果你愿意，我也可以把**轿厢侧一整套**（外呼、轿厢操纵箱、光幕、门机）配成一套，出一张统一接线图，让安装方一次接线到位，不用零散凑件。

---

## 八、下一手（买家回什么 → 我们怎么走）

| 买家回复 | 动作 |
| :--- | :--- |
| 手动平开门 + 220V 泵 | 报 HYD300 成套 $295.16（§五放行后），问是否要变频器 |
| 自动滑动门 | 转 EC500（$145.15）**+ 门机/光幕**，注意需先对齐在售链接价 |
| 380V 电机 | 先查 KD700 三相 380V 版本可得性（**未核实，不得承诺**），否则给"220V 三相进线 + 电机改接"方案让当地电工确认 |
| 发来坏板照片/件号（Monarch 等） | 走**三级寻源**核件号，品牌件按 `[询价]` 处理，不给死价与交期 |

---

## 九、货源线索（1688 授权未通，本轮先用在档记录 · 内部底牌，禁止外发）

> 🔒 本节含供应商厂名与出厂价，**不得进入任何买家可见文件**（`供应链零泄漏铁律` / `03_distilled/ATS业务交接档案/00_索引.md` 脱敏红线）。联系人号码不在此复制，按给出的源文件路径查。

### 9.1 5 项 BOM 的在档货源地图

| BOM | 在档货源线索 | 已知价格证据 | 出处 |
| :--- | :--- | :--- | :--- |
| ① 液压逻辑板（HYD300 同类） | **金圣电器自动化 / 智翔工控**产品线上明确有"液压防挤压专用控制主板（电动推杆/压力变送器联动）"；产地本地源头厂为**武汉金圣电气**（三级寻源第 2 级，Cooper 已加微信、底价在手） | **成本无记录** | `10_对外交付/ATS_Elevator_Catalog_2026/HANDOFF_ACCIOWORK.md` L426；`03_distilled/ATS业务交接档案/07_业务交接_20261102…md` L149；`05_归档/未命名待归属/未命名.md` L37-38 |
| ② 外呼盒 LOP ×3 | 同上两家：金圣/智翔产品线含"外呼盒（十进制/BCD 显示）" | 对客 $35.15（v2.0 曾用 $25.85）；**成本无记录** | HANDOFF L426；`04_审核记录/02_审核/报价单_ATS-CO-20261019-FM04_20261019_审核.md` L95 |
| ③ 轿厢操纵箱 COP | 同上（门机/轿厢件另一条线：**龙诺机电电梯配件**含直梯光幕微科 917A61/B71、门机、轿厢扶手） | 对客 $58.28；**成本无记录** | HANDOFF L425、L437 |
| ④ 接触器 + 保护组 | 品牌已核实：`正泰 = CHINT（浙江正泰电器）`、断路器另有 **DELIXI DZ47** 实物在用 | FM04 v2.0 记 $52.48/lot；**成本无记录** | `04_审核记录/05_经营与发品/01_联网核查/联网核查记录_20260927.md` L69-72；`05_归档/批次_20261028_产品图片素材包/_分类产出/核验表_三线素材_参数与证据_20261028.md` L146-150 |
| ⑤ 矢量变频器 KD700 | **K-DRIVE 是买家发来的图册里的品牌**（`K700 drive .pdf`，KD700 系列），非我方自研；同类国产可比货源在档记为**深圳伟创 Veichi**、Monarch/汇川系 | 对客 $268.95（v1 曾用 $195.85，标 ❌占位）；**成本无记录** | `00_Inbox/whatsapp聊天记录_历史_提取_20261029/_提取_附件清单_20261029.md` L65；联网核查记录 L72；HANDOFF L106 |
| （对照）同类已坐实成本 | FSZ 板 **¥260 裸板 / 温州智翔工控自动化**（乐清柳市，备选乐清华控电气）；EC500 **¥480 / 山东临沂**（公司名待补全） | 已进 CO01 台账 | `05_归档/根部散记_20261018/fabian源头厂家.md` L179-183、L249；`11_单据/Ascender/05_阿里订单汇总记录_表单存档_CO01_20261028.md` L49-50 |

**读法**：这 5 项里**只有板卡类（①②③）在档已有明确供应商**（金圣/智翔同一条线，正好是 HYD300 + LOP + 外呼显示的原有供货关系）；④⑤属标准工业件，走正泰/德力西与伟创/K-DRIVE 品牌的经销渠道即可，**不必重新找产业带**。所以本轮真正缺的不是"货源在哪"，而是**这两个老供应商的实时出厂报价**。

### 9.2 顺带挖到一个能防技术事故的发现

在档实拍核验记着：电梯控制箱里的变压器是 **HXBC-169，输入 380V 50/60Hz，输出 0-18V / 0-30V-60V-127V**（`核验表_三线素材_参数与证据_20261028.md` L146）。

→ **它没有 220V 输出**。所以 380V 场合不能指望"箱内现成变压器"直接给 AC200-240V 的板子供控制电源；要么从 380V 电网取**相电压 220V**，要么另配 380V→220V 控制变压器。这条要在客户回答泵站电压后用到，避免我们顺口答应"380V 直接可用"。

### 9.3 问供应商要什么（脱敏模板，可直接发微信，不带客户与对客价）

```
X总，问几个价，报出厂裸价就行，不含运不含税：
1）液压梯/液压平台用的防挤压控制主板，3 层停靠，要带下降电磁阀控制和 12V 应急低速下降，通电带负载测好发——单块多少、10 块多少
2）不锈钢窄边外呼盒，24V，带楼层显示和钥匙开关——单价
3）拉丝不锈钢轿厢操纵箱，3 层，带显示、钥匙、蘑菇头急停、报警——单价，能否按我方开孔图做
4）配套静音交流接触器 + 热继 + 断路器一组（正泰或德力西同级）——成套价
5）KD700-2T-4.0GB 这个规格（220V 三相进 4.0kW）单台价；另外 380V 三相进同功率的型号有货吗，型号和起订量给我
```

### 9.4 授权状态与重跑

- 本轮 1688 取数结果：**0 条候选**。原始错误 `ALI1688_STORE_UNAVAILABLE: No accessible 1688 store is available. No remote operation was performed.`
- 该失败**不是**"1688 上没有货"，是本会话没有可用的 1688 授权店铺；执行器未做任何远程调用。
- 恢复方式：在宿主完成 1688 账号授权 + 店铺绑定；之后我按同一份 BOM 原查询重跑，无需你重述需求。我不自行调 `start_ali1688_auth`、不猜授权链接。
- 执行器本轮目录（仅回执，无业务数据）：`deliveries/20261103/se-20261103-215002/`。

---

## 十、背调增补与联系方式锁定（2026-11-04 建档 · 本会话独立复核）

> 增补时点：2026-11-04 10:00（北京时间）｜触发：Cooper 提供外部 AI 背调结论 + 平台「买家意图分析」面板照录
> **本轮取证方式**：主 Agent 用 `web_fetch` 实际打开 `https://bebee.com/za/people/elias-mupunhairi` 并读取页面正文；另用 `web_search` 核查雇主实体。逐字引号＝页面原文。

### 10.1 已核实事实（A 级 · 本轮实际打开原页）

| 维度 | 页面原文 / 字段值 | 取证 |
| :--- | :--- | :--- |
| 姓名 | `Elias Mupunhairi` | bebee.com/za profile 标题 |
| 职业自述 | `Lift installer`（梯安装工），分类 `Talent` | 同上 |
| 位置 | **`Durban, eThekwini Metropolitan Municipality`**（德班，依赫科威尼都会市） | 同上 |
| 履历自述 | `I have been in lift industry for 18 years as an installer. I have installed Otis, Mitsubishi, Schindler and currently for Vision. I have a company which does subcontracting to these local lift companies` | About 段逐字 |
| 计费与时点 | **`450 ZAR/hour`** ｜ `Member since February 12, 2023` | 同上 |
| 社交与评价 | `0 followers · 0 following` ｜ `No reviews yet` | 同上 |
| 公开手机 / 邮箱 | **页面未披露**。站内通道仅 `Send message` 与 `Request a quote / Request service` 两个按钮 | 本轮实测，未见 tel/mailto 链接 |

**→ 与国家判定的一致性**：BeBee 定位德班（ZA），与买家 ID 前缀 `za` 一致。§一 的 `[推断·未核实]` 现升级为**双源一致（平台 ID 前缀 + 公网档案）＝中高置信度**；仍**不等于**平台后台国别字段确认，§六-4 的后台截图待办**保留**。

**→ 雇主实体（B 级 · 搜索摘要，未打开原页）**：自述 `currently for Vision` 与南非 `Vision Elevators (Pty) Ltd`（官网 `visionelevators.africa`，LinkedIn 有组织页，Indeed/Glassdoor 有招聘条目）**名称吻合**。该实体公开渠道：`info@visionelevators.africa` / WhatsApp `+27 68 906 5168`。
⚠ 三点必须写死：① BeBee 只写 `Vision`，法人全称 `Vision Elevators (Pty) Ltd` 是**搜索补全，非买家自述**；② 这是**第三方雇主**的公开业务联系方式，**不是 Elias 本人号码**；③ 未经 Cooper 决定，**禁止**向雇主冷发开发信或打听他——一旦发出，等于告知对方"我们查到你的雇主"，直接烧掉这单信任。

### 10.2 身份关联的风险声明（不得当成已核实）

- 平台买家 `za29104228912yzdc` 与 BeBee `Elias Mupunhairi` 的关联**只有"姓名 + 国别 + 行业"三重吻合，没有平台侧交叉凭证**（无邮箱、无公司名、无电话）。`Mupunhairi` 为绍纳语姓氏，南非德班有大量津巴布韦籍电梯技工（§一 已注：`zw` 系姓氏）——**同名/同乡同业错配的概率不能忽略**。
- BeBee 为**自述型职业档案**（无审核、0 评价），页面数据由本人填写，非工商登记。
- 原文案"因南非 POPIA 限制所以爬不到手机"属**解释性推断**：BeBee 未披露号码是**平台门槛设计**（登录/付费墙），无证据表明是 POPIA 强制。禁止把这句写进任何对外或内部结论。
- **合规用法**：上述档案只可用于①判断买家专业度与谈判语域 ②核对技术参数口径 ③站内失联后的备用触达。**不得**用于绕开平台交易保障、也不得据此对外声称"我们知道你是谁/在哪/给谁干活"（买家侧观感等同施压）。

### 10.3 与 §一 已确认需求的校准（本条最重要 · 防话术答非所问）

| 外部背调材料说法 | 本档已核实的买家原话 | 校准结论 |
| :--- | :--- | :--- |
| 「采购动机＝**Monarch NICE3000 主板**烧板替换 / 老梯现代化改造」 | 11-03 询盘卡正文与聊天：**`elevator control panels and related controller boards for home lifts … 220V and 380V … multi-floor`**，随后明确 **`house lift hydraulic 3 floors`** | ❌ **不成立为主动询价**。NICE3000 与门式起重机只出现在平台「买家点击浏览商品分析」（浏览点击画像），他**一个字都没问过**。按其浏览记录去切 NICE3000 = 答非所问 |
| 「需要 **0.5–5T 移动门式起重机**用于机房吊曳引机」 | 同上，属浏览画像 | ❌ 未询价。可在**成交后**做二开，首轮不推 |
| 「切 WhatsApp 的理由＝Monarch 协议图纸核对」 | 他的真问题是**3 层液压家用梯配什么板 + 220V/380V 怎么接** | ✅ 换理由：**用他泵站/门机型式与液压板接线图**切入，才与他的处境同频 |

**行动口径**：§七 既有回复（HYD300 主推 / EC500 备选）**继续有效且优先级更高**；§十 的话术只做"要 WhatsApp + 补技术信息"的推进层，**不替换**§七 的产品主张。

### 10.4 CRM 录入字段（客户通 / 聊天备注）

| 字段 | 值 |
| :--- | :--- |
| 客户阶段 | 需求沟通 / 潜在高频工程复购客户 |
| 意向品类 | ① 液压家用梯控制板（3 停靠层，ATS-HYD300 主推、EC500 备选）②〔浏览〕Monarch NICE3000 主板 ③〔浏览〕0.5–5t 移动门式起重机 |
| 客户标签 | `南非德班` `电梯安装工/维保` `分包施工队` `高频备件潜力` |
| 聊天备注名 | `Elias-ZA-Durban-梯安装分包-液压家用梯+备件` |
| 结构化小记 | 阿里买家 `za29104228912yzdc`（注册 2023-09-25，无历史订单）。自述南非德班 lift installer，入行 18 年，装过 Otis/Mitsubishi/Schindler，现为"Vision"分包、自有分包公司，BeBee 时薪 450 ZAR。当前需求＝3 层液压家用梯控制板（问 220V/380V）。已定位 BeBee 档案，无公开手机/邮箱，站内失联后可用 BeBee `Send message` 兜底。报价与质保**未放行**（§五 / §十.6）。 |

### 10.5 对客推进气泡（英文可直接粘贴 · 附中文对照）

> 时区：南非 SAST = UTC+2，比北京**慢 6 小时**。最佳窗口 **北京 14:30–16:00（当地 08:30–10:00）**；北京上午＝德班凌晨，禁发。
> 三条分气泡发，不要合并成一段。发前先确认 §七 的 HYD300/EC500 主回复已发或同步发。

**Bubble 1**
```
hi Elias, hope things are good over in Durban
```
中文：你好 Elias，德班那边一切都好吧。（点城市拉同频，不套"Dear Sir / hope this email finds you well"）

**Bubble 2**
```
on your hydraulic house lift with 3 floors — I've got the board that handles pump up/down, solenoid, safety chain and 12V emergency lowering, plus the wiring drawing for it
```
中文：关于你那台 3 层液压家用梯——我这边有能管泵组升降、电磁阀、安全回路和 12V 应急下降的控制板，接线图也现成有。（**只说"现成有接线图"这一件我们确实有的东西**，见 §十.6 第 3 条）

**Bubble 3**
```
the drawing is a big PDF, TM keeps truncating files. drop your WhatsApp and I'll send it straight over with the terminal table
```
中文：图纸是个大 PDF，旺旺经常把文件压坏。你留个 WhatsApp，我直接连端子表一起发你。（给理由要**具体且真实**：文件传输，不是"我们平台不好用"）

**⚠ 不要用外部背调稿里的原句** `i have the exact wiring diagram and crane clearance specs ready for you`：① `crane clearance specs` 是他没问过的品类，露怯；② `exact`＋`ready for you` 是**未持有资产的口头交付承诺**。

### 10.6 风控与红线（发任何一条前逐条过）

1. **质保口径（2026-11-04 公司定调，凌驾本文件所有旧表述）**：买家画像里出现的 `保修期 1-2 年 / 1 年` 是**同行挂牌属性**，不是我们的承诺。对 Elias 一律**不报质保期限、不确认"有质保"**；被追问答 `warranty terms come from the supply side — I'll have them written into your quote`，并记录转人工。真源：`09_阿里后台AI知识库/01_模块正本/22_prohibited_claims_and_disclaimer_register_kb.md` §8。
2. **外发图纸脱敏（`asset-desensitization-preflight`）**：Monarch / Inovance 件保留**原厂标识**以证正品与协议通用，但**必须切除**规格书/接线图封底的国内直销电话、办事处邮箱、第三方国内旺铺链接；门式起重机图纸严禁出现国内拼装厂抬头、中文警告标识、带水印原图，统一套 ATS 技术封套。发前跑 lint，err 命中即不发。
3. **不得承诺未持有的资产**：`wiring diagram` / `terminal table` 只有**手上真有那份 PDF** 才说得出。液压梯专用图当前状态：`[待核]` —— 发话术前先确认 `10_对外交付/` 与本档 §九 的图源，没有就先做图再发。
4. **去绝对化（`fulfillment-risk-hedging-guard`）**：禁 `100% compatible / fully universal / zero damage`；一律 `designed for`、`subject to nameplate cross-check`。**380V 不得顺口答"直接可用"**（§九.2：箱内 HXBC-169 变压器无 220V 输出）。
5. **私域迁移的边界**：要 WhatsApp 只为传图纸与提速沟通；**不得**借此引导平台外成交或暗示绕开信保。报价与成交仍走阿里在线交易链路。
6. **不拿雇主做文章**：不向 Vision 侧外呼、不提"你给 Vision 做分包"。他自述的品牌/资历只在内部用于判断语域与技术可信度。
7. **定价仍未放行**：§四 §五 的四项批准（板价与成套价、保修、后台链接价对齐、运费口径）**一项都没批**，本轮**不得对 Elias 发任何价格**。

### 10.7 背调带来的待办增量（并入 §六 一起看）

| # | 待办 | 找谁 | 优先级 |
| :-: | :--- | :--- | :-: |
| 9 | 确认手上**是否真有液压梯 3 站接线图 + 端子表** PDF（没有就先制图，走 `image-edit-brief`/`canvas-parameter-generator`），才有资格发 §十.5 Bubble 2/3 | 你 + 设计 | **P0** |
| 10 | 发 §十.5 三条气泡前，先过 §十.6-2 脱敏 lint 与 §五 承诺闸门 | 你 | **P0** |
| 11 | 后台把 §十.4 标签/备注名/小记录入客户通（**同步动作，别只落本地档**） | 你 | P1 |
| 12 | 买家若报出旧板件号（`MCTC-MCB-C2/C3/B/G`）→ 走 §八 **三级寻源**，品牌件按 `[询价]`，不给死价与交期 | 买家回复 | P1 |
| 13 | 身份关联仍属**姓名级匹配**：拿到他 WhatsApp 后第一句要**技术验证**（让他拍泵站铭牌/旧板条码），用实物证据锁死"是同一个人、同一个项目" | 买家回复 | P1 |
| 14 | `Vision Elevators (Pty) Ltd` 法人全称与 Elias 的关系**未经核实**，禁止写入任何对外物料或用作背书 | 备查 | P2 |
