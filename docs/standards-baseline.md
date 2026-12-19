# Standards baseline

This document lists the laws, standards and frameworks that the [project plan](project-plan.md) is checked against, for the first target markets: the **United Kingdom and the European Union**. It records what each source requires or recommends for Vora AIP, how far the source was checked, and the gaps it exposes in the plan. It is not legal advice; the legal questions marked below need review by a qualified adviser before the phases that depend on them.

The gaps below were approved on 2026-11-30 and added to the plan. The rest of this document is the evidence behind them and is updated as sources are read in full.

## How sources were checked

The "Check" column uses the status terms defined in the [references](references.md): Read, Partly read, Summary checked, and To read before a named phase or gate. The exact clause of a source is read before a design relies on it. Where only secondary sources were found, such as law firms or the specialist press, the official text is read before anything relies on them.

Vora AIP aligns with the ISO and IEC standards below by using freely available information, such as the official catalogue entries and public guidance, together with the free NIST, OWASP and NCSC documents. No standard has to be bought for this. The clauses were not read, so no requirement or design rests on the exact text of a clause. Alignment is the project's own design target, not a claim of certified or audited conformity. Payment arises only if certification or an audit is chosen, which is a separate decision.

## Regulation

### EU Artificial Intelligence Act

Regulation (EU) 2024/1689, as amended by the Digital Omnibus on AI.

| Point | What it means for Vora AIP | Check |
|---|---|---|
| Article 50(1): people must be told they are interacting with an AI system, at the latest at the first interaction, unless it is obvious | The assistant must say clearly that it is an AI system, in the full product and in the demo. Article 50(5) sets the timing (at the latest at the first interaction) and requires the information to be clear and accessible. Applies from 2 August 2026. | Summary checked 2026-11-30 (Commission FAQ and AI Act Service Desk). Articles 50(1) and 50(5), with the guidelines on them: to read before Phase 5 |
| Article 50(2): providers of AI systems that generate synthetic text mark the output in a machine-readable format so that it can be detected as AI-generated, with exceptions | Whether this applies to the assistant's answers, and how it is met, is assessed before the first EU release (BR14). The Commission published guidelines on the Article 50 obligations on 20 July 2026, and its guidance page was updated on 25 November 2026 (neither date is confirmed yet); the version relied on is recorded when the assessment is done. | Summary checked 2026-11-30 (Commission FAQ). Guidelines and exceptions: to read before the first EU assistant release |
| Annex III point 3: AI systems intended for specified uses in education are high-risk, among them systems intended to evaluate learning outcomes, including when the outcomes are used to steer a person's learning (point 3(b)) | Education use alone does not make a system high-risk; the intended use has to match an Annex III use. The Phase 8 at-risk model scores students to direct support and may fall under point 3(b). The assistant's intended uses are screened too (D27). | Summary checked 2026-11-30 (AI Act Service Desk); applicability to Vora AIP is a legal question. Article 5 and the Annex III text: to read before the first EU assistant release (the D27 screen) |
| Article 6(3): once a system falls under an Annex III use, it can escape the high-risk class in narrow cases, but never when it profiles natural persons; a provider relying on the exception documents its assessment first (Article 6(4)) | A model that predicts which students are at risk profiles them, so the exception is very likely unavailable. The Commission's Annex III guidelines were still in draft in mid-2026. | Summary checked 2026-11-30 (AI Act Service Desk, Article 6). Guidelines: to read before the D27 screen, and the final version before the Phase 8 legal assessment |
| High-risk obligations (risk management, data governance, technical documentation, logging, transparency to deployers, human oversight, accuracy and robustness, quality management, conformity assessment, registration) | If the at-risk model is high-risk, Phase 8 must meet these before it is offered in the EU, and the duties are split between the platform operator as provider and each institution as deployer (D27). | Articles 22, 25 to 27, 49, 72 and 73: to read before Phase 8 (the legal assessment, D27) |
| Digital Omnibus on AI, Regulation (EU) 2026/1744, in force 27 July 2026: amended Article 113(c) applies Chapter III Sections 1 to 3 to Annex III systems from 2 December 2027 (Article 6(5) excepted), and to Annex I systems from 2 August 2028 | Gives time before Phase 8, but not a reason to design without the requirements. | Summary checked 2026-11-30 (EUR-Lex: in force). Dates and provisions: to read before the first EU assistant release |
| Article 4 (as amended by Regulation (EU) 2026/1744): providers and deployers take context-appropriate measures to support the AI literacy of staff and others operating AI systems on their behalf; no specific level is guaranteed | A duty, not an option: proportionate measures, with the split between the platform operator and each institution recorded (BR21). | To read before the first assistant release (amended text and the Commission's AI literacy FAQ) |

The general-purpose model obligations fall on the model provider, not on Vora AIP.

### UK and EU data protection

| Point | What it means for Vora AIP | Check |
|---|---|---|
| UK GDPR and EU GDPR: roles depend on who decides the purposes and means of each processing activity. For institutional records a university is normally the controller and the platform operator its processor (Article 28: documented instructions, authorization of sub-processors, equivalent terms passed down, assistance, return or deletion, audits). For the public demo, the platform operator is the controller | Processor terms and a processing and transfer map for each institution (BR15); a privacy acceptance record before each use of personal data (BR23). | To read before Phase 5 (the principles, retention and automated decisions) and before the v1.0.0 demo gates (the rest); the ICO page on Article 28 contract terms before the pilot gate |
| Data protection impact assessment (Article 35); lawful basis, notices, rights, security and breach handling (Articles 5, 6, 12 to 22, 32 to 34); a UK data-protection complaints duty for controllers, in force from June 2026 | The institution runs the DPIA; Vora AIP supplies the information it needs. The privacy acceptance record (BR23) checks that notices, rights requests, complaints, breach escalation and deletion work across every store. | To read before the v1.0.0 demo gates |
| ICO guidance on AI and data protection: fairness across the AI life cycle, DPIAs, explainability (with the separate "Explaining decisions made with AI" guidance) | Fairness checks, explanation of at-risk reasons, and evidence for the DPIA. The ICO says this guidance is under review after the Data (Use and Access) Act 2025. | Summary checked 2026-11-30 (ICO guidance pages); read in full before Phase 8. "Explaining decisions made with AI": to read before Phase 8 |
| Data (Use and Access) Act 2025: new UK rules on automated decision-making, in force with the other data protection provisions (the ICO reported all of them in force by June 2026) | Section 80 inserts UK GDPR Articles 22A to 22D, in effect from 5 February 2026. They concern **significant** decisions based solely on automated processing, that is with no meaningful human involvement. EU GDPR Article 22 is a separate test. Under BR24, answers that only inform staff carry a staff-review notice and never act by themselves; outputs that recommend or make a change affecting a student are reviewed by a named staff role with the power to override, and students have a route to challenge. The ICO's consultation on its automated decision-making guidance has closed, and final guidance is scheduled for winter 2026. | Summary checked 2026-11-30 (legislation.gov.uk, GOV.UK and ICO pages). Section 80, the commencement regulations (SI 2026/82) behind its effective date, and the consultation dates: to read before Phase 5 |
| International transfers: for UK data, the UK-US data bridge for certified US organisations within its scope, otherwise the UK IDTA or the UK Addendum to the EU standard contractual clauses; for EU data, an adequacy decision such as the EU-US Data Privacy Framework for certified organisations, otherwise the EU standard contractual clauses (EU GDPR Articles 44 to 49). Other safeguards, such as binding corporate rules, and narrow exceptions also exist; the routes named here are the ones Vora AIP intends to use. Which rule applies follows the exporter, the recipient and the access path, including remote support access | Each restricted transfer in the processing and transfer map has its safeguard and assessment (BR15). Each provider's certification and its scope are checked. | Summary checked 2026-11-30 (ICO page on the IDTA and Addendum). The EU rules, the UK data bridge factsheet, the Commission's adequacy list and each provider's certification: to read before the pilot gate |
| Data residency | Institutions in the UK and EU will expect hosting in the UK or EU. An AWS region in the UK or EU, and the data region of each sub-processor, are recorded. | To read before Phase 4 (the regions each provider offers) |

### Accessibility

| Point | What it means for Vora AIP | Check |
|---|---|---|
| Public Sector Bodies (Websites and Mobile Applications) Accessibility Regulations 2018: according to GOV.UK guidance, most UK higher education institutions are in scope as public sector bodies, with defined exceptions; the guidance names WCAG 2.2 AA and requires an accessibility statement. The regulations themselves define the scope | A product used by UK universities meets WCAG 2.2 AA and ships an accessibility statement. The UI plan already targets WCAG 2.2 AA. | Summary checked 2026-11-30 (GOV.UK, DfE and Jisc pages); read in full before Phase 3. Legislation: to read before the Phase 4 accessibility check |
| EU Web Accessibility Directive (2016/2102) for public-sector bodies in the EU, with conformance presumed through the harmonised standard EN 301 549 V3.2.1 (Commission Implementing Decision (EU) 2021/1339) and national implementing law | WCAG 2.2 AA stays the product target; EN 301 549 is the EU route to a presumption of conformity, so EU public universities need evidence against it, and the national rules of the institution's member state are checked (BR20). | To read before the Phase 4 accessibility check |

### Equality

| Point | What it means for Vora AIP | Check |
|---|---|---|
| Equality Act 2010, which applies in England, Wales and Scotland; Part 6 Chapter 2 covers further and higher education in Great Britain | Fairness checks for the at-risk model consider protected characteristics and reasonable adjustments; the ICO notes that data protection fairness does not cover these duties. Local rules are checked for the chosen UK nation or EU member state. | To read before Phase 8 |
| Jisc Code of Practice for Learning Analytics (sector guidance, not law) | Expectations on student benefit, transparency, validation and accountable intervention; the basis for the Phase 8 intervention protocol. | To read before Phase 8 |

## Standards and frameworks

| Source | Use in Vora AIP | Check |
|---|---|---|
| ISO/IEC 42001:2023, AI management system (published 2023-12-18) | Vora's management system for AI: policy, roles, risk, impact assessment, life cycle, suppliers. A target for alignment; certification is a separate decision. | Summary checked 2026-11-30 (catalogue entry). Clauses not read |
| ISO/IEC 23894:2023, guidance on AI risk management (used with ISO 31000:2018) | The method for the AI risk register. | Summary checked 2026-11-30 (secondary listings; the catalogue entry is not confirmed yet). Clauses not read. ISO 31000: to read before Phase 5 |
| ISO/IEC 5338:2023, AI system life cycle processes | The life-cycle stages the roadmap gates follow, including monitoring and retirement. | Summary checked 2026-11-30 (secondary listings; the catalogue entry is not confirmed yet). Clauses not read |
| ISO/IEC 25059:2023, quality model for AI systems | Quality characteristics for the requirements and the evaluation. | Summary checked 2026-11-30 (secondary listings; the catalogue entry is not confirmed yet). Clauses not read |
| ISO/IEC 27001:2022 and 27002:2022, information security | The security management baseline institutions often ask suppliers for. | ISO/IEC 27002: summary checked 2026-11-30 (catalogue entry); clauses not read. ISO/IEC 27001: to read before the supplier assurance decision (D28) |
| NIST AI Risk Management Framework 1.0 (AI 100-1) and the Generative AI Profile (NIST AI 600-1, 26 July 2024, 12 risks) | Free and detailed: its Govern, Map, Measure and Manage functions structure the risk register, and the profile's risks are checked against the assistant. | AI 600-1: summary checked 2026-11-30 (NIST publication page); read in full before Phase 5. AI 100-1: to read before Phase 5 |
| OWASP Top 10 for LLM Applications, 2026 edition (released August 2026) | Security guidance, not law: the LLM security checklist, mapped to the exposed surfaces before the first assistant release. Entries include prompt injection, sensitive information disclosure and excessive agency. OWASP's guidance for agentic applications is a Phase 7 threat-model input. | Summary checked 2026-11-30 (OWASP GenAI project pages); read in full before the first assistant release. The agentic guidance: to read before Phase 7 |
| OWASP ASVS 5.0.0 (May 2025), Level 2 | Web application security target. | Partly read: chapter V7. The release and its three levels: summary checked 2026-11-30 (OWASP project page). Level 2 requirements for sign-in, access control and the API are read before Phase 2, and the rest before Phase 4 |
| NCSC and CISA, Guidelines for secure AI system development (27 November 2023) | Guidance, not law: secure design, development, deployment and operation of the assistant, mapped before the first assistant release. | Summary checked 2026-11-30 (NCSC pages); read in full before the first assistant release |
| NIST SP 800-218, Secure Software Development Framework | Secure development practices for the whole codebase. | To read before Phase 4 |
| Cyber Essentials (UK) | Often asked of suppliers to the UK public sector. | To read before the supplier assurance decision (D28) |
| AWS Well-Architected Framework, with the Generative AI Lens (updated November 2025) and the Responsible AI Lens | Architecture review of the AWS design before Phase 4 and Phase 5. | Generative AI Lens: summary checked 2026-11-30 (AWS documentation page); read in full before Phase 4. Responsible AI Lens: to read before Phase 4 |
| WCAG 2.2 (W3C Recommendation) | Accessibility target; conformance applies to full pages and complete processes. | To read before Phase 3 |
| EU Data Act, Regulation (EU) 2023/2854, Chapter VI (switching between data processing services) | Whether its switching and exit rules apply to the hosted offering is checked for the procurement evidence pack (Phase 9). | To read before the Phase 9 procurement evidence pack |
| Vora's internal Engineering and Cloud Standard (VORA-ENG-STD-001) | Internal engineering and cloud rules. | Partly read (see `references.md`) |

## Requirements taken from this baseline

| Need | Source | In the plan |
|---|---|---|
| Every assistant screen and answer is labelled as AI-generated, from the first interaction, including the demo | EU AI Act Article 50(1) | BR14 |
| Before Phase 8, a legal assessment of whether the at-risk model is a high-risk AI system; then either meet the high-risk requirements or change the feature's scope | EU AI Act Annex III point 3 and Article 6(3) | D27 |
| A data processing agreement template, a sub-processor list with regions, and a transfer mechanism for each US sub-processor, ready before the pilot gate | UK GDPR and EU GDPR Article 28; ICO transfer guidance | BR15 |
| UK or EU regions recorded for AWS, LangSmith and the model provider, where offered | UK and EU expectations | BR16 |
| An AI risk register organised by the NIST AI RMF functions, and an impact assessment for the assistant and the at-risk model | NIST AI RMF, ISO/IEC 23894, ISO/IEC 42001 | BR17, D30 |
| Every change of model, prompt or tool definition is evaluated on the question set before release, with a fallback when a model is retired | NIST AI 600-1; ISO/IEC 5338 | BR18 |
| Production monitoring of answer quality, refusals, cost and drift, and an AI incident process | NCSC guidelines (operation and maintenance); ISO/IEC 5338 | BR19 |
| An accessibility statement with the front end | UK accessibility regulations 2018 | BR20 |
| Short guidance for staff on what the assistant does, its limits and how to escalate | EU AI Act Article 4 | BR21 |
| A decision on Cyber Essentials and on ISO/IEC 27001 alignment or certification | Common UK public-sector procurement practice | D28 |
| Support for several institutions, with tenant isolation | Selling to more than one institution | D29 |
| A security review against the 2026 LLM Top 10 | OWASP 2026 edition | Security requirement and Phase 9 |

## Open questions

| Question | Needed before |
|---|---|
| Do the assistant's intended uses fall under Article 5 or Annex III (screened under D27)? | The first EU assistant release |
| Is the Phase 8 at-risk model a high-risk system under Annex III point 3? | Planning Phase 8 |
| Which UK or EU AWS region, and are UK or EU data regions available for LangSmith and the model provider? | Phase 4 |
| Are the model provider and LangSmith certified under the EU-US Data Privacy Framework and the UK extension? | The pilot gate |
| Is ISO/IEC 42001 or ISO/IEC 27001 certification sought, or alignment only? | Planning Phase 9 |
