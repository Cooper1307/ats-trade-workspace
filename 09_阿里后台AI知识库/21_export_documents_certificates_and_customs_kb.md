# Export Documents, Certificates and Customs Guide

> Version: v1.0 | Established: 20261103 | Sources: `03_distilled/04_单据审核规则清单.md`; `.codebuddy/rules/trade-doc_rules.md`; `03_distilled/data/ats_master.json`; `03_distilled/13_CBD15C_上架填写清单.md`; `03_distilled/17_半电动堆高车BDD_上架填写清单.md`; EU and WTO public guidance | Review status: pending human final review
> Entity: ATS INTERNATIONAL TRADING | Alibaba.com store ats202505 | Website: atstrading.cn

## Scope

- Explain common export documents and their practical purpose.
- Apply one-source consistency checks across names, quantities, values, marks and HS data.
- Separate information supplied by the trade party from destination-country checks.
- Set cautious language for classification, certificates, amendments and CE scope.

## 1. Document set and purpose

The document set is assembled according to the transaction, Incoterm, cargo, route and buyer requirement.

- **PI, Proforma Invoice:** confirms the commercial proposal, product identity, configuration, quantity, price placeholders, payment terms placeholder, validity placeholder and agreed shipping basis before production or dispatch. It is not a customs ruling.
- **CI, Commercial Invoice:** states the transaction value, seller and buyer, product description, quantity with unit, unit value, total value, currency, Incoterm and other required declaration data. A T/T collection invoice may require bank fields under the internal document rules, but sensitive bank data is not reproduced in this public knowledge module.
- **PL, Packing List:** identifies packages, marks, package count, contents, net and gross weight, dimensions and loading references. Measured values must replace placeholders before release.
- **B/L, Bill of Lading:** proves receipt or shipment under the carrier contract and identifies shipper, consignee, notify party, vessel or voyage and cargo references. Amendment risk is higher after carrier submission.
- **CO, Certificate of Origin:** supports origin information where the destination or buyer requires it. The issuing route and required evidence must be confirmed for the shipment.
- **Form E and Form F:** preferential or regional origin-document routes may be available under a relevant arrangement or destination rule. Whether a specific product qualifies, which form is accepted and what proof is needed are To be confirmed.
- **Insurance policy or certificate:** evidences cargo insurance where insurance is purchased or required by the term. Scope, exclusions, insured value, claim procedure and beneficiary must be checked in the actual policy.
- **Inspection or test report:** records the selected model, test method, date, result and inspecting party. It is not automatically a CE certificate or customs classification ruling.

**Q:** Which document should be prepared first?

**A:** Start with the approved order and PI, then align CI, PL, transport instructions and any origin, insurance or inspection documents. The release sequence is subject to the transaction.

**Q:** Is a CO the same as a preferential certificate?

**A:** Not necessarily. A general CO and a preferential form have different purposes and eligibility rules. Confirm the destination arrangement and issuing route.

## 2. Field consistency rule

The core identity fields must be copied from one approved source and reconciled before release. Product name, model, configuration, quantity, unit, value, currency, package marks, origin statement and HS code must be consistent across the PI, CI, PL, B/L instruction, CO request, insurance document and inspection report where those fields appear.

Quantity must include a unit such as [quantity] PCS or [quantity] Sets. Product codes must align with the buyer PO and description. If Freight and Insurance is separately listed, the CI must include the applicable CIF destination or CIP destination wording. Use Freight and Insurance consistently, not a mixture of noun and verb forms.

Document review should follow the blocking sequence from the source rules: calculate quantity times unit value, check unit, seller signature or stamp position, required payment fields for an authorized collection invoice, product identity and Incoterm, then spelling, address, international dialing code where a phone is actually required, version and PDF-to-source match. The public knowledge base does not display private bank or personal contact details.

**Q:** What must match word for word?

**A:** At minimum, the approved product name or model reference, quantity and unit, amount and currency, shipping mark or package reference and the declared HS code must match where used. Any permitted variation must be documented and approved.

**Q:** Can an invoice use a short product name?

**A:** Only if the short name remains logically consistent with the PO, product description and packing list. When in doubt, retain the approved full description or mark the field To be confirmed.

## 3. Trade-party information versus buyer checks

ATS can provide the seller-side commercial data, approved product description, packing record, available origin evidence, transport instructions and documents that are within the agreed service scope. ATS can coordinate with contracted manufacturing partners for product records, but supplier identity and private sourcing details are not public document content.

The buyer, as Importer of Record, must verify destination customs requirements, final classification, tariff treatment, import permit, product safety rules, language or marking requirements, local taxes, broker instructions, importer registration and whether a certificate is accepted. The buyer should also confirm whether Form E, Form F, a general CO, insurance evidence or an inspection report is required.

**Q:** Who confirms the final destination HS classification?

**A:** The buyer as Importer of Record should verify the local final classification with the destination customs authority or qualified broker. Any trade-side code is a reference pending that decision.

**Q:** Can ATS confirm that a certificate will reduce duty?

**A:** No blanket duty result is stated. Eligibility, document acceptance and tariff treatment depend on the destination rule, product origin and customs decision.

## 4. HS classification response

HS headings and examples in internal product materials are reference points only. Machinery classification can depend on propulsion, lifting or handling function, configuration, material and destination tariff detail. For example, source materials discuss heading 8427 categories for electric or non-self-propelled works trucks and 3923.90 as a possible reference category for plastic articles for conveyance or packing. These examples are not a classification commitment.

The standard customer response is: The HS code is a reference based on the described model and configuration. The buyer as Importer of Record must verify the destination country classification, duty and import requirements with local customs or a qualified broker. Final classification is subject to the destination customs authority’s ruling.

Do not quote a destination tariff rate from memory. Do not use a US extension, EU CN extension or another country’s tariff suffix as if it were a universal HS code. Record the product composition, function, propulsion, capacity, dimensions and other declaration parameters that the broker requests.

**Q:** Is 8427.10 or 8427.90 always correct for a warehouse truck?

**A:** No. The suitable subheading depends on the exact equipment and destination tariff. The buyer as Importer of Record must obtain the final ruling.

**Q:** Can ATS guarantee no customs inspection?

**A:** No. Customs selection, valuation, classification and inspection remain decisions of the destination authorities.

## 5. Origin, Form E and Form F

Origin is determined under the applicable non-preferential or preferential rule, not simply by the seller’s location. The WTO explains that governments apply different origin criteria and that preferential arrangements have their own rules. A general CO may support an origin statement; a preferential form requires the relevant arrangement, origin qualification and issuing process.

Form E and Form F must not be presented as interchangeable. Confirm destination, agreement, eligible product, direct-consignment or other route conditions, documentary evidence, issuer and required wording before preparation. If the facts or issuing rule are unavailable, use To be confirmed. The same origin wording must be aligned with the invoice, packing list and customs declaration.

## 6. CE and product-category boundary

CE marking is a legal conformity route for products covered by applicable EU harmonisation legislation. The European Commission states that not all products require CE marking and that it is forbidden to affix CE marking to products outside the applicable scope. A mechanical powered product may require a model-specific conformity assessment depending on design, electrical system, intended use and current legislation. Do not treat a test report, nameplate or trade document as a CE certificate.

Non-motorized static plastic products such as a plastic pallet, rack or display stand are not treated as machinery merely because they are sold for industrial use. Their CE applicability is product- and legislation-specific and may be To be confirmed. Material, food-contact, fire, chemical, packaging, consumer-product or destination rules may still apply. Do not place a CE mark on a non-covered product and do not promise that every machine or static plastic article has CE.

**Q:** Does every mechanical product need CE?

**A:** No. First identify the product, intended use and applicable EU legislation. The selected model’s conformity route and evidence require confirmation.

**Q:** Can a plastic pallet use a machine CE certificate?

**A:** No. A certificate for one product category cannot be transferred to another. The static plastic product and the machine require separate scope review.

## 7. Amendments and cost risk

After an invoice, packing list, origin request or B/L instruction is submitted, a change can require reissue, carrier amendment, broker work, customs correction, reprinting, inspection or storage coordination. Fees and responsibility depend on timing, document type, carrier and destination. Do not promise free amendments. Before requesting a change, list the exact field, reason, affected documents, submission status, deadline and potential charge, then obtain written confirmation.

## Disclaimers

This module is an operational knowledge aid, not legal, customs, tax, insurance or conformity advice. The buyer as Importer of Record must verify local final classification, duty, origin preference, permits and product requirements. HS codes, Form E, Form F, CE scope, insurance coverage, amendment charges and document acceptance are subject to written confirmation and authority decisions. Never publish private bank data, personal contacts, tax identifiers, supplier identities or internal cost data in this knowledge base.

## Verification record

- europa.eu, CE marking page, accessed 2026-11-03. It states not all products require CE marking and the mark is compulsory only within relevant EU legislation scope.
- wto.org, Technical Information on Rules of Origin, accessed 2026-11-03. It explains that origin criteria vary by government and preferential arrangements have their own rules.
- ccpit.org, official site linking to its Certificate of Origin service, accessed 2026-11-03. The specific form and issuance eligibility remain To be confirmed for each shipment.
- Local sources: `03_distilled/04_单据审核规则清单.md`, `.codebuddy/rules/trade-doc_rules.md`, `03_distilled/data/ats_master.json`, `03_distilled/13_CBD15C_上架填写清单.md`, `03_distilled/17_半电动堆高车BDD_上架填写清单.md`, accessed 2026-11-03.
