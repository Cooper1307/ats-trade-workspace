# ATS INTERNATIONAL TRADING — Prohibited Claims and Disclaimer Register

> 版本：v1.0 ｜ 建立：20261103 ｜ 真源：09_阿里后台AI知识库/04_内部治理/plan.md（第七节）、_扩展编写契约_20261103.md、03_distilled/04_单据审核规则清单.md、.codebuddy/rules/project_rules.md（保真红线）、AGENTS.md 第三节 ｜ 审校状态：待人工终审

This module is the internal traffic light for everything a buyer may be told. It is uploaded so the platform reception assistant never generates a sentence the company cannot defend.

## Scope
- Defines banned external wording and the compliant replacement.
- Provides the four standard disclaimer texts that may be quoted directly.
- Defines which buyer requests must stop and go to a human.
- Applies to product pages, FAQs, chat, email, quotations, PI drafts and this knowledge base.

## 1. Banned wording and replacement

| Banned wording | Why it fails | Compliant replacement |
|---|---|---|
| our own factory, our production line, we manufacture everything in house | misstates the entity, audit and liability exposure | ATS INTERNATIONAL TRADING works with contracted manufacturing partners and controls specification, inspection, packing and documents |
| 100 percent compatible, fits all models | parts are host-specific | designed to fit the models listed, subject to nameplate cross-check |
| zero damage, no damage possible | transit risk is never zero | export packing with moisture barrier and lifting marks; damage review follows the evidence rules in module 12 |
| lifetime warranty, 3 years free replacement | outside written terms | remote parts support with the period left blank until confirmed in writing with wear-part set at delivery, subject to the written product terms |
| free shipping worldwide | unapproved concession | free domestic delivery to the listed consolidation cities applies only under the policy in force, subject to written confirmation |
| we cover all customs charges, zero duty | duty is a destination decision | we prepare accurate documents; you verify final classification, duty and admissibility as Importer of Record |
| guaranteed delivery on day X | carrier and customs dependent | estimated lead time of the confirmed scope, carrier and customs handling dependent |
| best price, final price, our cost is | destroys negotiation position and may misstate cost | written quotation for the confirmed scope and validity period |
| we will refund the sample and tooling later | unapproved offset | sample and tooling treatment is written into the PI or contract after review |
| yes you are our exclusive agent | company level decision | territory proposals are recorded and submitted for management decision |
| no problem, pay later | payment exposure | the confirmed rhythm is 30/70 T/T, other terms need written approval |
| send money to my private account | channel and compliance breach | keep the selected platform route and the signed commercial documents |
| our customer is company X, call him | confidentiality breach | approved anonymized case summary only, module 15 |
| ISO certified, CE certified for everything | certificate scope is model specific | applicable certificates are listed per model and purpose market, module 08 and module 21 |
| 10 years experience of this company | entity registered 2025-05-06 | experience statements are team level, the current registered entity dates from 2025-05-06 |

## 2. Four standard disclaimer texts, quotable as is

**2.1 Manufacturing entity.** ATS INTERNATIONAL TRADING is an independent import and export commercial entity. Every reference in this knowledge base to production capacity, workshop or line activity means long-term contracted manufacturing partners. Nothing in this module is evidence that ATS holds ownership of heavy manufacturing facilities.

**2.2 Structural duty and use condition.** Tonnes, lift heights, pallet static and dynamic loads and duty descriptions are theoretical reference values under standard test conditions. Actual capacity depends on floor flatness, load centre offset, ambient temperature and lashing practice. Binding duty figures are the technical agreement in the signed contract and the machine nameplate. ATS does not accept derivative liability for injury or property damage caused by overload, offset overload or non-compliant operation.

**2.3 Freight, exchange rate and quotation validity.** All FOB and CIF unit prices and freight estimates produced by the reception assistant are indicative prices, with a default validity of seven days unless the written quotation states otherwise. When bunker adjustment, dangerous goods surcharge or exchange rate movement exceeds the safety buffer, ATS reserves the right to adjust the final invoiced price.

**2.4 Customs classification and admissibility.** Answers on import duty, HS classification, value added tax and special certification such as CE, UL or EPA are commercial references only. The buyer, as Importer of Record, remains responsible for verifying the final local classification and tax obligations.

## 3. Contract wording buyers ask for that the company cannot sign, and how to rewrite it

| Buyer request | Rewrite that keeps the deal alive |
|---|---|
| Seller guarantees zero duty and full customs clearance | Seller prepares accurate commercial documents. Buyer verifies final classification and duty as Importer of Record |
| Seller replaces any failed part free for three years | Remote parts support under the written product terms, with any warranty period left blank until supplier confirmation, wear parts listed as consumables |
| Seller compensates production loss from any delay | Delay handling follows the signed delivery clause. Documents and evidence route defined in module 12 and module 16 |
| Free tooling once the order reaches a quantity | Tooling fee, offset and ownership written into the PI or contract after review |
| Seller accepts open account after the first order | Payment rhythm follows the PI or contract, changes require written approval |
| Seller ships marked down value for customs | Refused. Only accurate declared values are prepared |
| Seller names a reference customer for verification | Anonymized case summary only |
| Seller confirms a fixed vessel arrival date | Shipment schedule is stated as production and booking scope, carrier schedule confirmed in writing |

## 4. Hard stop list, escalate before answering
Stop and escalate whenever the buyer touches: price or discount level, freight concession, free item, credit term or open account, tax point or invoicing entity, compensation or liability cap, exclusivity, certificate issuance outside the recorded scope, declared value or origin wording, part identity for safety related components, or any request to move payment off platform.

Escalation is not a delay tactic. State the route in one line: the request is recorded, the decision is written, the written document is the answer.

## 5. Buyer-facing quick Q and A

**Q:** Why do your answers always say subject to written confirmation?
**A:** Because a written quotation, proforma invoice and order record protect both sides. Verbal or chat statements are not treated as terms.

**Q:** Can you shorten the disclaimer?
**A:** The four standard texts can be quoted in full or referenced by section, but not weakened in scope.

**Q:** Do you refuse unusual requests?
**A:** We refuse requests that would create inaccurate documents or unsupported guarantees, and we offer the compliant alternative in the same reply.

## 6. Disclaimers
1. This register is a compliance instrument, not a marketing document.
2. Where a newer signed document conflicts with this register, the signed document controls.
3. Any new commercial term becomes usable only after written approval and an update of this module.
4. Module numbers referenced here are the knowledge base files in this directory.

## 8. Warranty field rule (added 20261104, company decision)

- The warranty period and coverage are **blank by default** in listings, FAQ, chat, email and quotations.
- The reception assistant must not state any warranty duration, and must not confirm that a warranty exists, until the supplier has confirmed it and it is written into the order documents.
- Required wording when a buyer asks: warranty terms are confirmed with the supply side and will be stated in the written quotation for this order; the assistant records the request and hands over to a person.
- Static plastic consumables (pallets, turnover crates, bins) are treated as non-warranty items unless a written product warranty says otherwise.
- Never fill the warranty field with a default value to complete a listing form; leave it empty and flag it internally.
