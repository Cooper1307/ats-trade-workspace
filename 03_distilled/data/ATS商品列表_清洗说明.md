# ATS International Trading · 商品列表清洗说明

- 数据源：用户粘贴的店铺商品列表原始文本（含「营销品名 / 商品类型&层级 / 价格 / 负责人 / 更新时间 / 质量分及整改项 / 状态 / 月曝光量 / 操作」）
- 清洗日期：2026-09-29
- 记录数：**34** 条（商品ID 全局唯一，无重复）
- 配套文件：`03_distilled/data/ATS商品列表_清洗版.csv`（24 列，UTF-8）、`03_distilled/data/ATS商品列表_清洗版.json`（含 schema 与 aggregate）

---

## 一、字段字典（CSV/JSON 同名同义）

| 字段 | 类型 | 说明 |
|---|---|---|
| `product_id` | string | 商品ID，**保留原始数字串**，不做数值转换 |
| `title` | string | 营销品名（英文标题原样保留） |
| `product_type` | enum | `交易品` / `商机品` |
| `product_tier` | enum | `普通品` / `潜力优品` / 空（源数据为 `-`） |
| `tier_upgrade_flag` | boolean | 源列表是否给出「提升商品层级」建议 |
| `model` | string | 型号；空 = 源数据未给出或为 `-` |
| `group_name` | string | 商品分组；空 = 源数据未给出 |
| `currency` | string | 固定 `USD` |
| `price_min` / `price_max` | number | 价格区间（USD）；单一定价时两者相等 |
| `price_unit` | enum | `Piece` / `Unit` |
| `regional_pricing` | boolean | 源是否含「国家/区域定价」 |
| `owner` | string | 负责人 |
| `updated_at` | date | `YYYY-MM-DD` |
| `quality_score` | integer | 质量分 |
| `quality_fix` | string | 质量分整改项 |
| `audit_status` | string | 审核状态 |
| `listing_status` | string | 上架状态 |
| `monthly_impressions` | integer | 月曝光量 |
| `has_video` | boolean | 源是否含「视频」标签 |
| `optimized` | boolean | 源是否含「已优化」标签（见下方口径说明） |
| `semi_managed` | boolean | 源是否含「加入半托管」 |
| `rfq_managed` | boolean | 源是否含「RFQ托管」 |
| `activity_locked` | boolean | 源是否含「活动锁定」 |
| `data_quality_notes` | string | 本行清洗疑点；空 = 无疑点 |

**布尔口径（重要）**：`true` = 源文本出现该标签；`false` = 源文本**未出现**该标签。因为原始粘贴内容可能本身缺行，`false` 只代表「本次源数据未显示」，**不等于**平台侧未开启/未托管。若需权威状态，请以商家后台为准。

---

## 二、清洗时保留原貌、未做推断的地方

1. **`optimized=false`（11 条）**：编号 1601771628609、1601910323563、1601918970697、1601953308947、1601948536956、1601946797884、1601946436693、1601944232149、1601910380522、1601910354796、1601910377687 对应的记录中，源文本没有「已优化」行。按上述口径记为 `false`，未做任何补写。
2. **型号为空的 4 条**（1601952644297 / 1601771628609 / 1601964231802 / 1601962586209）：源文本型号字段只剩一个「托」字（粘贴截断），已置空并在 `data_quality_notes` 标注，**未猜测型号**。
3. **型号为 `-` 的 4 条**（1601953308947 / 1601951248494 / 1601951089350 / 1601951041436）：源文本即 `-`，已置空并标注。
4. **分组缺失 1 条**（1601962620640 · 110mm U Shape Grab Handle）：源文本无「分组」行，`group_name` 留空并标注。
5. **单一定价的 2 条**：1601771628609（`US $43.76 / Unit`）、1601951168340 为区间但单位为 `Unit` —— 均按源文本计价单位保留，`price_min = price_max` 仅用于 1601771628609。
6. **时间异常 1 条**：1601910377687（Stainless Steel 3Ton Manual Hydraulic Pallet Truck）更新时间为 `2026-08-13`，是全表唯一非 2026-09 的记录，疑似长期未维护——仅标注，未改动日期。
7. **层级为 `-` 的 2 条**：1601965943238、1601964870890 源文本层级显示为 `-`，`product_tier` 留空，未归入普通品或潜力优品。

---

## 三、清洗后统计（可由 CSV 复算）

| 维度 | 结果 |
|---|---|
| 商品类型 | 交易品 14 · 商机品 20 |
| 商品层级 | 潜力优品 13 · 普通品 19 · 未标注 2 |
| 分组 | Logistics & Warehouse Equipment 23 · Electric Stacker 5 · Hydraulic lifting working Platform 2 · Forklift Spare Parts 2 · Stainless Steel Forklift 1 · 未标注 1 |
| 计价单位 | Piece 32 · Unit 2 |
| 国家/区域定价 | 4 条 |
| 加入半托管 | 30 条 |
| RFQ托管 | 34 条（全覆盖） |
| 活动锁定 | 7 条 |
| 已优化 | 23 条 |
| 月曝光量合计 | 91，其中 7 条非 0（44 / 19 / 11 / 9 / 3 / 3 / 2） |
| 价格区间 | USD 0.17 – 65,499.89 |
| 更新时间区间 | 2026-08-13 – 2026-09-28 |

> 全表 34 条商品**质量分均为 5 分**、审核状态均为**审核通过**、上架状态均为**已上架**、负责人均为 **Chen Cooper**，因此这些恒定列在阅读表头中省略，完整值见 CSV/JSON。

---

## 四、可读速览表（关键列）

| # | product_id | 品名（简） | 类型 | 层级 | 型号 | 分组 | 价格(USD) | 单位 | 区域定价 | 更新 | 月曝光 | 半托管 | 活动锁定 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1601965943238 | Hydraulic Cargo Lift Guide Rail Vertical Freight Elevator 1000kg 10m | 商机品 | - | ATS-HL10 | L&WE | 1308.69–1422.77 | Piece | 否 | 2026-09-28 | 0 | 是 | 否 |
| 2 | 1601964870890 | Electric Wire Rope Cargo Lift 10m Guide Rail 500kg | 商机品 | - | ATS-WL10 | L&WE | 920.21–969.88 | Piece | 否 | 2026-09-28 | 0 | 是 | 否 |
| 3 | 1601952644297 | Mecanum Wheel 8 Inch 203mm Steel Omnidirectional | 交易品 | 潜力优品 | — | L&WE | 185.21–199.89 | Piece | 是 | 2026-09-26 | 0 | 否 | 否 |
| 4 | 1601953956324 | Pallet Shuttle Racking System Drive-in Rack ATS | 商机品 | 普通品 | ATS-SR01 | L&WE | 41.89–64.89 | Piece | 否 | 2026-09-26 | 0 | 是 | 否 |
| 5 | 1601771628609 | Wooden Furniture Moving Dolly Cart 60x45cm 150kg | 交易品 | 潜力优品 | — | L&WE | 43.76 | Unit | 否 | 2026-09-26 | 44 | 否 | **是** |
| 6 | 1601910323563 | Manual Hydraulic Double Scissor Lift Table Cart 350kg | 交易品 | 普通品 | — | L&WE | 219.30–245.55 | Piece | 否 | 2026-09-26 | 11 | 是 | **是** |
| 7 | 1601962843389 | Electric Scooter Tubeless Tire 9.5x2.50 4PR | 交易品 | 潜力优品 | — | L&WE | 5.99–7.99 | Piece | 否 | 2026-09-26 | 0 | 是 | 否 |
| 8 | 1601918970697 | Manual Single Scissor Hydraulic Lift Table Cart 200kg | 交易品 | 潜力优品 | — | L&WE | 140.03–164.30 | Piece | 否 | 2026-09-26 | 2 | 是 | **是** |
| 9 | 1601964231802 | Metal Mecanum Wheel Set of 4 76mm | 交易品 | 潜力优品 | — | L&WE | 189.73–199.45 | Piece | 否 | 2026-09-26 | 0 | 否 | 否 |
| 10 | 1601951380611 | 1 Ton Lifting Coil Transfer Cart LiFePO4 | 商机品 | 普通品 | — | L&WE | 4179.89–4849.89 | Piece | 否 | 2026-09-25 | 0 | 是 | 否 |
| 11 | 1601962620640 | 110mm Matte Black U Shape Grab Handle | 交易品 | 潜力优品 | — | — | 0.17–1.41 | Piece | 是 | 2026-09-24 | 0 | 是 | 否 |
| 12 | 1601953308947 | 380V HHBB 1Ton Electric Chain Hoist 6m | 商机品 | 普通品 | — | L&WE | 379.89–479.89 | Piece | 否 | 2026-09-24 | 0 | 是 | 否 |
| 13 | 1601948536956 | 1.5 Ton Walkie Electric Stacker CDD15N | 商机品 | 普通品 | CDD15N | Electric Stacker | 2669.89–2869.89 | Piece | 否 | 2026-09-24 | 0 | 是 | 否 |
| 14 | 1601951248494 | ATS 500kg Tilting Slab Table Cart | 商机品 | 潜力优品 | — | L&WE | 489.89–679.89 | Piece | 否 | 2026-09-24 | 0 | 是 | 否 |
| 15 | 1601949033643 | Heavy Duty 500kg Wire Mesh Roll Cage Container | 商机品 | 普通品 | ATS-RC500 | L&WE | 54.89–74.89 | Piece | 否 | 2026-09-24 | 0 | 是 | 否 |
| 16 | 1601946797884 | 1.5 Ton Electric Walkie Stacker 3m Curtis | 商机品 | 普通品 | — | Electric Stacker | 2029.89–2199.89 | Piece | 否 | 2026-09-24 | 0 | 是 | 否 |
| 17 | 1601946436693 | 1 Ton Walking Electric Stacker 2m | 商机品 | 潜力优品 | — | Electric Stacker | 1135.89–1229.89 | Piece | 否 | 2026-09-24 | 0 | 是 | 否 |
| 18 | 1601951089350 | 2 Ton Stationary Scissor Lift Table 3m | 商机品 | 潜力优品 | — | Hydraulic Platform | 1179.89–1479.89 | Piece | 是 | 2026-09-24 | 0 | 是 | 否 |
| 19 | 1601951344107 | Transmission Drive Shaft H05H3-30001 Heli 8T 10T | 商机品 | 普通品 | — | Forklift Spare Parts | 50.89–60.89 | Piece | 否 | 2026-09-24 | 0 | 是 | 否 |
| 20 | 1601944232149 | Electric Stacker 1 Ton 1600mm Walkie | 商机品 | 普通品 | — | Electric Stacker | 409.89–439.89 | Piece | 否 | 2026-09-24 | 0 | 是 | 否 |
| 21 | 1601951041436 | 1 Ton Electric Hydraulic Scissor Lift Table 2.5m 220V | 商机品 | 普通品 | SJY1-2.5 | Hydraulic Platform | 419.89–549.89 | Piece | 是 | 2026-09-24 | 0 | 是 | 否 |
| 22 | 1601958852611 | Heavy Duty Mobile Roll Container Oxford Liner | 商机品 | 普通品 | — | L&WE | 57.89–77.89 | Piece | 否 | 2026-09-24 | 0 | 是 | 否 |
| 23 | 1601951168340 | 37 Ton Hydraulic Container Side Loader Trailer | 商机品 | 普通品 | ATS-CSL37 | L&WE | 64499.89–65499.89 | Unit | 否 | 2026-09-24 | 0 | 是 | 否 |
| 24 | 1601952472153 | 2.5Ton Double Jaw Scissor Lifting Clamp | 商机品 | 普通品 | — | L&WE | 41999.89–47999.89 | Piece | 否 | 2026-09-24 | 0 | 是 | 否 |
| 25 | 1601951022103 | Heavy Duty 3-Tier Selective Pallet Rack | 商机品 | 普通品 | — | L&WE | 159.89–219.89 | Piece | 否 | 2026-09-24 | 0 | 是 | 否 |
| 26 | 1601960037938 | Stackable Grid Plastic Pallet 1200x1000mm | 商机品 | 普通品 | — | L&WE | 15.79–30.79 | Piece | 否 | 2026-09-24 | 0 | 是 | 否 |
| 27 | 1601952166074 | 16 Inch 16x1.75 Pneumatic Spoke Wheel | 商机品 | 潜力优品 | — | L&WE | 5.09–15.79 | Piece | 否 | 2026-09-24 | 0 | 是 | 否 |
| 28 | 1601962586209 | Plastic Ball Transfer Unit Conveyor Caster | 交易品 | 潜力优品 | — | L&WE | 2.00–2.39 | Piece | 否 | 2026-09-24 | 0 | 否 | 否 |
| 29 | 1601961370696 | ISO 9.5-2.50 Rubber Tubeless Tire 4PR | 交易品 | 潜力优品 | — | L&WE | 7.39–7.89 | Piece | 否 | 2026-09-24 | 0 | 是 | 否 |
| 30 | 1601962583511 | Heavy Duty Industrial Control Lever Assembly | 交易品 | 潜力优品 | — | Forklift Spare Parts | 596.15–597.99 | Piece | 否 | 2026-09-24 | 0 | 是 | 否 |
| 31 | 1601910306916 | Mobile Electric Hydraulic Scissor Lift Table Trolley 1.5m | 交易品 | 普通品 | — | L&WE | 595.20–613.91 | Piece | 否 | 2026-09-21 | 9 | 是 | **是** |
| 32 | 1601910380522 | Electric Articulated Hydraulic Pallet Stacker Crane | 交易品 | 普通品 | — | Electric Stacker | 677.13–709.33 | Piece | 否 | 2026-09-21 | 19 | 是 | **是** |
| 33 | 1601910354796 | 200KG Manual Single Scissor Lift Table Cart | 交易品 | 普通品 | — | L&WE | 138.03–153.66 | Piece | 否 | 2026-09-21 | 3 | 是 | **是** |
| 34 | 1601910377687 | Stainless Steel 3Ton Manual Hydraulic Pallet Truck | 交易品 | 普通品 | BXG | Stainless Steel Forklift | 795.33–823.48 | Piece | 否 | **2026-08-13** | 3 | 是 | **是** |

> 品名与分组为便于阅读做了截断/缩写，**完整原文以 CSV / JSON 为准**。`L&WE` = Logistics & Warehouse Equipment，`Hydraulic Platform` = Hydraulic lifting working Platform，`—` = 源数据未给出。
