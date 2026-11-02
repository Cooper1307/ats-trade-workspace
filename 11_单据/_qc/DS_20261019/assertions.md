# D&S 双单证断言报告（gen_ds_drivewheel_docs.verify_documents）

- 报价单：`ATS_Formal_Quote_Drive_Wheel_DS.pdf`
- 形式发票：`ATS_PI_20261019_DS01.pdf`
- 版本：v1.1 (Final Commercial Binding) -- DAP 到门双轨结算
- 结论：既有 21 项 零回退（21/21）；FM04 版式扩展 21 项 全过；v1.1 结算架构 19 项 全过

## 既有 21 项（零回退基线）

| # | 范围 | 断言 | 结果 |
|---|---|---|---|
| L01 | P | PI line 1 total = $285.00 | PASS |
| L02 | P | PI line 2 total = 8 x $42.65 = $341.20 | PASS |
| L03 | P | PI total amount = $921.00 (DAP door-delivery total) | PASS |
| L04 | B | trade term locked: DAP High Ridge, MO 63049, USA (Incoterms 2020) | PASS |
| L05 | B | no FCA anywhere | PASS |
| L06 | B | validity aligned: 15 calendar days (expires 03 Nov 2026) | PASS |
| L07 | B | letterhead: ATS INTERNATIONAL TRADING | PASS |
| L08 | B | English-only header (no Chinese legal name) | PASS |
| L09 | B | no 'CO., LTD.' suffix | PASS |
| L10 | B | tooling fee $285.00 shown | PASS |
| L11 | B | prototype unit price $42.65 shown | PASS |
| L12 | Q | production tier price $34.85 shown | PASS |
| L13 | B | freight-basis package total $626.20 shown | PASS |
| L14 | P | SAY uppercase total on PI | PASS |
| L15 | P | no SWIFT code on PI (Trade Assurance channel) | PASS |
| L16 | B | signatory pair: ATS = Shujun Tan (Max Tan) -- CEO / Buyer = Jerry Canfield (no title) | PASS |
| L17 | B | signatory: Shujun Tan (Max Tan) -- CEO, text rule | PASS |
| L18 | P | ASTM D429 polyester note present and placed after SAY | PASS |
| L19 | P | bank trio present (beneficiary / account / bank) | PASS |
| L20 | B | buyer block intact (Jerry Canfield / verified email / D&S / High Ridge, no title) | PASS |
| L21 | P | PI carries logo + Max e-signature raster (user consented 2026-10-19) | PASS |

## FM04 版式扩展 21 项

| # | 范围 | 断言 | 结果 |
|---|---|---|---|
| E01 | B | clean pagination: <=2 pages, no block straddling the boundary, signature band intact | PASS |
| E02 | B | no content overflow past the bottom margin | PASS |
| E03 | B | header carries the ATS logo raster | PASS |
| E04 | B | header meta block sits in the right-hand column | PASS |
| E05 | B | FX base line locked: FX Base: 1 USD = 6.7208 CNY / CFETS central parity, 19 Oct 2026 09:15, chinamoney.com.cn | PASS |
| E06 | B | disclaimer zone with 5 headed clauses (incl. IP) | PASS |
| E07 | B | legal footer present | PASS |
| E08 | B | two-column conditions band with centre hairline | PASS |
| E09 | P | PI total bar (TOTAL INVOICE AMOUNT row) present | PASS |
| E10 | B | brand navy #132442 in vector fills | PASS |
| E11 | B | exchange-rate clause carries the +/- 2.0% band | PASS |
| E12 | B | header band tint #F7F9FC present | PASS |
| E13 | B | signature band uses a text rule line | PASS |
| E14 | Q | quote conditions band carries the tooling line | PASS |
| E15 | B | signature rules left/right sit on the same baseline | PASS |
| E16 | B | lead time total: 16-18 working days (approx. 22-25 calendar days) | PASS |
| E17 | B | lead time breakdown present (tooling + CNC core 10-12 wd; PU/post-cure/OD 5-6 wd) | PASS |
| E18 | B | no stale prototype lead time (13 working days / 17-21 / 15-18 calendar days) | PASS |
| E19 | B | document version v1.2 (Final Commercial Binding) | PASS |
| E20 | B | origin reads 'Wuhan / Shanghai, China' (no bare '(Wuhan)' suffix) | PASS |
| E21 | B | package spec: 1 reinforced master carton, 45 x 35 x 30 cm, approx. 17.0 kg (37.5 lbs) | PASS |

## v1.1 结算架构（DAP 到门 + Collect 扣除） 19 项

| # | 范围 | 断言 | 结果 |
|---|---|---|---|
| F01 | P | PI line 3 door-to-door air courier $294.80 present | PASS |
| F02 | P | PI DAP total $921.00 = $285.00 + $341.20 + $294.80 | PASS |
| F03 | P | SAY reads NINE HUNDRED TWENTY-ONE AND 00/100 | PASS |
| F04 | P | freight-collect credit block present with adjusted net total $626.20 | PASS |
| F05 | B | DAP primary term on both docs; FOB string only inside the collect-credit context | PASS |
| F06 | B | freight-dispute clause: prepaid $294.80 locked on carrier fuel index / weight | PASS |
| F07 | B | US import duty exclusion incl. Section 301 carve-out | PASS |
| F08 | P | MTR for 316/316L core + ASTM A967 passivation certificate committed | PASS |
| F09 | B | tooling refund threshold 500 pcs preserved verbatim on both docs | PASS |
| F10 | B | express air transit approx. 5-8 days disclosed (forwarder-confirmed) | PASS |
| F11 | B | IP clause: tooling dedicated to D&S, no third-party manufacture | PASS |
| F12 | B | customs clause corrected: amount exceeds USD 800 de minimis -> formal entry | PASS |
| F13 | B | no stale 'falls under Section 321 ... duty-free threshold' wording | PASS |
| F14 | Q | tier 2 is indicative-only and carries both price points 36.98 / 34.85 | PASS |
| F15 | Q | 300-pcs tooling credit line: $100 of the $285.00 refunded at 300 pcs | PASS |
| F16 | P | PI carries NO production tier pricing (34.85 must not appear on the PI) | PASS |
| F17 | Q | quote fits one page | PASS |
| F18 | B | total avoids 911.xx (US emergency number) -- freight 285 was rejected for this | PASS |
| F19 | B | freight amount in prose matches the itemised line (single source of truth) | PASS |
