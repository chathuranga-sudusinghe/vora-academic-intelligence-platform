# Standards baseline

This document lists the laws, standards and frameworks that the [project plan](project-plan.md) is checked against, for the first target markets: the **United Kingdom and the European Union**. It records what each source requires or recommends for Vora AIP, how far the source was checked, and the gaps it exposes in the plan. It is not legal advice; the legal questions marked below need review by a qualified adviser before the phases that depend on them.

The gaps below were approved on 2026-11-30 and added to the plan. The rest of this document is the evidence behind them and is updated as sources are read in full.

## How sources were checked

| Level | Meaning |
|---|---|
| Catalogue only | Only the publisher's catalogue entry (title, edition, date, scope) was checked. Used for paid ISO and IEC standards. |
| Reported by review | A primary source cited by the independent review; the citation is recorded, but the source was not read for this document. |
| Checked | The official page or the publisher's own listing was found and its relevant statement checked on the date shown. The full text was not necessarily read; the exact clause is read before the clause is relied on in a design. |
| Secondary | Only secondary sources (law firms, specialist press) were found. The official text must be read before relying on it. |
| Not verified | Not checked yet. |

ISO and IEC standards are paid documents, and their clauses are read once a copy is obtained. ISO/IEC 42001 was checked at catalogue level; the other ISO and IEC standards were found only in secondary listings or not checked yet, as each row states.

## Regulation

### EU Artificial Intelligence Act

Regulation (EU) 2024/1689, as amended by the Digital Omnibus on AI.

| Point | What it means for Vora AIP | Check |
|---|---|---|
| Article 50(1): people must be told they are interacting with an AI system, at the latest at the first interaction, unless it is obvious | The assistant must say clearly that it is an AI system, in the full product and in the demo. Article 50(5) sets the timing (at the latest at the first interaction) and requires the information to be clear and accessible. Applies from 2 August 2026. | Checked 2026-11-30 (Commission FAQ and AI Act Service Desk) |
| Article 50(2): providers of AI systems that generate synthetic text mark the output in a machine-readable format so that it can be detected as AI-generated, with exceptions | Whether this applies to the assistant's answers, and how it is met, is assessed before the first EU release (BR14). The Commission published guidelines on the Article 50 obligations on 20 July 2026, and its guidance page was updated on 25 November 2026 (both reported by review); the version relied on is recorded when the assessment is done. | Checked 2026-11-30 (Commission FAQ, through web search); the guidelines and exceptions not read |
| Annex III point 3: AI systems intended for specified uses in education are high-risk, among them systems intended to evaluate learning outcomes, including when the outcomes are used to steer a person's learning (point 3(b)) | Education use alone does not make a system high-risk; the intended use has to match an Annex III use. The Phase 8 at-risk model scores students to direct support and may fall under point 3(b). The assistant's intended uses are screened too (D27). | Checked 2026-11-30 (AI Act Service Desk); applicability to Vora AIP is a legal question |
| Article 6(3): once a system falls under an Annex III use, it can escape the high-risk class in narrow cases, but never when it profiles natural persons; a provider relying on the exception documents its assessment first (Article 6(4)) | A model that predicts which students are at risk profiles them, so the exception is very likely unavailable. The Commission's Annex III guidelines were still in draft in mid-2026. | Checked 2026-11-30 (AI Act Service Desk, Article 6); final guidelines not checked |
| High-risk obligations (risk management, data governance, technical documentation, logging, transparency to deployers, human oversight, accuracy and robustness, quality management, conformity assessment, registration) | If the at-risk model is high-risk, Phase 8 must meet these before it is offered in the EU, and the duties are split between the platform operator as provider and each institution as deployer (D27). | Article list not verified clause by clause |
| Digital Omnibus on AI, Regulation (EU) 2026/1744, in force 27 July 2026: amended Article 113(c) applies Chapter III Sections 1 to 3 to Annex III systems from 2 December 2027 (Article 6(5) excepted), and to Annex I systems from 2 August 2028 | Gives time before Phase 8, but not a reason to design without the requirements. | In force: checked 2026-11-30 (EUR-Lex). Dates and provisions: reported by review from the Official Journal; not read for this document |
| Article 4 (as amended by Regulation (EU) 2026/1744): providers and deployers take context-appropriate measures to support the AI literacy of staff and others operating AI systems on their behalf; no specific level is guaranteed | A duty, not an option: proportionate measures, with the split between the platform operator and each institution recorded (BR21). | Reported by review; not read for this document (amended text and the Commission's AI literacy FAQ) |

The general-purpose model obligations fall on the model provider, not on Vora AIP.

### UK and EU data protection

| Point | What it means for Vora AIP | Check |
|---|---|---|
| UK GDPR and EU GDPR: roles depend on who decides the purposes and means of each processing activity. For institutional records a university is normally the controller and the platform operator its processor (Article 28: documented instructions, authorization of sub-processors, equivalent terms passed down, assistance, return or deletion, audits). For the public demo, the platform operator is the controller | Processor terms and a processing and transfer map for each institution (BR15); a privacy acceptance record before each use of personal data (BR23). | Not verified; the ICO page on Article 28 contract terms is reported by the independent review of 2026-11-30; not read for this document |
| Data protection impact assessment (Article 35); lawful basis, notices, rights, security and breach handling (Articles 5, 6, 12 to 22, 32 to 34); a UK data-protection complaints duty for controllers, in force from June 2026 | The institution runs the DPIA; Vora AIP supplies the information it needs. The privacy acceptance record (BR23) checks that notices, rights requests, complaints, breach escalation and deletion work across every store. | Not verified; the complaints duty is reported by the independent review of 2026-11-30; not read for this document |
| ICO guidance on AI and data protection: fairness across the AI life cycle, DPIAs, explainability (with the separate "Explaining decisions made with AI" guidance) | Fairness checks, explanation of at-risk reasons, and evidence for the DPIA. The ICO says this guidance is under review after the Data (Use and Access) Act 2025. | Checked 2026-11-30 (ICO guidance pages) |
| Data (Use and Access) Act 2025: new UK rules on automated decision-making, in force with the other data protection provisions (the ICO reported all of them in force by June 2026) | Section 80 inserts UK GDPR Articles 22A to 22D, in effect from 5 February 2026. They concern **significant** decisions based solely on automated processing, that is with no meaningful human involvement. EU GDPR Article 22 is a separate test. Under BR24, answers that only inform staff carry a staff-review notice and never act by themselves; outputs that recommend or make a change affecting a student are reviewed by a named staff role with the power to override, and students have a route to challenge. The ICO's consultation on its automated decision-making guidance has closed, and final guidance is scheduled for winter 2026. | Checked 2026-11-30 (legislation.gov.uk, GOV.UK and ICO pages, through web search); the consultation dates are reported by the independent review of 2026-11-30; not read for this document |
| International transfers: for UK data, the UK-US data bridge for certified US organisations within its scope, otherwise the UK IDTA or the UK Addendum to the EU standard contractual clauses; for EU data, an adequacy decision such as the EU-US Data Privacy Framework for certified organisations, otherwise the EU standard contractual clauses (EU GDPR Articles 44 to 49). Other safeguards, such as binding corporate rules, and narrow exceptions also exist; the routes named here are the ones Vora AIP intends to use. Which rule applies follows the exporter, the recipient and the access path, including remote support access | Each restricted transfer in the processing and transfer map has its safeguard and assessment (BR15). Each provider's certification and its scope are checked. | Checked 2026-11-30 (ICO page on the IDTA and Addendum). The EU rules, the UK data bridge factsheet and the Commission's adequacy list are reported by the independent review of 2026-11-30; not read for this document; provider certifications not checked |
| Data residency | Institutions in the UK and EU will expect hosting in the UK or EU. An AWS region in the UK or EU, and the data region of each sub-processor, are recorded. | Not verified |

### Accessibility

| Point | What it means for Vora AIP | Check |
|---|---|---|
| Public Sector Bodies (Websites and Mobile Applications) Accessibility Regulations 2018: according to GOV.UK guidance, most UK higher education institutions are in scope as public sector bodies, with defined exceptions; the guidance names WCAG 2.2 AA and requires an accessibility statement. The regulations themselves define the scope | A product used by UK universities meets WCAG 2.2 AA and ships an accessibility statement. The UI plan already targets WCAG 2.2 AA. | Checked 2026-11-30 (GOV.UK, DfE and Jisc pages); legislation text not read |
| EU Web Accessibility Directive (2016/2102) for public-sector bodies in the EU, with conformance presumed through the harmonised standard EN 301 549 V3.2.1 (Commission Implementing Decision (EU) 2021/1339) and national implementing law | WCAG 2.2 AA stays the product target; EN 301 549 is the EU route to a presumption of conformity, so EU public universities need evidence against it, and the national rules of the institution's member state are checked (BR20). | Reported by the independent review of 2026-11-30; not read for this document |

### Equality

| Point | What it means for Vora AIP | Check |
|---|---|---|
| Equality Act 2010, which applies in England, Wales and Scotland; Part 6 Chapter 2 covers further and higher education in Great Britain | Fairness checks for the at-risk model consider protected characteristics and reasonable adjustments; the ICO notes that data protection fairness does not cover these duties. Local rules are checked for the chosen UK nation or EU member state. | Not verified; Part 6 is reported by the independent review of 2026-11-30; not read for this document |
| Jisc Code of Practice for Learning Analytics (sector guidance, not law) | Expectations on student benefit, transparency, validation and accountable intervention; the basis for the Phase 8 intervention protocol. | Reported by the independent review of 2026-11-30; not read for this document |

## Standards and frameworks

| Source | Use in Vora AIP | Check |
|---|---|---|
| ISO/IEC 42001:2023, AI management system (published 2023-12-18) | Vora's management system for AI: policy, roles, risk, impact assessment, life cycle, suppliers. A target for alignment; certification is a separate decision. | Catalogue only, 2026-11-30 |
| ISO/IEC 23894:2023, guidance on AI risk management (used with ISO 31000:2018) | The method for the AI risk register. | Secondary listings, 2026-11-30; catalogue entry not yet recorded; clauses not read |
| ISO/IEC 5338:2023, AI system life cycle processes | The life-cycle stages the roadmap gates follow, including monitoring and retirement. | Secondary listings, 2026-11-30; catalogue entry not yet recorded; clauses not read |
| ISO/IEC 25059:2023, quality model for AI systems | Quality characteristics for the requirements and the evaluation. | Secondary listings, 2026-11-30; catalogue entry not yet recorded; clauses not read |
| ISO/IEC 27001:2022 and 27002:2022, information security | The security management baseline institutions often ask suppliers for. | Not verified |
| NIST AI Risk Management Framework 1.0 (AI 100-1) and the Generative AI Profile (NIST AI 600-1, 26 July 2024, 12 risks) | Free and detailed: its Govern, Map, Measure and Manage functions structure the risk register, and the profile's risks are checked against the assistant. | AI 600-1: checked 2026-11-30 (NIST publication page; content not read). AI 100-1: identified as the parent framework only; its page not read |
| OWASP Top 10 for LLM Applications, 2026 edition (released August 2026) | Security guidance, not law: the LLM security checklist, mapped to the exposed surfaces before the first assistant release. Entries include prompt injection, sensitive information disclosure and excessive agency. OWASP's guidance for agentic applications is a Phase 7 threat-model input. | Checked 2026-11-30 (OWASP GenAI project pages); full text not read |
| OWASP ASVS 5.0.0 (May 2025), Level 2 | Web application security target. | Checked 2026-11-30: the release and its three levels (OWASP project page); the Level 2 requirements not read |
| NCSC and CISA, Guidelines for secure AI system development (27 November 2023) | Guidance, not law: secure design, development, deployment and operation of the assistant, mapped before the first assistant release. | Checked 2026-11-30 (NCSC pages) |
| NIST SP 800-218, Secure Software Development Framework | Secure development practices for the whole codebase. | Not verified |
| Cyber Essentials (UK) | Often asked of suppliers to the UK public sector. | Not verified |
| AWS Well-Architected Framework, with the Generative AI Lens (updated November 2025) and the Responsible AI Lens | Architecture review of the AWS design before Phase 4 and Phase 5. | Generative AI Lens: checked 2026-11-30 (AWS documentation page; content not read). Responsible AI Lens: reported by review; not read for this document |
| WCAG 2.2 (W3C Recommendation) | Accessibility target; conformance applies to full pages and complete processes. | Reported by the independent review of 2026-11-30; not read for this document |
| EU Data Act, Regulation (EU) 2023/2854, Chapter VI (switching between data processing services) | Whether its switching and exit rules apply to the hosted offering is checked for the procurement evidence pack (Phase 9). | Reported by the independent review of 2026-11-30; not read for this document |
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
