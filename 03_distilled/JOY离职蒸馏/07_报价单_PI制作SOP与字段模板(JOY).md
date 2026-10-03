# 07 · 报价单_PI 制作 SOP 与字段模板（JOY 离职归档）

> 来源：`01_原始素材/ATS-JOY-离职文件整理/报价单/叉车报价/意大利/PDC/ATS20260511.xlsx`（PI 样例）
> 抓取时间：2026-10-01
> 适用范围：向买家出具 Proforma Invoice / 报价单
> ⚠ 时效：银行账号/费率/交期为公司政策，以财务现行信息为准

## 一、这篇解决什么
JOY 用的 PI（形式发票）字段模板与报价结构范例，可直接照抄出单。

## 二、关键规则 / 操作要点（零度忠实，来自 ATS20260511.xlsx）
### PI 表头字段
- **SELLER**：ATS international trading；地址 Hubei, Wuhan, Hanyang Xinghuo road 110#；Tel +86 15927204010；Email atsj123@qq.com。
- **BUYER**：客户名/Attn./Add.（例：Paderna Clador Srl，意大利）。
- **PI No.**、**PRICE TERM**（例 EXW）、**PAYMENT TERM**、**PO No.**、**ISSUE DATE**、**QO No.**。
- 标题：**PROFORMA INVOICE**。

### 商品行
- 列：HS | items（含规格描述）| qty | Price | Amount | Reference Photo。
- 可单列**运费/运输成本**行（例：工厂→上海港运费 800；上海→Genova 20GP 危险品海运费 2800）。

### Remarks（固定条款，可复用）
1. Currency: **EURO**（也可按单改）。
2. 3 个工作日内未反馈视为接受条款。
3. Brand name: -（无牌）。
4. Lead time: 收到预付款后 **[45] 天**内。
5. Packing: 标准出口纸箱，适合集装箱运输。
6. 逾期付款按月 **1% 复利**计息（自到期日至付款日）。
7. port of loading Shanghai；Country original: China。

### BENEFICIARY（收款行，固定）
- BANK: **China Merchants Bank, WUHAN BRANCH**（招商银行武汉分行）
- SWIFT: **CMBCCNBS101**
- ACCOUNT NO. (USD) 127923485732000 / (RMB) 127923485710000 / (EURO) 127923485735000

### 附：产品规格表（同簿另一表，CDD-1.5T 样例）
- Model: CDD-1.5T；Battery Lead acid 24V200AH；Motor 24V1.5KW；Charger 24V30A。
- Material: **304 stainless**；capacity 1500kg / 2.5m；Dimension Packaging 2.1×0.85×1.78；wooden cabinet 140 euro；weight 873。

## 三、对本公司（ATS）的上架启示
- [建议] 把 SELLER/BENEFICIARY/Remarks 固化为 PI 模板（财务确认账号现行有效后），新报价只填空商品行。
- [建议] 汇率与 EUR/USD/RMB 账号以财务最新为准，出单前核对。

## 四、时效与风险
- 银行 SWIFT/账号、45 天交期、1% 复利为政策，随公司变；发布前核对。
- 危险品海运（例中标 "Dangerous goods"）涉及合规，[待核查] 当前危险品出运流程。

## 五、待核查
- 招商银行账号三币种是否仍现行有效（财务确认）。
- 45 天 lead time、1% 月复利是否仍为现行条款。
- 不锈钢/危险品相关表述与合规要求。
