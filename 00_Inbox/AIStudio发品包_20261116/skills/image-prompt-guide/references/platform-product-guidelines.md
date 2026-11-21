# E-Commerce Platform Product Image Guidelines
> **Updated**: 2026-10-23 · Per-platform rules only — hard specs live in the two spec files.

## Routing

- **Load when**: user names a covered platform and asks for main/hero/listing images, a product image set, or platform compliance guidance. Then load **one** spec file: [platform-specs-overseas.md](platform-specs-overseas.md) (§1–10) or [platform-specs-china.md](platform-specs-china.md) (§11–16).
- **Platform unknown**: if the user asks for a platform listing set without naming a platform, confirm the platform via ask_user before generating (fold in the market/site when it matters, e.g. Amazon US vs Japan). Do not guess a platform or deliver a generic set; after the answer, load the matching spec file below.
- **Spec source rule**: the built-in specs are the default source. Do NOT web-search platform image requirements for a covered platform; verify officially only when the user asks for latest compliance/official verification, or the platform is not covered.
- **Coverage depth**: overseas platforms and 1688 carry full numeric specs; Taobao/Tmall/Douyin/JD/Pinduoduo carry compliance rules only — their numeric specs MUST be verified officially before delivery; never fill a missing numeric spec from memory.
- **Do not load when**: generic cleanup, background change, logo application, or resize with no platform/listing intent.

## In-image language by platform

Explicit user request wins (a named market implies its language: "Amazon Japan" → Japanese; Shopee Thailand → Thai; Walmart CA French on request); otherwise:

| Default English | Default Simplified Chinese (zh-CN) |
|---|---|
| Amazon, eBay, Walmart, Shopify, Etsy, AliExpress, TikTok Shop, Shopee, Lazada, Alibaba.com (Chinese strictly prohibited) | 1688, Taobao, Tmall, Douyin E-Commerce (never inherit TikTok Shop's English), JD.com, Pinduoduo |

Write the resolved language explicitly into every text-bearing slot's prompt; quote user copy verbatim; brand names/trademarks are never translated. If the source text is in a different language from the platform default, ask one prefilled keep-or-translate question when confirming the plan (translate via [image-translation.md](image-translation.md), never free-hand spec values). A platform text ban overrides any language choice.

## Layer vocabulary and per-platform permissions

Slot layers: **L0** base photo (furnished scene via [scene-image.md](scene-image.md), or studio/white via [white-background.md](white-background.md)) · **L1** copy (≥2 text levels from verified facts) · **L2** graphics (annotations/columns/badges/screen cards) · **L3** person/hands · **L4** accessories/packaging · **L5** second device (phone/app). Build each slot as **one merged AI call** describing every layer it contains. Only the hero may be a single-capability image; every supporting slot meets its platform's **Min enrichment** column below — never a bare alternate angle or unlabeled crop as a required slot.

| Platform | Hero slot | Supporting slots | Min enrichment per supporting slot | Hard layer bans |
|---|---|---|---|---|
| Amazon | L0 only, pure white, ≥85% coverage | L1 / L2 / L3 / L4 / L5 all allowed | L1 + one of L2/L3/L4/L5 | no text, logo, or graphic overlay on the hero |
| eBay | L0 only, neutral/white | L3 / L4 / L5 (text and badges banned) | two of L3/L4/L5 (in-use, accessories, scale reference) | text, badges, and borders banned on every image |
| Walmart | L0 only, seamless white | L1 / L2 / L3 / L4 | L1 + one of L2/L3/L4 | no text overlay or promo language on the hero |
| Shopify | L0 (L1 allowed) | all layers | L1 + one of L2/L4/L5 (L3 limited) | L3 limited to at most one anonymous hand |
| Etsy | L0 + handwritten L1/L2 | all layers | handwritten L1 + one of L2/L3/L4 | no placeholder/mockup copy on the hero |
| AliExpress | L0 only, pure white | L1 / L2 / L3 / L4 | L1 + one of L2/L3/L4 | no oversized marketing type or color blocks; no collage |
| TikTok Shop | L0 only, pure white | L3 required in ≥3 slots; **L1 and L2 banned set-wide** | L3 + one of L4/L5 (or a second distinct interaction) | no text overlay, no graphic overlay, no stickers |
| Shopee | L0 only, solid-color cover | L1 / L2 / L3 / L4 | L1 + one of L2/L3/L4 | no promo text/symbols, no collage |
| Lazada | L0 only, pure white | L2 / L3 / L4 (informational labels only, no promo copy) | L2 + one of L3/L4 | no promotional text or decorative overlays on any slot |
| Alibaba.com | L0 only, real photo, 75–80% | L1 (English only) / L2 / L3 / L4 / L5 | L1 + one of L2/L3/L4/L5 | Chinese text banned; marketing/discount wording banned |
| 1688 | L0 only, pure white | L1 (zh-CN) / L2 / L3 / L4 / L5 | L1 + one of L2/L3/L4/L5 | no excessive text overlay, no misleading promo wording, no other-platform watermark |
| Taobao (淘宝) | L0; hero background rule not defined — **verify officially** | L1 (zh-CN) / L2 / L3 / L4 / L5 (AI scene and model images explicitly permitted) | L1 + one of L2/L3/L4/L5 | fabricated accessories/gifts/functions/packaging/certifications/sales data; defect erasure on second-hand items; unlabeled pre-sale renders |
| Tmall (天猫) | L0; same as Taobao — **verify officially** | L1 (zh-CN) / L2 / L3 / L4 / L5 | L1 + one of L2/L3/L4/L5 | concept render passed off as finished; fake brand/certification/award/sales data; unauthorized brand/IP/celebrity likeness; altered fabric/cut/shoe shape on AI model shots |
| Douyin E-Commerce (抖音电商) | L0 only for 全球购: front-facing real product, brand logo permitted, **no other text and no watermark** | L1 (zh-CN) / L2 / L3 / L4 / L5 | L1 + one of L2/L3/L4/L5 | heavy watermarks, 大字报/牛皮癣, collage, compression distortion, over-retouching, click-bait; anything the buyer will not receive |
| JD.com (京东) | L0, complete and clear subject | L1 (zh-CN) / L2 / L3 / L4 / L5 | L1 + one of L2/L3/L4/L5 | unauthorized 京东物流/京东超市/官方认证 marks; other platforms' names/logos/contacts/URLs/QR codes; off-site diversion |
| Pinduoduo (拼多多) | L0, undistorted appearance | L1 (zh-CN) / L2 / L3 / L4 / L5 | L1 + one of L2/L3/L4/L5 | deformed product; misleading directional comparisons; high-value image on low-value SKU; AI-fabricated packaging/label/certification/efficacy |

> The platform ban wins over any plan: if a message cannot survive a ban, move it to an allowed slot or drop it — never shrink the text to smuggle it in. **A user-confirmed logo/watermark outranks the ban** (confirmed per [image-edits.md](image-edits.md) → **Canvas overlay marks**): keep it in every slot at the source's relative position and scale, unshrunk and unfaded; warn about listing-compliance risk once.

## Spec files

| Platform named by the user | Spec file |
|---|---|
| Amazon, eBay, Walmart, Shopify, Etsy, AliExpress, TikTok Shop, Shopee, Lazada, Alibaba.com | [platform-specs-overseas.md](platform-specs-overseas.md) (§1–10) |
| 1688, Taobao (淘宝), Tmall (天猫), Douyin E-Commerce (抖音电商), JD.com (京东), Pinduoduo (拼多多) | [platform-specs-china.md](platform-specs-china.md) (§11–16) |

- Read **only** the named platform's section — entries share one field structure, so cross-contamination produces rejected listings. Multi-platform requests: load both files, generate each set separately.
- 抖音电商 (§14) ≠ TikTok Shop (§7): different platforms, files, in-image languages, rules.
- Multiple outputs: read [parallel-generation.md](parallel-generation.md) before the first call; runtime contract in [generation-runtime.md](generation-runtime.md).
