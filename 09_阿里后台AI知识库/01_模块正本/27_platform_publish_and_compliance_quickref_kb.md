# Alibaba.com Product Publishing and Compliance Quick Reference

> 版本：v1.0 ｜ 建立：20261103 ｜ 真源：`../03_distilled/10_阿里国际站_产品发布SOP.md`; `../03_distilled/15_阿里国际站_发品策略思维导图.md`; `../03_distilled/16_图片合规与可用性评估_2026年9月7日编辑.md`; `../03_distilled/18_定向征品发品实盘记录.md`; `../03_distilled/语雀发品蒸馏/FAQ与答疑/24_商品详情页_热门问题FAQ.md`; `../03_distilled/语雀发品蒸馏/合规与规则变更/26_重复铺货_合规与工具迁移.md`; `../03_distilled/data/ats_master.json`; `21_export_documents_certificates_and_customs_kb.md` ｜ 审校状态：待人工终审
> Entity: ATS INTERNATIONAL TRADING ｜ Alibaba.com store ats202505 ｜ Website: atstrading.cn
> 规则以平台后台与官方帮助中心当日生效版本为准，本表为内部速查（整理日期 20261104）。

## Scope

- Provide a field-level publishing and compliance reference for the Alibaba.com product workspace.
- Keep category, attribute, specification, image, detail, logistics and service checks separate from product facts.
- Mark unsupported or time-sensitive platform details as `【待核实】` rather than filling them from memory.
- Keep cross-store and subaccount duplicate-listing guidance at platform-rule level without exposing account ownership data.

## 1. Category, attributes and specifications

The recorded category path is `Material Handling >> Transportation >> Forklifts >> Electric Forklifts`. Use the selected category page as the live screen reference because category labels and attribute lists may change. 来源：`../03_distilled/10_阿里国际站_产品发布SOP.md §一 类目路径`；`../03_distilled/data/ats_master.json §platform_ali_publish.category_path`

| Check | Quick reference |
|---|---|
| Category path | Material Handling >> Transportation >> Forklifts >> Electric Forklifts. 来源：`../03_distilled/10_阿里国际站_产品发布SOP.md §一 类目路径` |
| Required attributes | Status; fork specification L×W×H; battery model; side shifter; place of origin; drive type; fork length; forklift tyre; load centre distance; work mode. 来源：`../03_distilled/10_阿里国际站_产品发布SOP.md §三 必填属性`；`../03_distilled/data/ats_master.json §platform_ali_publish.required_attributes` |
| Specification count | Up to 3 specification dimensions can be selected for the recorded category. 来源：`../03_distilled/10_阿里国际站_产品发布SOP.md §五 商品规格`；`../03_distilled/data/ats_master.json §platform_ali_publish.spec_options_max` |
| Load-rating enumeration | Recorded values include 300kg and 0.5, 0.75, 1, 1.2, 1.5, 1.8, 2, 2.5, 3, 3.5, 4, 4.5, 5, 6, 7, 8, 9 and 10 Ton. A custom value is shown in the SOP. 来源：`../03_distilled/10_阿里国际站_产品发布SOP.md §五 额定载重量`；`../03_distilled/data/ats_master.json §platform_ali_publish.spec_load_rating_enum_ton/spec_load_rating_enum_kg` |
| Maximum-height enumeration | Recorded values are 1500, 1600, 2000, 2500, 3000, 3500, 4000, 4500, 5000, 5500, 6000, 7000, 8000 and 9000 mm. 来源：`../03_distilled/10_阿里国际站_产品发布SOP.md §五 最大高度`；`../03_distilled/data/ats_master.json §platform_ali_publish.spec_max_height_enum_mm` |
| Title length | Hard field limit 128 characters; the operating recommendation is 110–120 characters including spaces. 来源：`../03_distilled/10_阿里国际站_产品发布SOP.md §十四 标题组合规则`；`../03_distilled/data/ats_master.json §platform_ali_publish.detail_limits.title_hard_limit_chars/title_recommended_chars` |
| Selling points | Optional field, up to 2000 characters and up to 5 points; use Title: Content, natural sentences, consistent facts and reduced repetition. 来源：`../03_distilled/10_阿里国际站_产品发布SOP.md §十、§十四`；`../03_distilled/data/ats_master.json §platform_ali_publish.detail_limits` |
| FAQ limits | The recorded detail page allows up to 8 FAQs, with a question limit of 150 characters and an answer limit of 500 characters. 来源：`../03_distilled/10_阿里国际站_产品发布SOP.md §十 商品详情`；`../03_distilled/data/ats_master.json §platform_ali_publish.detail_limits` |

**Q**: How should a variation be entered?

**A**: First check whether it is a variation of the same product. Where the platform supports the relevant dimensions, place variations under one product and use the permitted SKU or specification structure. The rule for an exact current SKU layout outside the recorded category is `【待核实】`. 来源：`../03_distilled/语雀发品蒸馏/合规与规则变更/26_重复铺货_合规与工具迁移.md §二 关键规则 / 操作要点`；`../03_distilled/语雀发品蒸馏/SKU与商详治理/32_商品规格发布升级SOP.md §商品规格发布`（现役蒸馏件名称以目录清单为准）

## 2. Images and product details

For the recorded publishing flow, prepare at least 4 product images. Keep each image within 5M, square and above 640×640; jpeg, jpg and png are recorded formats. The main product video is recorded as no more than 45 seconds and no more than 100M. 来源：`../03_distilled/10_阿里国际站_产品发布SOP.md §二 图片与视频要求`；`../03_distilled/data/ats_master.json §platform_ali_publish.image_rules`

| Check | Quick reference |
|---|---|
| Main-image technical gate | Square ratio, above 640×640, suggested size no more than 1000×1000, each file no more than 5M, in jpeg, jpg or png. 来源：`../03_distilled/16_图片合规与可用性评估_2026年9月7日编辑.md §一 平台规范要点` |
| Composition | Keep the subject prominent, use a clean light background, use one main subject, keep labels legible and limit text. 来源：`../03_distilled/16_图片合规与可用性评估_2026年9月7日编辑.md §一 通用规则` |
| Six-position reference | The strategy reference lists product photo, 360-degree view, application scene, store advantage, certificate plus factory scene, and packing or dispatch scene. Treat missing assets as a preparation task, not as an achieved status. 来源：`../03_distilled/15_阿里国际站_发品策略思维导图.md §2.2`；`../03_distilled/16_图片合规与可用性评估_2026年9月7日编辑.md §一` |
| Detail-page images | The structured detail area records 0/30 image positions and supports specification, scene, detail and other image types. 来源：`../03_distilled/10_阿里国际站_产品发布SOP.md §十 商品详情`；`../03_distilled/data/ats_master.json §platform_ali_publish.detail_limits.product_images` |
| Editing check | After AI-assisted image work, perform a complete visual review. Local edits can affect other regions. 来源：`../03_distilled/15_阿里国际站_发品策略思维导图.md §4 AI 工具使用避坑要点`；`../03_distilled/16_图片合规与可用性评估_2026年9月7日编辑.md §五 P2` |

**Q**: Can an existing image be copied into a similar product?

**A**: The FAQ records that publishing a similar product does not copy images, so prepare and upload the relevant images again. The current interaction after any platform migration is `【待核实】`. 来源：`../03_distilled/语雀发品蒸馏/FAQ与答疑/24_商品详情页_热门问题FAQ.md §二 关键规则 / 操作要点`

## 3. Pricing, delivery and logistics

The recorded category allows up to 4 price intervals and up to 3 delivery-period intervals. Each delivery interval combines quantity and estimated days. Delivery data enters the Trade Assurance process in the source record, so the value should follow the actual fulfilment plan and be checked before submission. 来源：`../03_distilled/10_阿里国际站_产品发布SOP.md §六 价格设置、§七 发货期`；`../03_distilled/data/ats_master.json §platform_ali_publish.price_tier_max/delivery_period_max_tiers/delivery_period_risk`

| Check | Quick reference |
|---|---|
| Price tiers | No more than 4 intervals are recorded; each interval uses a minimum quantity and a US-dollar price. 来源：`../03_distilled/10_阿里国际站_产品发布SOP.md §六 价格设置`；`../03_distilled/data/ats_master.json §platform_ali_publish.price_tier_max` |
| Delivery tiers | No more than 3 intervals are recorded; each interval combines quantity and estimated days. 来源：`../03_distilled/10_阿里国际站_产品发布SOP.md §七 发货期`；`../03_distilled/data/ats_master.json §platform_ali_publish.delivery_period_max_tiers` |
| Logistics fields | Record gross weight per piece, length, width and height per piece with up to 3 decimal places, logistics attribute and danger level, with battery-category review where relevant. 来源：`../03_distilled/10_阿里国际站_产品发布SOP.md §八 物流信息`；`../03_distilled/data/ats_master.json §platform_ali_publish.logistics_required` |
| Freight-template gate | The source lists minimum-quantity delivery period, weight, volume and logistics attribute as prerequisites before a freight template can be selected. 来源：`../03_distilled/10_阿里国际站_产品发布SOP.md §八 物流提供方式的前置条件` |
| Heavy-cargo safeguard | For a heavy-equipment case in the live record, the operating choice is buyer-and-seller negotiated logistics because a smart template may fail to calculate. For other product types and current platform scope, `【待核实】`. 来源：`../03_distilled/18_定向征品发品实盘记录.md §二 2.2 主题 9485808` |

**Q**: When should negotiated logistics be selected?

**A**: When the cargo is heavy or outside the smart-template calculation case, pause the template selection and check the negotiated-logistics option. Record the actual weight, volume and logistics attributes first. The broad current definition of heavy cargo is `【待核实】`. 来源：`../03_distilled/18_定向征品发品实盘记录.md §二 2.2`；`../03_distilled/10_阿里国际站_产品发布SOP.md §八`

## 4. HS prerequisite, services and certificates

For the recorded electric-forklift flow, the US HS maintenance prerequisite is a completed title and completed required attributes. The buyer as Importer of Record remains responsible for destination-country final classification and import checks. 来源：`../03_distilled/10_阿里国际站_产品发布SOP.md §三、§八`；`21_export_documents_certificates_and_customs_kb.md §3–§4`

| Check | Quick reference |
|---|---|
| US HS prerequisite | Complete the product title and required attributes before maintaining the US HS code. 来源：`../03_distilled/10_阿里国际站_产品发布SOP.md §八 美国 HS 编码维护前置`；`../03_distilled/data/ats_master.json §platform_ali_publish.us_hs_code_prerequisite` |
| Certificate association | Match the certificate model or type to the product before association; an unmatched certificate should remain unselected pending confirmation. 来源：`../03_distilled/18_定向征品发品实盘记录.md §三 规则 2 多证书勾选策略` |
| Service consistency | Recorded options include sample service requiring a freight template, and one-year extended warranty linked with remote service. Current category options need a live-page check. 来源：`../03_distilled/10_阿里国际站_产品发布SOP.md §九 服务与证书`；`../03_distilled/data/ats_master.json §platform_ali_publish.services_default` |
| Destination checks | Classification, duty, permit, marking and certificate acceptance require buyer-side Importer of Record verification. 来源：`21_export_documents_certificates_and_customs_kb.md §3–§6` |

**Q**: Does a trade-side HS reference settle the US classification?

**A**: No. It supports preparation after the title and required attributes are complete. The buyer as Importer of Record should confirm the destination classification and import requirements with local customs or a qualified broker. 来源：`21_export_documents_certificates_and_customs_kb.md §3–§4`；`../03_distilled/10_阿里国际站_产品发布SOP.md §八`

## 5. Duplicate listing and similar-product control

The platform reference defines duplicate listing as identical or similar product information, or identical or similar important attributes or descriptions such as brand, model, material and image information. Different specifications or models of one product are directed to one product with different SKUs in the source rule. 来源：`../03_distilled/语雀发品蒸馏/合规与规则变更/26_重复铺货_合规与工具迁移.md §二 重复铺货定义`

| Check | Quick reference |
|---|---|
| Pre-check tool | The recorded tool path is MA product management, Product Radar; the former product-diagnosis path was scheduled for removal. Verify the live path before use. 来源：`../03_distilled/语雀发品蒸馏/合规与规则变更/26_重复铺货_合规与工具迁移.md §二、§四` |
| Similarity scope | Compare title, brand, model, material, key specifications, description and image information before creating another link. 来源：`../03_distilled/语雀发品蒸馏/合规与规则变更/26_重复铺货_合规与工具迁移.md §二` |
| Cross-store dimension | The source states that products across stores under one company signature can be recognized as duplicate listings. Keep this as a platform rule; account ownership details are excluded. 来源：`../03_distilled/语雀发品蒸馏/合规与规则变更/26_重复铺货_合规与工具迁移.md §二 FAQ` |
| Subaccount dimension | The source states that similar products published by different subaccounts may also be judged duplicate. The current similarity threshold and exemptions are `【待核实】`. 来源：`../03_distilled/语雀发品蒸馏/合规与规则变更/26_重复铺货_合规与工具迁移.md §二 FAQ、§五 遗留未决问题` |
| Consequence reference | The source records search-result consolidation and possible product removal or deletion after a remediation window. Confirm the current notice before communicating an external consequence. 来源：`../03_distilled/语雀发品蒸馏/合规与规则变更/26_重复铺货_合规与工具迁移.md §二 影响` |

**Q**: Can multiple links be created for one product family?

**A**: First separate genuine product differences from a wording or image variation. Put supported variants into one product SKU structure and use Product Radar for a duplicate check. A current exemption boundary is `【待核实】`. 来源：`../03_distilled/语雀发品蒸馏/合规与规则变更/26_重复铺货_合规与工具迁移.md §二–§五`

## 6. Targeted sourcing and qualification checks

Targeted-sourcing topics carry topic-specific requirements such as destination, price ceiling, MOQ ceiling and delivery days. The live record treats those values as the topic gate, not as a general store-wide promise. 来源：`../03_distilled/18_定向征品发品实盘记录.md §一 定向征品主题清单、§二 逐品实盘数据`

| Check | Quick reference |
|---|---|
| Topic gate | Read the platform topic page and record its destination, price, MOQ and delivery requirements before drafting the listing. 来源：`../03_distilled/18_定向征品发品实盘记录.md §一、§二` |
| Category and attributes | Confirm the topic category and required attributes against the current publish page; a topic-specific field cannot be copied to another product without evidence. 来源：`../03_distilled/18_定向征品发品实盘记录.md §二 2.1–2.7`；`../03_distilled/10_阿里国际站_产品发布SOP.md §三` |
| Product qualification | Associate certificates only where the listed model or type is covered, and retain evidence for the selected product. 来源：`../03_distilled/18_定向征品发品实盘记录.md §三 规则 2` |
| Logistics qualification | Check the required destination coverage in the logistics template separately from country or region differential pricing. 来源：`../03_distilled/18_定向征品发品实盘记录.md §三 规则 3` |
| Unavailable evidence | If a topic gate, certificate scope, image or product parameter is not supported by the source record, mark it `【待核实】` before submission. 来源：`../03_distilled/18_定向征品发品实盘记录.md §来源图例、§五 遗留未决问题` |

**Q**: Does meeting a targeted-sourcing topic automatically prove product qualification?

**A**: No. Match the topic gate, category, required attributes, logistics coverage, image evidence and certificate scope separately. Unsupported fields remain `【待核实】`. 来源：`../03_distilled/18_定向征品发品实盘记录.md §一–§五`

## 7. Publishing workflow and review states

Before submission, review required attributes, image count and technical limits, specification count, price and delivery tiers, logistics data, HS prerequisites, service consistency and detail content. 来源：`../03_distilled/10_阿里国际站_产品发布SOP.md §十三 发布前检查清单`；`../03_distilled/data/ats_master.json §platform_ali_publish`

| Check | Quick reference |
|---|---|
| Review visibility | A newly submitted item is recorded as invisible to buyers during review; a previously published item shows the pre-edit version during review. Current synchronization timing is `【待核实】`. 来源：`../03_distilled/语雀发品蒸馏/FAQ与答疑/24_商品详情页_热门问题FAQ.md §二 审核中可见性` |
| Edit state | Each submission enters review again, and editing during review is recorded as unavailable. 来源：`../03_distilled/语雀发品蒸馏/FAQ与答疑/24_商品详情页_热门问题FAQ.md §二 编辑` |
| Detail FAQ | Keep each question and answer within the recorded character limits and keep the answer tied to verified product facts. 来源：`../03_distilled/10_阿里国际站_产品发布SOP.md §十 商品详情`；`../03_distilled/data/ats_master.json §platform_ali_publish.detail_limits` |
| Final action | Use preview, save and submit after the publishing agreement and product-type checks. 来源：`../03_distilled/10_阿里国际站_产品发布SOP.md §十一 提交` |

**Q**: What should be done when a product is returned?

**A**: Read the return reason and revise the indicated field before a new submission. If the reason or current interface does not match the recorded flow, use `【待核实】` and consult the live help entry. 来源：`../03_distilled/语雀发品蒸馏/FAQ与答疑/24_商品详情页_热门问题FAQ.md §二 退回后不改无法直接发、§四 时效与风险`

## 8. Disclaimers

- This is an internal quick reference, not a platform notice or a promise of ranking, traffic, approval, delivery, customs treatment or certificate acceptance. 来源：`../03_distilled/10_阿里国际站_产品发布SOP.md §十二 平台功能快照、§十三 发布前检查清单`
- Platform field labels, enumerations, review behavior, duplicate thresholds, tool paths and service availability can change; confirm the live backend and official help centre on the working day. 来源：`../03_distilled/10_阿里国际站_产品发布SOP.md §十二`；`../03_distilled/语雀发品蒸馏/FAQ与答疑/24_商品详情页_热门问题FAQ.md §四 时效与风险`；`../03_distilled/语雀发品蒸馏/合规与规则变更/26_重复铺货_合规与工具迁移.md §四–§五`
- Customs classification, certificates, destination requirements and logistics acceptance remain subject to written confirmation and buyer-side Importer of Record checks. 来源：`21_export_documents_certificates_and_customs_kb.md §3–§6`
- This module excludes personal contacts, supplier identities, customer identities and subaccount ownership data. 来源：`../扩展编写契约_20261103.md §2–§3`；`21_export_documents_certificates_and_customs_kb.md §3`

**Q**: What is the safe response when a platform rule is missing from the sources?

**A**: Mark the field `【待核实】`, check the live backend and official help centre, and avoid presenting a memory-based rule as a current platform fact. 来源：`../扩展编写契约_20261103.md §4 真值与反幻觉`；`../03_distilled/10_阿里国际站_产品发布SOP.md §十二`
