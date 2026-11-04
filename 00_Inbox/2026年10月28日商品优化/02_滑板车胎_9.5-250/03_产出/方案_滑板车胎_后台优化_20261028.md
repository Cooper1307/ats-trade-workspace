# 方案 · 电动滑板车真空胎 · 后台优化

> **对象**：阿里国际站商品 `1601961370696`（页面显示 87pa2e 主图视频，标题含 `ISO 9.5-2.50`）
> **日期**：2026-10-28　｜　**性质**：可直接照抄填报的后台设计稿
> **注意**：该商品在《03_distilled/data/ATS商品列表_清洗版.csv》中记为**交易品·已上架**，而本次快照页显示**商机品**。两种状态不一致，改动前请先在后台确认它到底是"在架商品"还是"未提交草稿"——**在架商品的改动会直接影响线上排名，本方案按"最小改动"设计**。

---

## 一、现状体检（按严重度排序）

| # | 问题 | 现状 | 影响 | 级别 |
| :-: | :--- | :--- | :--- | :-: |
| 1 | 标题含 `ISO` | "ISO 9.5-2.50 Rubber Tubeless Tire…" | `ISO` 是标准代号，未注明具体标准号即暗示认证，属无依据表述 | P0 |
| 2 | 规格维度错配 | SKU 用"载荷能力 100kg/75kg × 材质 Nylon/Rubber"拆成 4 个 | 轮胎不是按载荷和材质卖的，4 个伪变体让买家无法选择，也稀释权重 | P0 |
| 3 | 公司介绍/FAQ 错配 | 叉车 + 不锈钢 + "complete CE certification" 文案 | 与轮胎无关，且含无依据认证承诺 | P0 |
| 4 | 型号/品牌空白 | 型号空、品牌空 | 放弃型号词与品牌词流量 | P1 |
| 5 | 主图与详情图 | 详情图 11 张，多为 PACKAGE/客户案例/宣传拼图；本地缓存仅 350×350 缩略 | 缺干净的产品主图；缩略图低于平台 640×640 门槛，不能直接用 | P1 |
| 6 | 价格尾数 | $7.89 / $7.39 | 2026-09-29 价格合规审计建议 $7.42 / $7.85（美分进池），现页仍为旧值 | P2（需你定） |
| 7 | 卖点 | 5 条，含 "Lightweight (610g)"（无实测来源）、"Brand New"（空洞） | 610g 无证据；Brand New 不产生决策信息 | P2 |
| 8 | 物流信息 | 重量/体积"已填写"，但快照读不到具体数值；发货期 1 件 9 天 | 无法复核是否与实物一致 | P2（待核） |

---

## 二、标题（112/128 字符）

```
Rubber Tubeless Tire 9.5-2.50 4PR Nylon Reinforced Off-Road Electric Scooter Replacement Vacuum Tyre Wheel Parts
```

- 字符数：**112**（实测，落在 110–120 窗口）
- 中文对照：橡胶真空胎 9.5-2.50 · 4PR 尼龙加强 · 越野花纹 · 电动滑板车替换真空胎 · 轮类配件
- 相比现标题：**删掉 `ISO`**（无标准依据）、删掉 `Factory Price`（无信息量），补 `Wheel Parts`（类目相关词）
- **不写 610g**：该数字仅见于现卖点自述，无实测或供应商书面依据，`[待核]` 后再决定是否回填

### 西语标题（需母语复核）

```
Llanta tubular de caucho 9.5-2.50 4PR reforzada con nylon, dibujo todoterreno, repuesto para patinete eléctrico
```

中文回译：橡胶真空胎 9.5-2.50，4PR 尼龙加强，越野花纹，电动滑板车替换件。

---

## 三、属性修正

| 区块 | 字段 | 现值 | 改为 | 依据 |
| :--- | :--- | :--- | :--- | :--- |
| 必填 | 保修期 | 空 | 需你定：填 `1 Year` 或 `Not Applicable` | 无质保政策文件，`[待核]` |
| 必填 | 原产地 | 已填 | China | — |
| 必填 | 适用行业 | 已选 18 项 | 保留（无需改） | — |
| 必填 | 重量（千克） | 已填（值未读到） | 用实物称重复核后保留 | `[待核]` |
| 其他 | 品牌 | 空 | `ATS` 或留空 | 不写第三方品牌 |
| 其他 | 型号 | 空 | `9.5-2.50 4PR` | 规格代号即型号，无需另造 |
| 其他 | 轴承 | no | 保留 | 轮胎不含轴承 |
| 其他 | 轮圈材质 | Nylon | **清空或改 N/A** | 本品为纯胎，不含轮圈，填 Nylon 会误导 |
| 其他 | 省份 | Hubei | 保留 | — |

---

## 四、规格与 SKU 重构（P0）

**现状**：4 个 SKU = 载荷能力（100kg / 75kg）× 材质（Nylon / Rubber）。轮胎并不按这两项区分，属于"为了凑变体而生造维度"。

**改为**（二选一，按实际库存定）：

| 方案 | 规格项（≤3） | SKU 数 | 适用情形 |
| :--- | :--- | :-: | :--- |
| **甲（建议）** | 尺寸 `9.5-2.50` × 层级 `4PR` × 花纹 `Off-Road` | 1 | 只有这一个规格，直接收敛为单 SKU |
| 乙 | 花纹 `Off-Road` / `Street` | 2 | 若与兄弟商品 `1601962843389`（街道花纹）合并展示时才用 |

> 采用甲时，同时把"材质"从规格维度里移除（Nylon 加强写在卖点与详情里即可）。

---

## 五、关键词（≤384 字符）

```
electric scooter tire,9.5-2.50 tubeless tyre,4PR nylon reinforced tire,scooter vacuum tyre,off-road scooter tire,e-scooter replacement tyre,rubber tubeless tire,rubber tyre wheel parts
```

---

## 六、适用场景与买家

| 买家 | 场景 | 采购动机 |
| :--- | :--- | :--- |
| 滑板车整车厂/组装厂 | 小批量配套 | 单价低、规格标准、可混装 |
| 维修/配件店 | 补库存 | MOQ 100 可接受、可空运小包 |
| 电商卖家（跨境） | 备货 | 轻小件、物流成本低 |
| 经销商 | 区域分销 | 两级阶梯价，量大价优 |

> 注意：本店主营物料搬运与电梯配件，此品属**跨类目补充品**。详情页不要硬扯叉车/电梯，避免买家困惑；用轮胎自身的场景即可。

---

## 七、图片计划

| 位 | 内容 | 现状 |
| :--- | :--- | :--- |
| 主图 1 | 白底正面整胎（含胎侧规格字） | ❌ 缺（本地仅 350px 缩略） |
| 主图 2 | 45° 侧视（显胎宽与扁平比） | ❌ 缺 |
| 主图 3 | 胎面花纹特写 | ❌ 缺（现有"Upgraded tread"是英文宣传拼图，非纯产品图） |
| 主图 4 | 胎侧规格/品牌刻字特写 | ❌ 缺 |
| 主图 5 | 包装（成卷/成捆） | ❌ 缺 |
| 详情-参数图 | 尺寸示意（外径/胎宽/适配轮辋） | ❌ 缺，且缺实测数据 |
| 详情-场景图 | 滑板车装车实拍 | ❌ 缺 |

**结论**：现有 11 张详情图是"PACKAGE / 客户案例 / 服务拼图"，属公司宣传图，不能替代产品图。**必须补产品实拍原图（≥1000×1000）**，否则主图位无法合规。

本地参考缩略（仅可看不可上传）：`02_滑板车胎_9.5-250/素材/参考缩略_350px/`（14 张，350px）

---

## 八、价格、物流、证书

| 项 | 现值 | 建议 | 说明 |
| :--- | :--- | :--- | :--- |
| 阶梯价 | $7.89（100–499）/ $7.39（≥500） | 二选一：保持现值，或按 2026-09-29 审计改 **$7.42 / $7.85** | 两者差 6%，改动会影响在架转化，**请你定** |
| MOQ | 100 件 | 保留 | 与阶梯价匹配 |
| 发货期 | 1 件 9 天；≥2 协商 | 保留 | 9 天偏长，若有现货可压到 5–7 天提转化 |
| 物流属性 | 普货 | 保留 | 橡胶制品非危险品 |
| HS | 40119080（预估关税 40.9%） | 保留，报关行复核 | 平台按类目推荐，不自行改写 |
| 证书 | 已关联 CE `ICR/VC/HM250620`，验真成功 | 保留 | 可在 FAQ 提"可提供"，但不要写"全系认证" |

---

## 九、专属 FAQ（与共用 6 条合计 8 条）

| 问题 | 回答 |
| :--- | :--- |
| What does 9.5-2.50 mean and what does it fit? | 9.5-2.50 is the tyre size code. Please check the size marking on your existing tyre sidewall and confirm rim width and clearance before ordering; we can cross-check the size from a photo of your old tyre. |
| Is a CE certificate available for this tyre? | A CE certificate is on file for this model and can be provided on request. Please confirm the required standard and destination market before ordering, as certificate scope is model-specific. |

---

## 十、卖点修订（≤5 条，"标题：内容"格式）

| # | 新卖点 | 替换掉 |
| :-: | :--- | :--- |
| 1 | **Nylon Reinforced Carcass:** 4PR nylon layer improves puncture resistance on rough pavement and gravel. | 原"Nylon Reinforced" |
| 2 | **Tubeless Fitment:** Seals against the rim without an inner tube, simplifying replacement and reducing sudden flats. | 保留原意，改写更具体 |
| 3 | **Off-Road Tread:** Block pattern clears loose gravel and holds grip on mixed surfaces. | 原"Tubeless Design"合并 |
| 4 | **Size-Matched Replacement:** The common 9.5-2.50 size code lets buyers match the existing tyre before ordering. | 原"Lightweight (610g)"（无实证） |
| 5 | **Low MOQ:** Orders start at 100 pieces with two price tiers for growing order volumes. | 原"Brand New"（空洞） |

---

## 十一、提交前校验清单

- [ ] 标题无 `ISO`、无 `Factory Price`，字符 112/128
- [ ] 规格维度改为 尺寸/层级/花纹，SKU 收敛为 1（或按乙案 2）
- [ ] 品牌、型号已填；轮圈材质已清空或 N/A
- [ ] 公司介绍换为共用正稿（1,873 字符）
- [ ] FAQ 8 条，无"complete CE certification"表述
- [ ] 主图 ≥4 张 ≥640×640（**当前不达标，需补图**）
- [ ] 价格口径已确认（保持 $7.89/$7.39 或改 $7.42/$7.85）
- [ ] 在后台确认商品状态：在架 或 草稿
