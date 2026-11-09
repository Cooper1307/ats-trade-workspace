# ATS INTERNATIONAL TRADING — Buyer Segmentation and Risk Grading

> Version: v1.0 | Established: 20261103 | Sources: 09_阿里后台AI知识库/04_内部治理/_扩展编写契约_20261103.md; 03_distilled/02_客户档案.md; 03_distilled/20_破零开单作战方案.md; 03_distilled/14_阿里国际站_定价方法论.md; 03_distilled/21_供应链与货代资源SOP.md; 03_distilled/data/ats_master.json (company.business_lines, knowledge, platform_ali_publish.region_pricing_note) | Review status: pending final human review

This module describes a repeatable way to classify a buyer and route a case for review. It does not publish a country price, a customer identity, a supplier identity or a hidden commercial threshold. ATS INTERNATIONAL TRADING is an export trading entity that works with contracted manufacturing partners. Classification is a working risk signal, not a statement about a person, company or country.

## Scope
- Classify the counterpart by operating role before discussing product fit, documents, freight or payment.
- Read several observable signals together: email domain, question depth, quantity and delivery language, and payment wording.
- Grade payment, logistics, after-sales, compliance, document and currency or tax exposure.
- Record evidence, choose a bounded action, and escalate when a condition needs written approval.

## 1. Buyer types and operating signals

| Buyer type | Useful signals | Working response |
|---|---|---|
| End-user factory | Mentions a site, process, interface, duty cycle or maintenance team. Questions connect the item to actual use. | Verify application, nameplate data, unloading and acceptance details before a quotation. |
| Trading company | Requests several product families, neutral packing, resale data or a broad catalogue. May ask for a reply that can be forwarded. | Confirm resale purpose, product scope and document route. Keep the entity role clear. |
| Engineering general contractor | Provides a project schedule, tender sheet, site conditions or a package list. Questions focus on integration and handover. | Separate technical assumptions from commercial terms. Route schedule, liability and certification questions for review. |
| Distributor | Asks about repeat supply, territory, stock presentation or channel support. May avoid a final end-user at first contact. | Ask for target application and channel scope. Record any exclusivity or territory request for management review. |
| Individual DIY buyer | Gives a small quantity, personal use context and short practical questions. Technical data may be incomplete. | Use a simple checklist. Confirm safe use, access, unloading and product suitability before discussing an order. |
| Public institution | Uses a tender, procurement office, budget year or formal bid language. May require specific declarations. | Confirm procurement rules and document authority. Escalate certificates, origin wording, tax treatment and payment conditions. |
| Medical institution | Mentions a hospital, clinic, laboratory or patient-facing use. Questions may concern traceability and service continuity. | Treat the use context as sensitive. Verify intended use and applicable documentation. Do not infer medical approval from a product description. |

**Q:** Can a trading company be treated as an end user because it asks technical questions?

**A:** No classification rests on several signals. Ask whether the buyer will use, resell or integrate the item, then record the answer as To be confirmed until supported by written information.

**Q:** Does a small first order indicate high risk?

**A:** Quantity is one signal. Combine it with application detail, delivery clarity, document requests and payment wording. A small order can still require a controlled review path.

## 2. Evidence and identification signals

| Signal | Lower-risk reading | Caution reading | Required record |
|---|---|---|---|
| Email domain | A business domain that matches the stated entity and website. | Free mailbox, unrelated domain or a domain that changes during the discussion. | Domain, stated entity and verification source; omit personal address in shared notes. |
| Question depth | Specific model, interface, load, duty, packing or document questions. | Repeated requests for a lowest price without product or destination detail. | Exact buyer question and the missing field. |
| Quantity and delivery | Quantity, destination, delivery window and unloading plan are stated consistently. | Quantity changes sharply, delivery is urgent without a route, or the buyer avoids a receiving plan. | Latest written scope and each unresolved assumption. |
| Payment wording | Buyer accepts the confirmed 30/70 T/T rhythm subject to PI or contract. | Requests open account, production before deposit, personal collection route or an unapproved split. | Requested term, stated reason and escalation status. |
| Document wording | Buyer asks for a normal commercial set and accepts field review. | Requests altered origin, reduced value, backdated paper, a blank field or a document outside the recorded scope. | Requested document, exact field, lawful alternative and reviewer. |

**Q:** Is a business email proof of legitimacy?

**A:** It is one verification signal, not a conclusion. Compare the domain, entity details, product need, delivery plan and payment route. Keep the result as a risk note.

**Q:** What should be done when the buyer provides inconsistent company information?

**A:** Pause the affected document or quotation, list the conflicting fields and request written clarification. Do not fill a missing field from memory.

## 3. Risk dimensions

| Dimension | Review questions | Control action |
|---|---|---|
| Payment exposure | Is the requested method supported? Is the payer, contracting entity and trigger clear? | Keep the confirmed rhythm in the written scope. Report any credit or altered trigger before reply. |
| Logistics exposure | Is the item heavy, oversized, battery related or dependent on special handling? Is the receiving point workable? | Obtain packing data and route information. Compare more than one logistics assumption when the quote depends on it. |
| After-sales dispute exposure | Is the use duty clear? Are wear parts, installation, acceptance and evidence rules understood? | Separate remote parts support from a wider warranty promise. Request photos, serial or nameplate evidence through the approved route. |
| Compliance and false-document exposure | Does the request touch origin, declared value, HS classification, tax, certification or a signature? | Stop the affected wording. Offer an accurate document route and escalate the decision. |
| Currency and tax exposure | Is the currency, rate date, Incoterm, destination charge and importer role clear? | Record the system time for any rate check. The buyer as Importer of Record verifies final local classification and taxes. |

**Q:** When does a freight question become a logistics risk?

**A:** It becomes a review item when the route, charge basis, destination handling or receiving capability is unclear. Heavy or special-handling goods need evidence before a commercial conclusion.

**Q:** Can a requested certificate be treated as a routine document?

**A:** First identify the model, market, purpose and issuer authority. If the source does not support the certificate, record To be confirmed and escalate.

## 4. Risk levels, actions and upgrade conditions

| Level | Working meaning | Action | Upgrade condition |
|---|---|---|---|
| L1 monitored | Identity, use, scope and payment route are reasonably described. No unresolved high-impact request is present. | Continue structured questions. Use a written quotation or PI for commercial terms. | Any contradiction, unusual document request, credit request or route change moves the case upward. |
| L2 review | One material field is missing or inconsistent, such as nameplate, destination, receiving plan or payer. | Do not finalize the affected field. Mark To be confirmed and obtain written clarification. | The buyer avoids clarification, changes key facts or adds a concession request. |
| L3 controlled escalation | Payment, logistics, after-sales, compliance or tax exposure could create material loss or dispute. | Pause the affected commitment. Send the case to the responsible reviewer with evidence and a proposed lawful alternative. | Reviewer approval and written scope can return the case to monitored handling. |
| L4 stop and protect | The request involves false documents, off-platform private payment, concealed identity, unsupported certification or a serious safety concern. | Decline the affected request, preserve the record and route the case to management or compliance review. | Re-entry requires a new written scope and reviewer decision. |

**Q:** Does L3 mean that the buyer is dishonest?

**A:** No. It means the case needs controlled review because exposure or evidence is not clear. Describe the signal, not a character judgment.

**Q:** When may an L2 case proceed?

**A:** Proceed with questions and a provisional, clearly marked scope. The affected commercial or technical field remains subject to written confirmation.

## 5. Escalation checklist

Escalate when the buyer asks for credit, open account, a changed deposit trigger, a private payment route, a freight concession, a free item, compensation, exclusivity, a modified declared value, a false origin statement, a certificate beyond the recorded scope, or a safety-related part without identity evidence. Escalate also when the buyer changes the payer, destination, product duty or delivery window after a quotation. Attach the latest written request, the unresolved field, the source module, the proposed response and the person responsible for approval. Use system time for the record. Do not infer a date from chat order or local assumptions.

**Q:** What is the shortest escalation note?

**A:** State the signal, the missing evidence, the exposure, the proposed lawful reply and the required reviewer. Keep names and contact details out of shared knowledge records.

**Q:** What if the buyer presses for an immediate answer?

**A:** Acknowledge the request, state that the affected point is under written review, and avoid turning speed into an unsupported commitment.

## 6. Conclusions not for external use

| Internal conclusion to avoid | Safer record |
|---|---|
| The buyer is a scammer. | The case has unresolved identity or payment signals at the recorded level. |
| This country is high risk. | This transaction shows the listed payment, logistics or document signals. |
| The buyer will cause a claim. | The use, acceptance or evidence path is not yet clear. |
| The buyer is not a real factory. | The operating role is not verified; request business and application evidence. |
| The order is safe to accept. | The current scope has passed the stated review points; written confirmation still controls. |

**Q:** May an external reply mention a risk grade?

**A:** Do not expose an internal label. Ask for the missing business, technical or document information in neutral language.

**Q:** May a salesperson copy a private case into a training note?

**A:** Use a deidentified pattern only. Remove names, companies, contact details, account identifiers, amounts, invoice numbers and supplier references.

## Disclaimers

1. This module provides an evidence-led routing method. It does not determine a buyer identity, creditworthiness or legal status.
2. A risk level can change when written evidence changes. The latest approved commercial document controls the transaction.
3. Prices, taxes, freight, certification, delivery and remedies require product-level and route-level confirmation. This module contains no country-specific price.
4. The buyer acts as Importer of Record for checking final local classification, duties, taxes and admissibility.
5. ATS INTERNATIONAL TRADING works with contracted manufacturing partners. Manufacturing, stock, preparation and support remain subject to product review and written confirmation.
