# Vora Academic Intelligence Platform: production plan

This plan sets the direction for developing Vora Academic Intelligence Platform (Vora AIP) into a production-grade product. Vora AIP is an independent project under Vora, an engineering portfolio brand that is not a registered company. It records the business problem, the requirements, the decisions taken so far, the target architecture and the order of work. It is a plan, not a description of what exists: the [status table](#current-status) shows what is built today, using the status terms defined in [core §8.1](governance/governance-core.md#81-status-terms).

Labels used in this document:

- **ACCEPTED**: a decision approved by Chathuranga Sudusinghe.
- **PROPOSED**: a recommendation that still needs a decision or evidence.
- **Not measured**: a target that has no evidence yet.

## Contents

- [The problem](#the-problem)
- [What the platform does](#what-the-platform-does)
- [Users](#users)
- [Pilot-ready assumptions](#pilot-ready-assumptions)
- [Business requirements](#business-requirements)
- [Non-functional requirements](#non-functional-requirements)
- [Decisions](#decisions)
- [Target architecture](#target-architecture)
- [Assistant workflow and approvals](#assistant-workflow-and-approvals)
- [Database roles](#database-roles)
- [Public demo](#public-demo)
- [Concurrency and stability](#concurrency-and-stability)
- [Model-call resilience and work queue](#model-call-resilience-and-work-queue)
- [AWS deployment](#aws-deployment)
- [Delivery pipelines](#delivery-pipelines)
- [Governance](#governance)
- [Target repository layout](#target-repository-layout)
- [Current status](#current-status)
- [Application design rules](#application-design-rules)
- [MVP and first release](#mvp-and-first-release)
- [Roadmap](#roadmap)
- [Risks](#risks)
- [Standards and references](#standards-and-references)

## The problem

The problem below is a working hypothesis. No institution has confirmed it yet (decision D4), and the [pilot-ready assumptions](#pilot-ready-assumptions) list the measures that would confirm or disprove it.

Universities lose students who could have been helped. The early signs usually sit in data the institution already holds: online activity that drops away, assessments missed or submitted late, scores that slide over a term. They are noticed late because:

1. **The data is hard to reach.** A question such as "which students on my module stopped engaging this month?" needs a report request or SQL skills.
2. **Policy knowledge is scattered.** Rules on extensions, resits, withdrawals and support referrals live in handbooks that staff search by hand.
3. **Acting on a case is slow and poorly recorded.** Corrections and interventions happen across systems, often without a clear record of who decided what, and why.

If the hypothesis holds, the cost falls on students, who fail or withdraw; on the institution, through lost fee income and weaker continuation figures; and on staff, who spend hours on manual reporting.

## What the platform does

Vora AIP is a staff-facing academic records platform for **student success**.

**Today**, this repository holds the project setup for Python and TypeScript, a FastAPI service with a health check, a database readiness check and the routes for sign-in, sign-out and password set-up, database roles, the tables for institutions, faculties, staff, set-up codes, sessions, sign-in attempts and audit events, the CI checks, and the planning and governance documents. No application feature is built yet. The [current status](#current-status) lists each part.

**The target** is a web application for academic records with an assistant inside it. Staff will ask questions in plain English and get answers from governed data and approved policy documents, with sources shown. When the assistant proposes a change, nothing will be written until an authorized member of staff has seen the exact change and approved it, and every step will be audited.

The platform never makes a decision about a student on its own.

A [public demo](#public-demo) is planned (decision D15). Anyone with the link will be able to try the records pages and the assistant without signing in, on simulated data in an isolated sandbox, while signing in gives staff the full system.

**Out of scope for now:**

- a student-facing application
- automatic decisions about students
- bulk changes
- integration with a live institutional records system
- running more than one institution in production before the first pilot is complete (the design supports several from the start; decision D29)

## Users

| Persona | Needs | Role |
|---|---|---|
| Module tutor or course lead | Engagement and results for their modules, and early warning | `staff` |
| Student support officer | Students who may need help, policy answers, recording interventions | `staff` (a `support` role later) |
| Academic registry administrator | Record corrections, deletions, staff accounts | `administrator` |
| Records owner, data protection and IT | Audit trail, access reviews, retention | `auditor` (future, read-only) |
| Visitor evaluating the platform through the public demo (for example someone from a possible future pilot institution or a technical evaluator) | See what the platform does in a few minutes, without an account or access to real data | none: an anonymous demo session limited to simulated data |

## Pilot-ready assumptions

No pilot institution exists yet. Once built, the platform will serve [Vora University](university-profile.md), a simulated institution (decision D34). The design is therefore **designed for a future pilot** (decision D4), with its assumptions written down. Readiness itself is shown only when the Phase 9 pilot gate is passed.

- The data is the Open University Learning Analytics Dataset (OULAD), a public research dataset, and invented demonstration data. No operational records from a pilot institution are used.
- Vora University, the personas, scenarios and the policy corpus are written for the project and documented as assumptions.
- Baseline measures are defined now and measured once real or realistic use exists. They include median time to resolve a case, the share of cases returned for correction, and the share resolved without leaving the platform. These are workflow measures. Whether earlier identification and intervention improve continuation or results is a separate question that only a pilot with outcome data and an agreed study design can answer.
- Institutional requirements that cannot be tested locally are recorded as production targets: single sign-on, multi-factor authentication, the governing student-record and privacy rules, and the agreement with the model provider.

## Business requirements

| ID | Requirement | Origin | Priority | Verified by |
|---|---|---|---|---|
| BR1 | Staff ask questions about engagement and results in plain English and get correct answers, with the data source shown | D1; problem point 1; tutor persona | Must | Data questions in the Phase 5 question set, scored with a rubric: the figure is correct, the data source is shown and the as-of date is shown |
| BR2 | Staff ask policy questions and get answers grounded in approved documents, with citations, effective dates and data freshness | D1; problem point 2; support officer persona | Must | Policy questions in the Phase 6 question set, scored with a rubric: the answer is supported, and it shows its sources, their effective dates and the as-of date of the data |
| BR3 | The assistant asks for clarification or declines when the evidence is missing, ambiguous or outside the person's access | D13; `AGENTS.md`, runtime agent requirements (least privilege) | Must | Clarification, refusal and escalation cases with expected outcomes in the Phase 5 and 6 question sets |
| BR4 | The assistant can propose a change, starting with a single result correction. Nothing is written until an authorized person approves the exact before-and-after change | D1; `AGENTS.md`, runtime agent requirements (confirmation of writes) | Must | Phase 7 exit criterion |
| BR5 | Pending approvals survive restarts, expire after a set time and are worked in priority order | D19 (persistent human-in-the-loop) | Must | Phase 7 exit criterion: survives a restart, expires on time, lists pending approvals for reviewers in priority order, and is claimed by the executor in priority order among the jobs available (priority 1 highest) |
| BR6 | Every question, tool call, query, approval and change is audited: who, when, what and the outcome | `AGENTS.md`, runtime agent requirements (audit logging); records owner persona | Must | An audit coverage test that every event type in the audit events table is written with its fields, in Phases 5 to 7; audit review in Phase 9 |
| BR7 | Access follows least privilege: role and scope checks in the application, separate database roles, a read-only role for the assistant with an allow-list | `AGENTS.md`, runtime agent requirements (least privilege) | Must | Grant checks and scope denial between modules, with the real roles, in Phase 2; access removed during waiting, running and finished work in Phases 5 and 7; authorization tests in every release |
| BR8 | Personal data is minimized, protected and deleted when its retention period ends; this covers records, exports, documents, vectors, checkpoints and audit logs | UK GDPR and EU GDPR Article 5 (data minimisation, storage limitation) | Must | A deletion check covering records, exports, documents, embeddings, checkpoints, audit records, traces, backups and restored copies, in the Phase 9 exit criterion |
| BR9 | Core records work keeps running when the model provider is unavailable | D1; risk of model outages | Must | A check with the model gateway turned off, in Phase 5 and every assistant release |
| BR10 | Assistant quality is measured against a versioned question set before each release | `AGENTS.md`, runtime agent requirements (evaluation); D12 | Must | An evaluation run recorded before each assistant release |
| BR11 | Students who may be at risk are surfaced with the reasons shown, for a person to review | D1; support officer persona | Should (Phase 8) | Phase 8 exit criterion |
| BR12 | Cost per question and per resolved case stays within an agreed budget | D10; cost requirement; problem cost statement | Should | Cost per question and per resolved case measured in Phases 5 to 7 against a budget agreed before the first assistant release; budget alerts |
| BR13 | Anyone with the link can try the assistant and the records pages in a public demo, without an account, using simulated data that is isolated from the real database | D15 | Must | The records demo gate and the AI activation gate (see [Public demo](#public-demo)) |
| BR14 | Staff and demo visitors are told clearly that they are using an AI system, at the latest at the first interaction (EU AI Act Article 50(1) and 50(5)). Assistant answers are labelled as AI-generated, and replies from a human reviewer are labelled as coming from that person. Before the first EU release of the assistant or the AI demo, an assessment records whether the machine-readable marking duty in Article 50(2) applies to the assistant's output and, if it does, how it is met | EU AI Act Article 50; standards baseline | Must | A check of every assistant screen in Phase 5 and in the AI activation gate; the Article 50(2) assessment in the [first assistant release checklist](#first-assistant-release-checklist) |
| BR15 | Before any institutional data is processed: processor terms meeting UK GDPR and EU GDPR Article 28 (documented instructions, the institution's authorization of sub-processors, equivalent terms passed down, assistance, return or deletion, audits), and a processing and transfer map: the legal entities, purposes, regions, support and onward access, and the safeguard for each restricted transfer (an adequacy decision or the UK-US data bridge where the recipient is certified for that scope, otherwise EU standard contractual clauses, the UK IDTA or the UK Addendum, with the assessment each needs). Roles are assigned separately for institutional records, demo telemetry and any reuse of data by a vendor | UK GDPR and EU GDPR Articles 28 and 44 to 49; standards baseline | Must | The Phase 9 pilot gate |
| BR16 | Data is hosted in the UK or the EU, and each sub-processor's data region is recorded and chosen in the UK or EU where offered | UK and EU hosting expectation; standards baseline | Must | The AWS region recorded in Phase 4; sub-processor regions recorded in Phase 5 |
| BR17 | An AI risk register and an AI impact assessment cover the assistant and, separately, the at-risk model, and are kept current (NIST AI RMF; ISO/IEC 23894; ISO/IEC 42001) | D30; NIST AI RMF; ISO/IEC 23894 and 42001 | Must | First version before Phase 5; reviewed before every assistant release |
| BR18 | Every change of model, prompt or tool definition is evaluated on the question set before release, a retired model has a tested fallback, and the last evaluated model, prompt and tool-definition versions that are still available and approved can be restored, with the checked queue-and-notify fallback when none is left (see [Model-call resilience and work queue](#model-call-resilience-and-work-queue)) (NIST AI 600-1; ISO/IEC 5338) | NIST AI 600-1; ISO/IEC 5338 | Must | A release check for every assistant release |
| BR19 | Answer quality, refusals, escalations, cost and drift are monitored in operation, and AI incidents follow a written process (NCSC guidelines for secure AI system development; ISO/IEC 5338) | NCSC guidelines; ISO/IEC 5338 | Must | Basic monitoring in Phase 5 and the minimal incident procedure in the v1.0.0 release criteria; the full incident process in Phase 9 |
| BR20 | Every released interface, including the demo and the bot check, is checked against WCAG 2.2 AA before release. An accessibility statement states the level of conformance, any exceptions and the plan to fix them (UK accessibility regulations for public sector bodies, 2018). For public-sector institutions in the EU, conformance evidence follows EN 301 549 under Directive (EU) 2016/2102 and its national implementation | UK accessibility regulations 2018; Directive (EU) 2016/2102 | Must | An accessibility check in every release gate, including both demo gates; the statement with the first public interface |
| BR21 | Proportionate measures support the AI literacy of the staff who use or operate the assistant, with the responsibilities of the platform operator and of each institution recorded; short staff guidance on what the assistant does, its limits and how to escalate is one of these measures (EU AI Act Article 4, as amended by Regulation (EU) 2026/1744) | EU AI Act Article 4 (as amended) | Must | Evidence of the measures in the [first assistant release checklist](#first-assistant-release-checklist) |
| BR22 | Each institution's data is kept apart from every other institution's: records, documents, embeddings, conversations, checkpoints, approvals, audit records and traces. No request, tool, job or person sees another institution's data unless explicitly authorized for it | D29 | Must | Isolation tests that grow with each surface: tables, views, role checks and the claim function in Phase 2; queue, checkpoints, read tools and traces in Phase 5; policy retrieval in Phase 6; approvals and execution in Phase 7; all of them in every release |
| BR23 | Before each use of personal data (the public demo, where the platform operator is the controller, and each pilot), a privacy acceptance record covers roles, purpose and lawful basis, notices, rights requests and complaints, records of processing, breach escalation, and retention and deletion across every store, including traces, exports, backups and restored copies (UK GDPR and EU GDPR; ICO guidance) | UK GDPR and EU GDPR; ICO guidance | Must | The records demo gate, extended at the AI activation gate; the Phase 9 pilot gate |
| BR24 | Outputs that inform staff about a student, such as Phase 5 and 6 answers, carry a notice that they are for staff review, and never trigger an action by themselves. Outputs that recommend or make a change affecting a student, such as a proposed change (Phase 7) or an at-risk flag (Phase 8), are reviewed by a named staff role who sees the evidence and the reasons, can override the output, and whose decision is recorded. Students can raise a concern or challenge an outcome through the institution. This keeps significant decisions from being based solely on automated processing (UK GDPR Articles 22A to 22D, inserted by the Data (Use and Access) Act 2025; EU GDPR Article 22) | UK GDPR Articles 22A to 22D; EU GDPR Article 22; D1 (no automatic decisions) | Must | The notice, and the absence of any automatic action, checked for Phase 5 and Phase 6 answers in the first assistant release checklist; the recorded review in the Phase 7 exit criterion; for Phase 8, the review design in the prototype evidence, and the recorded live review only after the institution's sign-off at the pilot gate |
| BR25 | When the model provider fails or is slow, the assistant degrades in a controlled way: transient errors are retried within limits, an unhealthy provider is bypassed by a circuit breaker, and a question that cannot be answered now stays queued with a notice to the staff member. No question is lost; each has at most one visible outcome and at most one authorized business effect, even when a worker crashes or resumes after its job was claimed again | D10, D33; risk of model outages | Must | Fault-injection tests with a stubbed provider in Phase 5 (timeouts, HTTP 429 with `Retry-After`, retryable and non-retryable errors, an open circuit, no eligible route), and worker tests in Phases 5 and 7 (a crash, a worker resuming after its job was claimed again, exhausted attempts) |

## Non-functional requirements

All targets are PROPOSED and **not measured**.

| Area | Target |
|---|---|
| Security | OWASP ASVS 5.0.0 Level 2 for the web application. Server-side session revocation, secure cookies in production, CSRF protection and object-level authorization on the server. Role-based access control (RBAC): each role in [Users](#users) has a written list of permissions, checked on the server for every request and again before any approved write. The risks in the OWASP Top 10 for LLM Applications (2026 edition) and the NCSC guidelines for secure AI system development are addressed. |
| Privacy | Data is never made public and stays in private, access-controlled services (decision D3). Each call to an outside service sends only what it needs. Secrets and unnecessary personal data are kept out of logs and traces. A data protection impact assessment before any pilot. Retention limits for every store. |
| Reliability | 99.5% availability during staffed hours. Recovery point objective of 15 minutes and recovery time objective of 4 hours, proven by a restore drill that includes pending approvals. Every failure mode fails closed. |
| Concurrency and stability | Every shared resource has an explicit limit: request concurrency, database connections, model calls, worker jobs, and timeouts on every query and external call. Under overload the system refuses or queues work in a controlled way and recovers without a restart. Cautious starting limits are set before each launch and tuned from load tests. |
| Performance | At agreed pilot concurrency: p95 under 2 s for common records pages and under 12 s for a completed read-only assistant answer. Every assistant query is capped at 100 rows and 5 s. |
| Cost | A monthly budget, and a ceiling per resolved request, set after measuring a sample. Limits on requests, tokens, tool calls, retries and concurrency, enforced in the application. |
| Quality | Record accuracy, citation support, retrieval quality (Hit@K, Recall@K, Precision@K and MRR@K, decision D12) and correct refusals are tracked on the question set, and measured again after every change of model, prompt or tool definition (BR18). Release-gate cases for unauthorized disclosure, unauthorized writes and duplicate writes must all pass. |
| Validation and idempotency | Every API input, tool argument, tool result, frozen proposal and structured model output is validated against a Pydantic model; invalid data is rejected, never repaired by guessing. Requests that start a question, a proposal or an approval decision carry an idempotency key, so a retried request returns the first result, if it is still in the person's current scope (D35). |
| Operability | Structured logs and metrics in CloudWatch; monitoring of answer quality, refusals, escalations, cost and drift, and a written AI incident process (BR19); assistant traces and evaluation runs in a private LangSmith account (D16); health checks, tested backup and restore, a documented rollback for each deployable, runbooks. |

## Decisions

Each date shows when Chathuranga Sudusinghe approved the decision.

| Decision | Reason | Status |
|---|---|---|
| D1. Focus on student success. The first assistant release answers data and policy questions; the first approved write is a single result correction; at-risk insights come later | A narrow, measurable first workflow | ACCEPTED 2026-11-28 |
| D2. Put all Python code in one installable package, `vora_aip`, under `src/`, from the first line of code. The web application, the workers and the scripts import it; there is no second package | Clear module boundaries, one set of dependencies, and tests that run against the installed package | ACCEPTED 2026-12-17 |
| D3. Data is never made public. It is stored and processed only in private, access-controlled services in the project's own private cloud accounts (AWS today, or another private cloud) and in the project's own accounts with the services it uses (the model provider and LangSmith), and each call to an outside service sends only the data that call needs. A pilot institution's student data belongs to that institution: which services may process it, and what may be sent to the model, is decided at the pilot gate under its privacy rules and agreement. | Today's data is the public OULAD dataset and simulated data; private services keep it from becoming public, and an institution keeps control of its own students' data | ACCEPTED 2026-11-30 |
| D4. Pilot-ready design with documented assumptions: designed for a future pilot, and shown to be ready only when the Phase 9 pilot gate is passed | No pilot institution exists; nothing is presented as measured | ACCEPTED 2026-11-28 |
| D5. Deploy to AWS through GitHub Actions. The deployment code is built in a phase of its own, right after the core records are ready to operate, and first used for v1.0.0 (D32) | Later phases reach AWS through the same pipeline when they are released from `dev` to `main` (see [Delivery pipelines](#delivery-pipelines)) | ACCEPTED 2026-11-30 |
| D6. Follow Vora's internal Engineering and Cloud Standard (`VORA-ENG-STD-001`) | Vora's internal rules for cloud, CI, deployment, Terraform, identity and releases; the project records its own choices and any justified deviations | ACCEPTED 2026-11-28 |
| D7. Use the name Vora AIP in documents and code | One name for the product | ACCEPTED 2026-12-17 |
| D8. Load the database from the raw OULAD files with an importer written for PostgreSQL. PostgreSQL is the only database the project uses | One source and one import path, checked against the raw files | ACCEPTED 2026-12-17 |
| D9. Database checks in CI run only when started by hand, until `AGENTS.md` permits otherwise | `AGENTS.md` treats any run that changes a database schema, even in a throwaway container, as a per-run approval that never starts from ordinary pull request events | ACCEPTED 2026-11-28 |
| D10. Use asynchronous programming for concurrency on paths that wait on input and output, and explicit concurrency control (limits, pools, timeouts, locks and backpressure) for system stability | Concurrency without control only moves the overload to the database, the model provider or the budget | ACCEPTED 2026-11-30 |
| D11. Manage the Python environment with uv: `pyproject.toml` declares the dependencies, the generated `uv.lock` is committed, and local set-up, CI and container builds install from it with `uv sync --locked`; any `requirements.txt` is exported from the lock file, never edited by hand | One reviewed, reproducible set of exact versions and hashes everywhere, which the internal standard's lockfile rule (M-11) and the dependency rules in `AGENTS.md` require; adopting uv itself is approved as a development tool in its Phase 1 issue | ACCEPTED 2026-11-30 |
| D12. Measure retrieval with Hit@K, Recall@K, Precision@K and MRR@K (mean reciprocal rank) on the versioned question set, as defined in the [RAG plan](rag-plan.md#retrieval-evaluation) | Retrieval is measured on its own, so a poor answer can be traced to the search or to the model; MRR@K also shows how high the first relevant passage is ranked; the same metrics compare embedding models and search methods | ACCEPTED 2026-11-30 |
| D13. Reduce hallucinations with three checks: a relevance threshold, an evidence sufficiency check and grounding validation of the generated claims. The assistant answers only when the retrieved passages are enough, never from the model's general knowledge; the threshold is calibrated on evaluation data and never used on its own. Otherwise it escalates the question to an authorized reviewer through the human-in-the-loop workflow, or, with no reviewer, returns an insufficient-evidence response that directs the person to the responsible office. Details in the [RAG plan](rag-plan.md#evidence-check-and-escalation) | An answer that sounds authoritative but is unsupported is worse than none; a person can resolve what the documents do not | ACCEPTED 2026-11-30 |
| D14. Build the user interface as a TypeScript front end with Node.js tooling, calling a FastAPI JSON API, from the first screen. There are no server-rendered pages. D39 sets the framework and the package manager; hosting is PROPOSED in the [UI plan](ui-plan.md) | Type-checked front-end tooling and an API contract shared with the back end; the business rules, authorization and sessions stay in the Python back end | ACCEPTED 2026-12-17 |
| D15. Offer a public demo: a Demo button starts an anonymous, time-limited session on simulated data in an isolated database, with its own model budget and limits; the full system stays behind sign-in | People who are sent the link can use the system without an account, and nothing they do can reach real data, real accounts or the main budget | ACCEPTED 2026-11-30 |
| D16. Use LangSmith for tracing and evaluation of the assistant, in the project's own private account: access limited to authorized people, no trace, project or dataset shared publicly, and the API key kept in Secrets Manager. Traces of controlled synthetic runs hold full content; traces of public demo visitor input hold metadata only or are turned off; traces of institutional data hold metadata only unless the institution authorizes content; tracing can be turned off (see [Outbound data](#outbound-data)). It is recorded and approved, with its service terms, in the Approved AI Systems Register before use. OpenTelemetry and CloudWatch remain for application logs and metrics. | Traces of each graph step and evaluation runs in one place; a private account meets the data rule in D3, and an institution decides what of its own data is traced | ACCEPTED 2026-11-30 |
| D17. Use PostgreSQL as the database | One database for records, embeddings (pgvector) and assistant checkpoints; row security; transactional schema changes | ACCEPTED 2026-11-28 |
| D18. Run PostgreSQL in Docker for development and CI | Pinned versions, easy resets, the same image in CI | ACCEPTED 2026-11-28 |
| D19. Build the assistant with LangGraph, with persistent human-in-the-loop approval. Workflow state is saved by LangGraph's PostgreSQL checkpointer; the in-memory saver is never used outside unit tests, including in the demo | An explicit workflow graph, state saved to the database, pause and resume for approval | ACCEPTED 2026-11-28 |
| D20. Use Claude (Anthropic) as the model provider | Strong tool use and reasoning | ACCEPTED 2026-11-28 |
| D21. Call Claude through the Anthropic SDK, with the application hosting the agent loop, using the model `claude-opus-5-5` | LangGraph needs the loop in the application; a cheaper model only by a later decision backed by evaluation. The model ID, its availability for the project's account, data retention, region and contract terms are confirmed before Phase 5 | PROPOSED |
| D22. Run the assistant and the write executor as two workers built from the same package as the web application: an assistant worker with model access and no role that can write records, and an executor worker with the executor role and no model access | The model and everything that holds model credentials stay apart from write credentials, so the separation can be checked in the deployed roles and network rules. | PROPOSED |
| D23. Route all model calls through one gateway that applies the [outbound data rules](#outbound-data), the budget and the limits | One place to enforce what leaves the system and what it costs | PROPOSED |
| D24. Production database: Amazon RDS for PostgreSQL | The recommended default (R-03) of the Engineering and Cloud Standard | PROPOSED |
| D25. Start retrieval with exact vector search, and add approximate indexes only after measuring | Exact search avoids recall loss under filtering while the corpus is small | PROPOSED |
| D26. Embedding model: choose between a local open-source model and a hosted service by comparing them on the question set | A local model keeps document text inside the system; a hosted one is simpler to run and, under D3, runs only in the project's own private account and is recorded and approved, with its service terms, before use | PROPOSED (choice pending) |
| D27. Before the first EU release of the assistant, screen its intended and prohibited uses against EU AI Act Article 5 and Annex III and record the result; repeat the screen whenever the intended use changes materially. Before Phase 8 starts, obtain a legal assessment of whether the at-risk model is a high-risk AI system under Annex III point 3. If it is, map the duties of the platform operator as provider and of each institution as deployer (human oversight, a fundamental rights impact assessment where it applies, registration, post-market monitoring, incident reporting, an EU representative if needed), and meet them before the model is offered in the EU, or change the feature's scope. | Education use alone does not make a system high-risk, but once an Annex III use applies, profiling rules out the Article 6(3) exception, and the at-risk model profiles students (see the [standards baseline](standards-baseline.md#eu-artificial-intelligence-act)) | ACCEPTED 2026-11-30 |
| D28. Decide on supplier assurance (Cyber Essentials, and ISO/IEC 27001 alignment or certification) before Phase 9 | Institutions in the UK and EU often ask suppliers for this | ACCEPTED 2026-11-30 (choice pending) |
| D29. Design for several institutions from the start, and run one institution first. Every table that holds institution data carries an institution ID, and PostgreSQL row-level security limits each runtime role to the institution set for the current transaction (`SET LOCAL`): from the signed-in session for requests, and from the job record for background work, where the job was created under an authorized session. With no institution set, no institution records or job payloads are returned; the only reads before it is set are the metadata exceptions in [Institution context](#institution-context). Retrieval, checkpoints, the request queue, audit records and traces carry the institution ID too, and each institution has its own processor terms (BR15) | Needed to sell to more than one institution; adding tenant isolation after the schema and the code are built would mean changing every query | ACCEPTED 2026-11-30 |
| D30. Organise AI governance by the NIST AI RMF functions (Govern, Map, Measure, Manage), and align Vora's AI management with ISO/IEC 42001 | NIST is free and detailed; ISO/IEC 42001 is the international management-system standard institutions recognise | ACCEPTED 2026-11-30 |
| D31. The minimum viable product (MVP) is roadmap Phases 1 to 7, for one institution and the public demo, as set out in [MVP and first release](#mvp-and-first-release). No version is tagged before the MVP is complete; its first release to `main` is v1.0.0 | One release that already shows the whole workflow, including human approval of a write, rather than several partial ones | ACCEPTED 2026-11-30 |
| D32. The first deployment to AWS is v1.0.0. Before it, nothing is deployed and the public demo is not open: Phase 4 builds and reviews the deployment code, and the first Terraform apply and deployment run for the v1.0.0 commit on `main` (see [MVP and first release](#mvp-and-first-release)) | Every release to `main` is tagged, and no tag comes before the MVP; work is tested locally and in CI until then | ACCEPTED 2026-11-30 |
| D33. Make model calls and background work resilient, as set out in [Model-call resilience and work queue](#model-call-resilience-and-work-queue): retries only for recoverable errors and only in the gateway, with exponential backoff, jitter, a retry limit, `Retry-After` and one deadline per request; a circuit breaker in the model gateway; a backup provider only after it is approved and evaluated, and otherwise queue-and-notify; a durable work queue with institution-scoped atomic claims, claim tokens, leases, heartbeats, one attempt count with a limit, publishing once and scheduled cleanup of queue data; rollback to the last evaluated model, prompt and tool-definition version that is still available and approved, otherwise queue-and-notify; questions get a final expired outcome at their deadline | A slow or failing provider, or a crashed worker, must not overload the system, lose a question or repeat a write. The thresholds are PROPOSED and set from the Phase 5 tests and the Phase 9 load tests | ACCEPTED 2026-12-02 |
| D34. Use Vora University, a simulated university, as the institution the platform serves until a real pilot. It is described in the [university profile](university-profile.md); its staff and policies are invented, and it is always labelled as simulated | One consistent setting for the workflows, database, policies and demo, with no private records and no claim about a real institution | ACCEPTED 2026-12-17 |
| D35. Limit each member of staff to a scope. Module tutors and course leads see only their own modules; student support and registry staff see the whole institution. No scope means no records. The same scope applies to pages, exports and the assistant | Least privilege (BR7): people see only the student records their work needs | ACCEPTED 2026-12-17 |
| D36. Staff sign in with a user name and a password on their own institution's sign-in page, which shows its name. There is no institution field, no list of institutions and no choice of department. The server takes the institution identifier from the deployment's settings, or from the web address when one deployment serves several institutions. A user name is unique within its institution | Two institutions can use the same user name (D29), and the server knows the institution before it looks for the person. A question about the institution confuses staff who know only their own, and a list would show who the customers are. The role and the scope come from the account (D35) | ACCEPTED 2026-12-17, changed 2026-12-20 |
| D37. Limit each export to 50,000 rows at first. A larger export is refused, not cut | A full enrolment export of the dataset fits, because it has 32,593 published enrolments, and one request cannot take an unlimited amount of data | ACCEPTED 2026-12-17 |
| D38. Use the shared Vora logo and theme, with light, dark and system modes, as set out in the [UI plan](ui-plan.md#theme-and-logo) | Vora products look like one family | ACCEPTED 2026-12-17 |
| D39. Build the front end as a React single-page application with Vite, managed with npm and a committed `package-lock.json`, on Node.js 26 LTS for build and test only. TypeScript stays on 6.0 until `typescript-eslint` supports TypeScript 7. The choices and the options not taken are in the [UI plan](ui-plan.md#tooling) | One production runtime, with sessions kept in FastAPI; npm ships with Node.js, so no other tool is needed; Node.js 26 has support until April 2029 | ACCEPTED 2026-12-18 |
| D40. Use PostgreSQL 18, not 19. Local development runs the `pgvector/pgvector:0.8.7-pg18` image, pinned by digest | The planned production service, Amazon RDS (D24), offers PostgreSQL 18 for production, and 19 only in its preview environment, where a database is deleted after at most 60 days. The PostgreSQL project supports 18 until November 2030. pgvector 0.8.7 fixes a security flaw in index builds. The plain `postgres` image is simpler but has no pgvector, and an image built here would need its own upkeep. RDS may offer an older pgvector than 0.8.7, so its version is checked in Phase 4 | ACCEPTED 2026-12-19 |
| D41. Use psycopg 3 as the PostgreSQL driver, with `psycopg_pool` for the connection pool and the ready-built `psycopg-binary` package | LangGraph's PostgreSQL checkpointer (D19) uses psycopg 3 too, so one driver is enough; asyncpg would be a second one. The ready-built package needs no compiler, but holds its own copy of the PostgreSQL client library, so security fixes come through package updates. Linking to the system library is compared again for the container image in Phase 4 | ACCEPTED 2026-12-20 |
| D42. Change the database schema with Alembic, with each migration written in SQL | Alembic keeps the order and the current revision, and runs the steps in a transaction. It adds SQLAlchemy, which only the migrations use. Plain SQL files with an own runner are simpler and need no package, but need own code for ordering and recovery | ACCEPTED 2026-12-20 |
| D43. Create the database roles with a set-up script and not with a migration. Migrations only give rights to roles that exist | A role belongs to the whole PostgreSQL server, so a migration that creates one fails on the second database of the same server. A migration would be simpler with one database, but the tests need their own. How the roles are created on AWS is decided in Phase 4 | ACCEPTED 2026-12-20 |
| D44. The functions that run before the institution is known belong to one role that cannot sign in. It passes forced row security through policies for that role only, and can read only the columns the functions need | `BYPASSRLS` would be simpler, with one role setting and no policies, but it would open every table that the role can ever read. The policies open only active institutions, active accounts and sessions that have not ended. The policy of the institution does not apply to this role | ACCEPTED 2026-12-20 |
| D45. An institution registers itself on the web, and a person at the platform operator approves it before it exists (W18). Its first administrator then invites the other staff, each with a role, a department and access (W16). An invitation holds a one-time set-up code, and each person chooses their own password | Adding every institution by hand does not scale. A verified email address alone does not prove that someone may act for a university, so a person checks it. Adding institutions by hand is simpler and stays in use until registration is built, after v1.0.0 | ACCEPTED 2026-12-20 |
| D46. Keep audit events in one table that the web runtime can only add to. A role of its own reads them, for one institution at a time, and a trigger refuses every change, delete and truncation. The names of the events are a fixed list, extended by the migration of the issue that needs a new one. There is no free-form column, no separate writer role, and no link from an event to its record | The event is written in the transaction of the change, so the login that makes the change writes it. A JSON column would be simpler to extend, but could take in record values. A free event name would need no migration, but would let typing errors and typed values in. The event must remain after its record is deleted. The trigger prevents mistakes, not a deliberate act: the owner of the table and a superuser can remove it or switch it off | ACCEPTED 2026-12-20 |
| D47. Hash passwords with Argon2id through the package `argon2-cffi`, with 19 MiB of memory, 2 passes and 1 lane. Two checks run at once in each process, outside the event loop and without a database connection | OWASP recommends Argon2id, and these are its smallest values. `pwdlib` is a layer over the same library, `cryptography` is a much larger package, and bcrypt has a 72-byte limit. scrypt in the standard library needs no package, but is the second choice, and its storage format would be our own code | ACCEPTED 2026-12-20 |
| D48. Limit failed sign-ins to 10 for one user name and 100 for one network address, in a fixed window of 15 minutes. The counts are in a PostgreSQL table. An attempt is counted before the password check, and a success gives its own attempt back. At the limit a correct password is refused too, but open sessions continue | All copies of the service share the limit, and requests at the same time cannot pass it. Known and unknown user names get the same answer. Two risks remain: someone who knows a user name can block its new sign-ins for a while, and a patient attacker can make up to 960 guesses a day for one user name. NIST SP 800-63B allows at most 100 failures in a row for one account, so this limit does not claim to meet that rule. A lock that only an administrator can lift would meet it, but would make blocking people easier | ACCEPTED 2026-12-20 |
| D49. A new password has 15 to 128 characters, counted as Unicode code points after NFC normalization. It is refused when it is on a list of common passwords, when one short piece is repeated, or when it is only the user name or the institution identifier with digits, spaces or punctuation. There is no rule about digits or symbols, and no forced change after a period. The list is a file in the package, with 89 entries chosen by hand from a public list | NIST SP 800-63B asks for at least 15 characters for a password used alone, and for a check against common passwords that names the reason of a refusal. The upper limit and the last two rules are this project's choice. A user name of digits only counts from 4 digits, because a shorter one would be found in many good passwords. A service for leaked passwords would know many more, but every set-up would then depend on another service and send it a part of a hash. Entries of the public list that look like a private person's name or address are left out, because this repository is public. The short list catches only the best-known patterns, and the minimum length does most of the work | ACCEPTED 2026-12-20 |
| D50. Limit failed password set-ups as in D48, with counts of their own: 10 for one user name and 100 for one network address, in 15 minutes | Failed sign-ins never block a set-up, and the other way round. A code is random and cannot be guessed in practice, so the limits mainly protect the service from the cost of hashing. Someone who knows a user name can still block its set-up for a while | ACCEPTED 2026-12-20 |

## Target architecture

The diagram shows the target design. Only a first version of the web service exists, with a health check and a database readiness check; see [Current status](#current-status).

```mermaid
flowchart LR
    Staff["Staff and approver browsers"] -->|HTTPS| Web
    IdP["Institution identity provider<br/>(production target)"] <-->|SSO| Web

    subgraph App["Private application boundary"]
        Web["Web service (FastAPI)<br/>records, dashboard, assistant UI,<br/>approval queue; no model access"]
        subgraph AW["Assistant worker: model access, cannot write records"]
            Graph["LangGraph assistant"]
            Read["Named read tools<br/>and policy retriever"]
            Gateway["Model gateway<br/>outbound data rules and budget"]
            Graph --> Read
            Graph --> Gateway
        end
        Exec["Executor worker<br/>approved writes only;<br/>no model access"]
    end

    subgraph DB["Private PostgreSQL boundary"]
        Records[("Academic records<br/>and staff sessions")]
        Reporting[("Scoped reporting views")]
        Knowledge[("Approved policy sources<br/>and pgvector embeddings")]
        Workflow[("Request queue, checkpoints<br/>and approval ledger")]
        Audit[("Audit records")]
        Records --> Reporting
    end

    Web --> Records
    Web -->|"questions and approval decisions"| Workflow
    Graph <-->|"questions, checkpoints,<br/>answers and proposals"| Workflow
    Read --> Reporting
    Read --> Knowledge
    Exec -->|"pick up approved requests,<br/>verify and consume approval"| Workflow
    Exec -->|"approved operation"| Records
    Web --> Audit
    Graph --> Audit
    Read --> Audit
    Exec --> Audit
    Gateway -->|"only what each call needs (D3)"| Claude["Anthropic Claude API"]
    Gateway -.->|"traces, under the trace policy (D16)"| LS["LangSmith<br/>private account"]
```

How the parts work together:

- **Web service.** Signs staff in with server-side sessions, checks roles and scopes on every request, and serves the records pages, the assistant and the approval queue. It never calls the model and holds no executor role: it puts each question on the request queue and shows the answer once the assistant worker has stored it. Records work never depends on the model.
- **Assistant worker.** Runs the LangGraph graph, which decides which read tool or retrieval step a question needs and answers with sources, or declines. It also indexes approved documents in the background. It can reach the model provider and LangSmith, but holds no database role that can write records; a change it proposes waits for approval and is carried out only by the executor worker. After execution it finishes the workflow from the committed receipt, which it can read but never create.
- **Read tools.** Named, parameterized queries over reporting views. Each query is capped at 100 rows and 5 s and runs under a read-only role. Live figures always come from the records, never from the document index.
- **Policy retrieval.** Approved documents carry an owner, version, effective dates and scope, plus stable citation anchors. Results are filtered by scope and validity before ranking, and access is checked again when a citation is opened. Student records are never put into the document index.
- **Model gateway.** Part of the assistant worker and the only path to the model provider and to LangSmith. It applies the [outbound data rules](#outbound-data) and the trace policy, the budget, timeouts and retry limits.
- **Executor worker.** Runs only approved operations, under the executor role (see [Assistant workflow and approvals](#assistant-workflow-and-approvals)). It has no network path to the model provider or LangSmith.

### Credential boundary

PROPOSED (D22). Each service gets only the database roles and outside access it needs. The separation is tested locally and in CI in Phases 4, 5 and 7, and checked on the deployed roles and network rules at the first deployment, v1.0.0 (D32).

| Service | Database roles | Outside access |
|---|---|---|
| Web service | Web runtime, approval API | The institution's identity provider, once single sign-on is added |
| Assistant worker | Assistant reader (including reading receipts), checkpointer, knowledge indexer | Model provider, LangSmith, and a hosted embedding service if one is chosen |
| Executor worker | Executor, audit writer | None |
| Migration task | Migration identity | None |

### Outbound data

PROPOSED, under decision D3. The model gateway builds each request from an allow-list of fields for its call type and drops everything else. Dropped fields are counted in the audit record, never logged.

| Call | Goes to | Sends | Never sends |
|---|---|---|---|
| Drafting an answer | Model provider | The question, with any student identifiers replaced by placeholders; the earlier turns of the same conversation that are still in the person's current scope, up to a set limit; tool results, with aggregates over fewer students than a set minimum suppressed; retrieved policy passages | Record rows beyond the tool results; secrets |
| Evidence sufficiency check and grounding validation, if a model check is chosen | Model provider | The question, the passages and the draft being checked | Records |
| Embedding, if a hosted service is chosen | Embedding service | Policy passage text when indexing; the question when searching | Student records |
| Tracing, controlled synthetic runs (development, CI evaluation) | LangSmith (D16) | The graph steps with the requests and responses above | Secrets |
| Tracing, public demo | LangSmith (D16), the demo's own project | Metadata only by default, or no tracing | What visitors type and the answers to it: visitor input can contain real personal data even though the demo's records are invented |
| Tracing, institutional data | LangSmith (D16) | Metadata only by default: step names, timings, token counts, tools used and outcomes. Content only where the institution has authorized it in writing | Secrets; content without that authorization |
| Evaluation copies | LangSmith (D16) | Question sets and results built from invented data in controlled runs; demo visitors' prompts and replies are never copied into evaluation datasets | Institutional records |

Data is classified by its origin and content, not only by environment. Wherever question text leaves the system (drafting, the evidence checks, hosted embedding queries, error reports and evaluation copies), the redacted version with student identifiers replaced is sent. Each destination is recorded and approved, with its service terms, before its first use (D16, D21, D26). Before institutional traces are turned on, the selected LangSmith configuration is shown to restrict project access and to meet the agreed terms, region and retention. The checks for these rules cover every path that can carry data out: conversation history, queued jobs, small groups in aggregates, tool rows, error messages and exception paths, and evaluation copies. Tracing can be turned off per environment and per institution. For a pilot institution, this table is reviewed at the pilot gate under its own rules (D3).

### Retrieval evaluation

Retrieval is measured on its own with Hit@K, Recall@K, Precision@K and MRR@K on the versioned question set (decision D12). The definitions, the rules for labelling and comparing, and the rest of the retrieval design are in the [RAG plan](rag-plan.md), which is updated as the design improves before Phase 6.

### Audit events

Every audit event records who, when and the outcome. Events produced by the assistant also record the prompt and tool-definition revision in use; events from the web service and the executor worker record them only when they act on an assistant proposal. Inputs are redacted, and audit records never hold record values: the full change stays in the restricted proposal table. The one exception is the role, scope and dates of staff access, which contain no student data. The events are:

| Event | Written by | Extra fields |
|---|---|---|
| Sign-in, refused sign-in and sign-out | Web service | The person after a sign-in. For a refused sign-in, the account if it exists, as the record and not as the person, because nobody has proved who they are; and the reason. An attempt with an unknown institution belongs to no institution, so it goes to the service's security log, without the typed values |
| Account created or changed; set-up code made, used, refused or cancelled; access or a reviewer appointment given, changed, ended or cancelled | Web service, in the same transaction as the change; the maintenance command for a first or recovered administrator | Staff ID of the account, names of the changed fields, and the old and new role, scope and dates; never a password or a code. Access that reaches its end date writes no event, because that date is already in the audit trail |
| Record created, edited or deleted by staff | Web service, in the same transaction as the change | Record type and key, names of the changed fields, number of dependent rows removed |
| Export | Web service | Export type, filters, row count |
| Question received | Web service | Thread ID, staff ID, role |
| Answer given or declined | Assistant | Whether tools were used, sources cited, reason for declining |
| Tool call | Read tools | Tool name, redacted parameters, row count, duration |
| Query executed | Read tools, policy retriever, executor worker | The redacted SQL statement |
| Retrieval | Policy retriever | Redacted query, passages returned, relevance scores |
| Escalation raised, answered, closed or expired | Assistant worker, web service | Escalation ID, scope, reviewer, outcome |
| Workflow finished | Assistant worker | Thread ID, terminal outcome |
| Proposal created | Assistant | Proposal ID, action, redacted target reference, priority, digest of the frozen change |
| Approval, rejection, expiry, invalidation or execution failure | Web service, executor worker | Proposal ID, decision, approver where there is one, reason |
| Change executed | Executor worker, in the same transaction as the change | Proposal ID, idempotency key, receipt |

Audit records are append-only, access-controlled and kept for a set retention period.

The table `audit_events` is created by migration `0004` (D46), for the events of sign-in, set-up codes and accounts. The issues that add the other events add their names and their extra fields. The sign-in routes write `sign_in` and `sign_out`, and password set-up writes `setup_code_use`. The retention period, and the way to delete events that have passed it, are set in an issue of their own before v1.0.0 (BR8).

## Assistant workflow and approvals

Read-only steps run without approval. **Every write or other side effect on user data goes through approval**, however small it is.

```mermaid
flowchart TD
    A["Signed-in staff request<br/>role and scope checked"] --> B["Bounded read tools<br/>and policy retrieval"]
    B --> C{"Change proposed?"}
    C -->|No| D["Answer with sources,<br/>or decline"]
    C -->|Yes| E["Validate the operation and freeze<br/>target, before-and-after change<br/>and record version"]
    E --> F["Pause: checkpoint saved in PostgreSQL;<br/>proposal published only after that"]
    F --> G["Approval queue, in priority order:<br/>an authorized person sees<br/>the exact change"]
    G --> H{"Decision"}
    H -->|"Reject or expire"| I["Record the outcome; the assistant worker<br/>finishes the thread as closed"]
    H -->|Approve| J["One transaction: store the approval,<br/>bound to the approver, and its one<br/>execution job"]
    J --> W["Executor worker claims the job<br/>from the queue, the only way<br/>a change can start"]
    W --> X{"Receipt already stored?"}
    X -->|Yes| N
    X -->|No| K{"In one transaction, staff, job and approval rows locked:<br/>current access of requester and approver,<br/>expiry, record version"}
    K -->|"Invalid or stale"| L["Record it as invalidated; the thread<br/>finishes as closed; a fresh proposal is needed"]
    K -->|Valid| M["Same transaction: apply the change,<br/>write the audit record, store a receipt<br/>and mark the approval consumed"]
    M --> N["Assistant worker resumes the thread<br/>with the committed receipt and finishes;<br/>it can read the receipt but never execute"]
    F -.->|"server restart"| R["State survives in the checkpoint;<br/>the request survives in the queue"]
    R -.-> G
```

**What counts as a write.** The runtime rule in `AGENTS.md` covers every write or other side effect on user data. Each kind of saved data is classified here:

| Saved data | Who acts | Confirmation needed |
|---|---|---|
| A record changed on a records page | The signed-in staff member | Saving the form they filled in, with the exact values shown |
| A record changed after an assistant proposal | An approver | Approval of the exact change, as below |
| A question, its answer and its conversation | The staff member or demo visitor who asks | Sending the question, after a notice of what is stored. It changes no academic record |
| A question sent to a reviewer | The staff member who asked | They see the exact text and confirm before it is sent |
| A reviewer's reply | The reviewer | Sending the reply |
| Jobs, checkpoints and draft proposals | The system, for the person who asked | Covered by sending the request, after the same notice. They hold only the state of that request, change no academic record, and authorize no other write |
| Audit records and redacted telemetry | The system | None. They are exempt in `AGENTS.md` |

A new kind of saved data is added to this table before it is built. If its place is unclear, it needs confirmation.

Rules that make the approval path safe to repeat:

- **Binding.** An approval is bound to the approver, the requester, the action, the target, the exact payload, the expected record version and an expiry time. An amended payload needs a fresh proposal.
- **One transaction, in a fixed order.** The executor worker opens a transaction and locks, in this order, the staff records of the requester and the approver (`FOR SHARE`), its job and the approval row (`FOR UPDATE`). Every service uses the same [lock order](database-requirements.md#transactions). It stops if the approval is no longer approved and unconsumed. It checks expiry against the database clock and reads the current role and scope of both the requester and the approver in the same transaction. It updates the target only if the record version still matches, stores the receipt under the unique idempotency key, writes the audit record and marks the approval consumed, then commits. Authority removed after that commit does not undo a completed change.
- **Terminal outcomes.** Every proposal ends in exactly one recorded outcome: executed, rejected, expired, invalidated or execution failed (see the approval jobs rule in [Model-call resilience and work queue](#model-call-resilience-and-work-queue)). For each outcome the request is marked. If the thread is paused at a checkpoint, the assistant worker resumes it with that outcome, so no workflow stays paused; a draft that never reached a checkpoint is closed directly. Completion is serialized per thread: the assistant worker locks the request row before resuming, so two resumes of one thread cannot run together.
- **Access removed while work waits.** Saved scope is only an upper limit. Current scope is checked before a worker reads records, before an answer or proposal is published, whenever a saved answer, reply, proposal or receipt is opened, before an earlier turn is sent to the model, before a retried request returns a stored result, and before a change runs (D35; [staff scope](database-requirements.md#staff-scope)). A proposal whose requester has lost access ends as invalidated.
- **Revocation and expiry ordering.** Every change to a requester's or approver's role, scope or account goes through one function that locks that staff record (`SELECT ... FOR UPDATE`), and the executor reads both staff records, in a fixed order, with `FOR SHARE` inside its transaction. A revocation therefore either commits first, and the execution stops, or waits until the execution has committed. Expiry is checked inside the same transaction against the database clock.
- **Duplicate attempts converge.** A second worker, or a repeated resume, waits on the same locked row, then finds the outcome already recorded and reuses it: the stored receipt for an executed change, or the recorded decision for a rejected, expired or invalidated one. It never writes again.
- **Proposal and checkpoint as a pair.** The assistant worker stores a proposal as a draft, saves the checkpoint at the pause, and only then marks the proposal as awaiting approval, so only proposals with a checkpoint reach the queue. A reconciliation job publishes drafts whose checkpoint exists but whose publication was interrupted, and expires drafts whose checkpoint never appeared or whose time has passed; an approver never sees an unpaired draft. A draft that expires without a checkpoint is closed directly; there is no paused thread to resume.
- **Nothing gets stranded.** The approval is saved before anything else happens. The approval and its one execution job are saved in the same transaction, so there is never an approval without a job. The queue is the only way to start an execution (see [Model-call resilience and work queue](#model-call-resilience-and-work-queue)), so a crash after that only delays the write. A reconciliation job checks for an approval without a job. It can only create the missing job, never run the change.
- **Finishing the workflow.** The executor worker never resumes the graph: it holds no checkpointer role. After its transaction commits, the request shows as executed. The assistant worker picks up executed requests and resumes the thread with the stored receipt. A thread that has already finished with that receipt is skipped, so repeated resumes converge.
- **Finishing after a crash.** If anything stops after the change commits but before the graph records completion, the request still shows as executed and unfinished. The assistant worker later finds the stored receipt, resumes the same thread with it and finishes the workflow. It does not write again, and it does not repeat the record-version check on a change that has already been made.
- **Executing once.** The proposal ID is the idempotency key. The change, its audit record and the receipt are written in one transaction, and the key is unique, so a second attempt cannot write again: it returns the stored receipt. This covers a worker that stops after committing but before the graph records completion. A resumed graph may re-run code that came before the pause, so writes happen only in the executor worker's guarded step, never in graph code that can repeat.
- **Minimal checkpoints.** A checkpoint holds control state and references. Record values and the frozen change stay in controlled tables.
- **No path for the model.** The assistant worker, which holds the model credentials, has no executor role and never starts an execution (D22). It finishes an executed workflow only from the receipt the executor committed, and a rejected, expired or invalidated workflow only from the recorded decision and its reason.
- **Validated and idempotent requests.** Proposals and approval decisions are validated against Pydantic models, and each request that creates one carries an idempotency key, so a retried request returns the first result. If that result is no longer in the person's current scope, the reply says only that the request was already handled.

## Database roles

The schema owner, the migration identity, the owner of the sign-in and session functions, the web runtime and the audit reviewer exist for local development (D43, D44, D46): `vora_aip_owner`, `vora_aip_migrator`, `vora_aip_lookup`, `vora_aip_web` and `vora_aip_audit_reviewer`. The other roles are PROPOSED.

| Role | Access |
|---|---|
| Schema owner and migration identity | A non-login object owner and a separately controlled migration identity. Runtime roles get no ownership, schema-change or superuser rights. |
| Staff scope (web runtime and assistant reader) | Row-level security also limits rows to the current scope of the staff member set for the transaction, from the session or the job (D35). With no staff member set, no student records are returned. |
| Institution isolation (all runtime roles) | Row-level security on every table that holds institution data, keyed on the institution set for the transaction; with no institution set, no institution records or job payloads are returned; the only reads before it is set are the metadata exceptions in [Institution context](#institution-context) (D29). No runtime role owns a table or has the right to bypass row security. Views are owned by a dedicated role without bypass rights, and every institution table uses `FORCE ROW LEVEL SECURITY`, so row security also applies to the view owner and runtime roles need grants only on the named views; the alternative, `security_invoker` views with column-level grants on the underlying tables, is compared and one is chosen and tested in Phase 2. Workers set the institution as described in [Institution context](#institution-context), and references between records include the institution. Each institution has its own LangSmith project with its own access list; an institution tag alone does not control access. Cleanup jobs run per institution. |
| Web runtime | Session tables and the operations that staff pages need. Object-level authorization is enforced in the application as well. |
| Assistant reader | `SELECT` on named reporting views, the retrieval surface and execution receipts only, with a statement timeout. No fallback to another account. Its effective grants are verified with the real login role. |
| Knowledge indexer | Publishes approved document versions and their embeddings. No access to write records. |
| Checkpointer | Stores workflow state. No access to write records. |
| Approval API | Used by the web service. Records decisions made by signed-in staff; cannot change records or execute a proposal. |
| Executor | Used only by the executor worker. Performs only the supported operations, reading the frozen proposal and the approval from trusted storage. |
| Audit writer and audit reviewer | Append-only writes at run time, and separate read access for reviewers. The web runtime writes its own events, and the audit reviewer cannot sign in yet (D46). The audit record of a change is written in the same transaction as the change. |
| Demo runtime | A separate login role that can reach only the demo database. No grant on the main database, and no fallback to another role. |

### Institution context

PROPOSED (D29). Row security returns nothing until an institution is set, so every path sets one from a trusted source. There are four narrow exceptions, all before the institution is set:

- the job claim function reads only queue metadata (job ID, institution, status, priority, eligibility time, deadline and attempt count)
- the maintenance role reads only the list of institutions
- the sign-in function takes an institution identifier and returns only the key of that active institution (D36)
- the session function takes a session hash and returns only the institution and staff keys of that session

The sign-in and session functions are built in migration `0003` (D44). The sign-in routes call them. The caller, the input, the result and the safety rules of each are in the [system design](system-design.md#database-context).

Job payloads and every table holding institution data are otherwise read only after the institution is set:

- **Sign-in:** from the institution found by its identifier. The user name is then looked up inside that institution only.
- **Requests:** from the signed-in session, set with `SET LOCAL` at the start of each transaction.
- **Background jobs:** a job is created inside a request transaction and stores that institution. A worker finds an institution with eligible work through the claim function, which reads only queue metadata, then sets that institution and claims a job within it; every later transaction for the job sets the institution again (see [Model-call resilience and work queue](#model-call-resilience-and-work-queue)).
- **Scheduled maintenance:** cleanup and reconciliation run once per institution. A maintenance role can read only the list of institutions and starts one transaction per institution.

These exceptions are designed and tested in the Phase 2 and Phase 5 issues. Apart from the values named above, none of them may read any institution's rows before the institution is set, and none may read another institution's rows afterwards.

## Public demo

Decision D15. Everything here except that decision is PROPOSED. The demo lets anyone with the link try the platform without an account, including institutions considering it, who can see the product working before any data agreement exists. Signing in still gives staff the full system, and the demo can never reach it.

```mermaid
flowchart LR
    V["Visitor"] -->|"Demo button"| DS["Anonymous demo session<br/>time-limited"]
    S["Staff"] -->|"Sign in"| SS["Staff session<br/>role and scope"]
    DS --> DA["Same application code,<br/>demo mode"]
    SS --> MA["Full system"]
    DA --> DD[("Demo database<br/>simulated data only")]
    DA --> DG["Model gateway<br/>demo budget and limits"]
    MA --> MD[("Main database")]
    MA --> MG["Model gateway<br/>main budget"]
```

- **What a visitor can do.** Browse the records pages and dashboard, ask the assistant data and policy questions answered from the demo database's tables and the demo policy documents, and see citations, the evidence check (D13) and refusals. A walkthrough of the approval workflow follows later, as set out in the release gates below.
- **Simulated data only.** The demo database holds invented students, courses, results, staff and policy documents, generated by a script with a fixed seed so it can be rebuilt. It holds no OULAD records and no data from any institution. Whether OULAD records, which are public, could be used in the demo is an open question; until it is decided, the demo uses invented data only.
- **Service boundary.** The demo runs as its own ECS services (a web service and an assistant worker, with no executor), with its own task roles, secrets, queue and LangSmith project, and no credentials or network route to the main database, queue or secrets. Staff-only routes refuse demo sessions in the API, not only in the interface.
- **Isolation from the main system.** The demo runs the same code in demo mode, with a separate database, database role, model budget and limits. The demo role has no grant on the main database. Demo mode is chosen on the server from the session type when the session is created, never from a browser flag or request parameter. Demo sessions cannot sign in, and a signed-in staff session never reads demo data.
- **Isolation between visitors.** The shared demo data is read-only. Each visitor's conversation threads, jobs and checkpoints carry the demo session ID, and PostgreSQL row-level security on the demo role limits each session to its own rows. A cleanup job removes a session's rows when it ends. Exports, uploads and staff management are turned off in demo mode, and their API routes refuse demo sessions.
- **Clearly labelled.** Every demo page shows a banner saying that it is a demo with simulated data, and links to sign-in for staff.
- **Abuse and cost controls** (D10). A bot check when the demo session starts; limits on questions per session, per network address and per day; a hard daily model budget, kept as a counter in the demo database and updated atomically, so it holds across every running task; short session lifetimes. When a limit or the budget is reached, the assistant shows stored example answers instead of calling the model.
- **Privacy (BR23).** A visitor is not asked for personal data, but the demo still processes some: the network address used for rate limits, the bot-check signal, a session cookie, and whatever is typed into the assistant. Each is listed with its purpose, lawful basis and retention in a privacy notice before launch; the platform operator is the controller. The chosen cookie and bot-check behaviour is also checked against UK PECR and the applicable EU national rules on storing or reading information on a visitor's device. Questions typed into the demo are treated as untrusted, redacted, kept only for a short time for abuse checks and quality review, and described in a privacy notice on the demo page.
- **Governance.** A public demo that calls the model provider is recorded in the Approved AI Systems Register with its scope, before it goes live. The approval walkthrough is a simulation in the browser with a stored example. It saves no proposal, approval or record. A walkthrough that writes inside a visitor's sandbox would need a new decision under the runtime agent requirements in `AGENTS.md`.

Release gates:

| Demo part | Earliest | Gate |
|---|---|---|
| Records pages and dashboard | v1.0.0 (D32; see [MVP and first release](#mvp-and-first-release)) | The records demo gate below |
| Assistant: data and policy questions | v1.0.0 (D32; see [MVP and first release](#mvp-and-first-release)) | The [AI activation gate](#public-demo) below |
| Escalation | With the assistant demo | Shown as a simulated escalation with a stored example reply; it never reaches a real reviewer |
| Approval walkthrough | v1.0.0 at the earliest | The walkthrough is a simulation that saves nothing |

**Records demo gate**, recorded before the records demo is public: isolation tests (a demo session cannot read the main database or another visitor's rows), abuse tests (the bot check and the rate limits), cautious starting limits, the accessibility check (BR20), the privacy acceptance record (BR23), and the service-boundary check above for the records deployment: the demo web service, its database, role and secrets.

**AI activation gate**, recorded before the assistant is turned on in the demo: every item of the [first assistant release checklist](#first-assistant-release-checklist) that applies to the demo, including the AI disclosure on every assistant screen (BR14); then the demo-specific checks: the budget stopping model calls across all tasks, and visitor input following the public demo trace policy (see [Outbound data](#outbound-data)). The service-boundary check is repeated for the components the assistant adds: the assistant worker, its queue, its secrets and its LangSmith project. The records demo gate's isolation, privacy and accessibility checks are also run again for the assistant screens, with the privacy record extended to cover what visitors type.

## Concurrency and stability

Two principles guide how the platform handles many requests at once:

- **Asynchronous programming gives concurrency.** Most waiting in this system is input and output: database queries, retrieval, and calls to the model provider. Asynchronous code lets one process serve other requests while it waits, instead of holding a thread per request.
- **Concurrency control gives stability.** Unlimited concurrency moves the overload somewhere else: the database runs out of connections, the model provider starts refusing calls, or the budget runs out. Every shared resource therefore has an explicit limit, and the system slows down or refuses work in a controlled way when a limit is reached.

**Target** (PROPOSED, not built):

| Area | Asynchronous design | Concurrency control |
|---|---|---|
| Web application | Asynchronous routes for paths that wait on the database, retrieval or the model; CPU-heavy work (for example exports) stays off the event loop | A cap on in-flight requests per process; when it is reached, the request is answered with a clear "try again" (HTTP 503 or 429) rather than left waiting |
| Database | An asynchronous PostgreSQL driver, psycopg 3 (D41) | A bounded connection pool per service, sized below the database's connection limit across all tasks; a statement timeout on every role (5 s for the assistant reader); row locks or version checks where two requests can change the same row |
| Model gateway | An asynchronous client with a timeout on every call | Limits on concurrent model calls, globally and per member of staff; a budget reserved before each call; retries with backoff and jitter that stop at the budget or time limit, and a circuit breaker (see [Model-call resilience and work queue](#model-call-resilience-and-work-queue)) |
| Assistant | Independent read steps of one question run concurrently | A limit on tool calls and steps per question |
| Workers | The assistant worker handles questions and indexing jobs concurrently; the executor worker claims execution jobs from the queue | A fixed number of concurrent jobs in each; one execution per proposal through the locked approval row and the unique idempotency key; the row being changed is updated only if its version matches; every job is claimed with a lease renewed by a heartbeat, and an attempt limit ends in a failed state (see [Model-call resilience and work queue](#model-call-resilience-and-work-queue)) |
| AWS services | Several ECS tasks per service | Task counts and autoscaling limits that keep the total connection pools below the RDS limit; load-balancer health checks take unhealthy tasks out of service |

Cautious starting limits are set and recorded before each launch: the first AWS deployment, the demo and the first assistant release. They are then tuned from measurements, not guesses: the load tests in Phase 9 find the point where latency or error rates degrade, and the limits sit below it.

## Model-call resilience and work queue

Decision D33 and requirement BR25. The rules are ACCEPTED; the numbers (retry counts, delays, thresholds, lease lengths) are PROPOSED and set from the Phase 5 tests, then tuned from the Phase 9 load tests.

**Retries in the model gateway.** The gateway is the only place retries happen: the provider SDK's own automatic retries are turned off, so every call passes through the gateway's checks and counts.

- Each provider has a table of retryable responses. For Claude these are HTTP 429, 500, 502, 503, 504 and 529 (`overloaded_error`), and timeouts. Other errors, including 501 and requests the provider rejects as invalid, are not retried. RFC 9110 defines what these status codes mean; which ones are retried is this project's policy.
- Check the circuit breaker before every attempt; when the circuit is open, no call is made.
- Wait longer before each attempt (exponential backoff) with a random spread (jitter). When the provider sends `Retry-After`, wait at least that long; if that wait and the call cannot fit before the question's deadline, stop retrying and release the question as described under the work queue.
- Stop after a set number of attempts. Each question has one budget (BR12) and one deadline (D10), recorded as `deadline_at`, that carry across attempts, claims and providers; a new claim or a backup provider never resets them.
- Every attempt reuses the request's idempotency key. The provider is not assumed to remove duplicates; protection against a duplicate answer comes from publishing once, below.

**Circuit breaker.** The gateway counts recent failures for each provider within a time window. When they pass a threshold the circuit opens: calls fail at once, with no wait and no cost, for a set period. Then a few trial calls are allowed (half-open); success closes the circuit, failure opens it again. The breaker's state is shared by all running tasks. Questions are claimed only while their provider's circuit is not open, so every claim leads to a real call.

**Fallback and failover.**

- Every route that serves an answer (the primary provider, an approved backup or a rolled-back version) passes the same outbound data rules, the institution's approval for that destination under D3, and the evidence checks of D13.
- A backup model provider takes traffic only after it is approved as a sub-processor under D3, BR15 and BR16, and its answers pass the same question-set evaluation as the primary (BR18). A different model can answer differently, so an unevaluated backup could undo the evidence checks in D13.
- When no eligible route remains, the fallback is: the assistant reports that it is unavailable, the question stays queued, and the staff member is told it will be answered later if possible. Records work continues (BR9). This path is tested in Phase 5 and checked at every release.
- A queued question waits only until its `deadline_at`. After that it gets a final **expired** outcome, and the staff member is told it could not be answered in time and can ask again. No question waits for ever.
- v1.0.0 needs no backup provider: queue-and-notify is enough.

**Durable work queue.** Questions, indexing jobs and approved requests wait in PostgreSQL tables (D33), and claims respect institution isolation (D29) in two steps:

1. **Find work (metadata only).** The claim function, one of the exceptions in [Institution context](#institution-context), reads only queue metadata (job ID, institution, status, priority, eligibility time, deadline and attempt count) and returns an institution that has eligible work. It reads no payloads.
2. **Claim within that institution.** In one short transaction, the worker sets that institution with `SET LOCAL`, then claims a job; row security limits the statement to that institution. Priority 1 is the highest, so jobs are sorted in ascending order of priority, then by age.

```sql
UPDATE requests
SET status = 'processing', claim_token = gen_random_uuid(),
    claimed_by = :worker_id, lease_expires_at = now() + :lease,
    attempts = attempts + 1
WHERE id = (
    SELECT id FROM requests
    WHERE status = 'pending'
      AND eligible_at <= now()
      AND deadline_at > now()
      AND attempts < :max_attempts
    ORDER BY priority ASC, created_at ASC
    LIMIT 1
    FOR UPDATE SKIP LOCKED
)
RETURNING id, claim_token, payload;
```

- **Atomic claim:** the selection and the status change happen in one statement, and the transaction commits at once. A row locked by one worker is skipped by the others, so no two workers claim the same job.
- **Institution set in every transaction:** `SET LOCAL` ends at commit, so every later transaction for the job (reading the payload, heartbeat, completion, recovery) sets the job's institution again first.
- **Slow work outside the transaction:** the model call runs after the claim has committed, so no row lock is held while waiting for the provider. The `processing` status and the lease protect the job meanwhile.
- **Claim token and lease:** each claim gets a new token. The heartbeat renews the lease only where the job ID and token match and the lease has not expired.
- **Publish and complete together:** the answer or proposal is written, and the job marked `completed`, in **one transaction** that first updates the job row where the job ID and token match and the lease is still valid. If that update finds no row, the transaction rolls back and nothing is published. A unique key on the request adds a second guard. For proposals, the rule that the checkpoint is saved before the proposal is published still applies (see [Assistant workflow and approvals](#assistant-workflow-and-approvals)).
- **Attempts counted once:** only the claim increments the attempt count. Recovery is one atomic transaction. A worker recovering its own failed attempt must still hold the matching token. The reaper, which recovers jobs whose lease ran out, rechecks that the lease is still expired inside the same update. Below the limit and before the deadline, the job returns to `pending` with a delay before it is eligible again; otherwise it gets its final outcome (`failed` at the limit, `expired` past the deadline), a terminal record is written and the staff member is told.
- **Priority:** among the jobs available, priority 1 is claimed first. A job locked by another worker is skipped, and jobs can finish out of order. The same convention orders the reviewers' list of pending approvals; both orders are how BR5's priority order is met.
- **Approval jobs (Phase 7):** there is one path to execution. Each approved request enters the executor's queue exactly once (unique per approval). The executor writes only inside the locked approval transaction, and only while it holds a valid claim on that job, which the transaction checks with the job row locked. A job that runs out of attempts gets its final outcome under the same approval-row lock: if a receipt exists, the change was executed and the thread finishes from the receipt; if not, the approval is recorded as **execution failed**, the thread finishes as closed with that reason, and the approver is told the change was not applied. Because both take the same lock, a late write and a failure notice cannot both happen.

```text
pending (eligible, before deadline) -> claim -> processing -> completed (token and lease valid)
                                                     |
                     lease expires, or the attempt fails -> recovery
                                                     |-- below the limit, before the deadline -> pending, eligible after a delay
                                                     |-- at the limit -> failed; past the deadline -> expired; the staff member is told
```

**Cleaning up queue and resilience data.** Temporary data is deleted on a schedule so that the database does not grow without limit:

- Completed jobs are kept for a short period for troubleshooting and failed and expired jobs for longer, for investigation; idempotency keys and receipts are kept as long as a retry or reconciliation could still need them. Then they are deleted. The periods are PROPOSED and set with the BR8 retention limits.
- Circuit-breaker state holds only the current state and time-windowed counts; nothing is kept long-term.
- Rows are deleted by a scheduled cleanup job that runs once per institution ([Institution context](#institution-context)) in small batches, so it holds no long locks.
- High-volume tables, such as queue history, may also be partitioned by time. A partition is removed only when every row in it, for every institution, is past its retention period and reconciled. It is first detached without blocking the table (`DETACH PARTITION ... CONCURRENTLY`), then dropped, because an ordinary drop locks the whole parent table.
- After ordinary deletes, vacuum makes the space reusable inside PostgreSQL; it does not usually return it to the operating system.
- Retention of backups and of other stores is defined in a separate issue.

**Rollback of models and prompts.** Every release records the model, prompt and tool-definition versions it was evaluated with (BR18). If a change performs worse in monitoring, the last evaluated versions that are still available and still approved for the institution's data are restored through a normal release. A version that was never evaluated, has been retired or is no longer approved is never a rollback target; when none is left, the checked queue-and-notify fallback applies.

**Monitoring (BR19).** Circuit state and transitions, retries and their causes, failovers, queue depth and the age of the oldest job, lease expiries, jobs moved to `failed` or `expired`, cleanup runs and rows removed, and cost per request.

## AWS deployment

Production runs on Amazon Web Services (AWS), Vora's primary cloud platform (rule M-01 of the Engineering and Cloud Standard). The design follows the standard's recommended stack (R-01 to R-07). All of it is PROPOSED and **not built**.

```mermaid
flowchart LR
    User["Staff browser"] -.->|"name lookup"| DNS["Route 53 hosted zone<br/>owner recorded"]
    User -->|HTTPS| ALB["Application Load Balancer<br/>HTTPS listener with ACM certificate<br/>public subnets"]

    subgraph VPC["VPC: private subnets"]
        Web["ECS Fargate service: web<br/>runtime role: web"]
        AWorker["ECS Fargate service: assistant worker<br/>runtime role: assistant"]
        Exec["ECS Fargate service: executor worker<br/>runtime role: executor; no internet access"]
        Migrate["ECS Fargate task: migrations<br/>migration role, run before release"]
        RDS[("RDS for PostgreSQL + pgvector<br/>encrypted, automated backups,<br/>deletion protection")]
        Web --> RDS
        AWorker --> RDS
        Exec --> RDS
        Migrate --> RDS
    end

    ALB -->|"TLS to the task"| Web
    Web & AWorker & Exec -->|"read secrets at run time"| SM["Secrets Manager"]
    Web & AWorker & Exec & Migrate -->|"logs and metrics"| CW["CloudWatch"]
    ECR["ECR<br/>container images"] -.->|"image pull"| Web & AWorker & Exec & Migrate
    AWorker -->|"outbound through<br/>managed NAT gateway"| Claude["Anthropic Claude API"]
    AWorker -->|"outbound through<br/>managed NAT gateway"| LS["LangSmith"]
```

Design points:

- **Three services from one image.** The web service, the assistant worker and the executor worker run as separate ECS services, each with its own runtime role and security group (D22). Outbound traffic leaves only through an egress control that allows named destinations per service: the assistant worker to the model provider and LangSmith, and to a hosted embedding service if one is chosen; the web service to the institution's identity provider once single sign-on is added. The executor worker has no outbound route. AWS services are reached through VPC endpoints where available. The egress control itself (for example AWS Network Firewall domain rules or a forward proxy) is chosen and recorded in Phase 4, and negative-access tests check it after each deployment.
- **Private data and encryption.** RDS runs in private subnets with no public access, with automated backups and deletion protection in production. Data is encrypted at rest, and every network hop is encrypted in transit (M-66, M-67): the browser to the load balancer, the load balancer to the tasks (re-encrypted with TLS), and the tasks to RDS. The load balancer does not validate the task's certificate, so this hop is encrypted but not authenticated by certificate; the tasks are reachable only from the load balancer's security group, inside private subnets.
- **Domains and certificates.** Route 53 only resolves the name to the load balancer; the ACM certificate sits on the load balancer's HTTPS listener. Which account hosts the zone, and who owns it, is recorded before anything is created (M-39). Each record set has one owner (M-40). The service is checked on its AWS-provided hostname, and the certificate is issued and validated, before any public record points at it (M-41, R-49). A public certificate cannot cover the load balancer's AWS-provided hostname, so that check covers reachability only; HTTPS is checked separately on the intended hostname with its certificate, for example through a temporary host override, before cutover. Nameserver changes and domain cutover are done by Chathuranga Sudusinghe, never by a pipeline (M-38).
- **Secrets at run time.** Database passwords and API keys are read from Secrets Manager when a task starts. They are never put into images, task definitions or build arguments.
- **Migrations first.** Each release runs database migrations as a separate task, under its own role, before the new version serves traffic. A destructive change never ships together with the code that depends on it: add, backfill, switch, then remove, across separate releases.
- **Environments.** Local development uses Docker. CI uses invented data only; its database checks, started by hand (D9), run against a PostgreSQL service container. Production has its own AWS identity, configuration, spend boundary and database. Production data is never copied to a lower environment. A staging environment is added when one of the standard's triggers applies: a migration that risks real data, more than one person deploying, or a release needing sign-off by someone other than its author.
- **Health and cost.** Each service has a documented health check (M-78). Logs go to CloudWatch with a set retention period (R-75). The infrastructure has a named cost owner and an estimated monthly spend before the first deployment (M-80), and budget alerts once the database and services exist (R-80).
- **Choices to record.** The AWS account and region of each environment are recorded in this repository (M-02); the region itself is a project choice (P-02); both are still open. Also recorded: containerized workload (P-01); rolling deployment with a smoke test against the running service and a documented rollback to the previous image (P-08, P-10, M-79, R-73); environments as listed above (P-23); DNS hosting and subdomain scheme (P-18, P-19).

## Delivery pipelines

Three separate GitHub Actions workflows, as the standard requires: CI verifies, deployment ships application code, and Terraform changes infrastructure. The diagram shows the target design, which is PROPOSED. Only a first version of CI exists; deployment and Terraform are **not built**.

The first version is one file, [`ci.yml`](../.github/workflows/ci.yml), for pull requests to `dev` and `main` and for pushes to them. It has four jobs: the Python checks, the front-end checks, a dependency scan, and a `CI gate` job that passes only when the other three succeed. The gate is the one check that is required before a merge.

- **Simpler than the diagram.** It has no change detection and no reusable workflows, because a few short jobs do not need them. Every job runs every time. This is reviewed when the infrastructure checks are added in Phase 4, or earlier if a run becomes slow. The internal standard allows one file: its rules for an orchestrator workflow (M-50 to M-52) do not apply, because there is none, and permissions are already set per job (M-53). With more than two checking jobs it recommends an orchestrator, so this choice is a [deviation from a recommended default](planning/framework-adoption.md#internal-standard), not an exception.
- **What counts as the Python build.** `uv sync --locked` builds the `vora_aip` package with its build backend and installs it in editable mode. This is the Python build that Phase 1 requires. CI does not build or publish a distribution wheel, because the package is not published.
- **Pushes are checked too.** A squash merge creates a new commit, so that commit gets its own result (INT-2).
- **Fixed versions.** The runner is `ubuntu-24.04`, whose Python 3.12.3 matches local development; `ubuntu-26.04` has Python 3.14. uv has an exact version, Node.js comes from `.nvmrc`, and each action is pinned to a full commit SHA. GitHub now prefers a workflow lock file, which also verifies the source repository of each action and covers actions called by other actions. Full SHA pins were chosen because a lock file needs a separate command-line extension, and there are only three actions, none of which calls another.
- **No dependency cache.** A cache adds a way to tamper with a run. It is considered only if runs become slow.
- **Dependency scan (INT-3).** `uv audit` checks `uv.lock` and fails on any known vulnerability. `npm audit` checks `package-lock.json`, lists every known vulnerability and fails on a high or critical one. The levels differ because `uv audit` has no severity option, and `npm audit` has no built-in way to accept a single advisory. Both cover runtime and development packages, and CI blocks when a scanner returns an error. An incomplete answer that a scanner reports as success would not be caught; this is an open check. A new advisory can therefore fail a run without any code change. Each finding follows the [finding process](planning/framework-adoption.md#dependency-findings).
- **Why these scanners.** Both come with tools the project already uses, so no new action or package is needed. `uv audit` is a preview feature, and an open report says that it can show a clean result when the vulnerability service returns an incomplete answer; Dependabot alerts are the second check. OSV-Scanner is the fallback: one tool for both lock files, with reasons and end dates for exceptions, but it needs a new action or download. `pip-audit` would add a Python dependency for little gain, and Dependabot alerts alone do not fail CI.
- **Dependency updates.** [Dependabot](../.github/dependabot.yml) is set to propose updates of the Python packages, the front-end packages and the actions once a month, 7 days or more after a release. Nothing is merged automatically.

```mermaid
flowchart TB
    subgraph ORCH["Orchestrator workflow: coordinates, implements nothing"]
        T["Pull request, or push to main after merge<br/>(also merge-queue runs, if a queue is used)"] --> C["Change detection"]
        C --> L1["Reusable lane: Python<br/>lint, types, unit tests"]
        C --> L2["Reusable lane: infrastructure<br/>terraform fmt and validate, no backend"]
        L1 --> G["Quality gate<br/>the one required check"]
        C --> L3["Reusable lane: front end<br/>types, lint, tests, build, accessibility"]
        L2 --> G
        L3 --> G
    end
    subgraph DEP["Deployment workflow: started by hand on main, for the merged commit"]
        EV["Release evidence gate:<br/>pre-merge evidence on the PR;<br/>Terraform apply recorded for this main commit,<br/>or a recorded decision that none is needed"]
        EV --> D1["Run the checks again; build the image,<br/>push to ECR with the image publishing role,<br/>record its digest"]
        D1 --> D["Chathuranga Sudusinghe approves<br/>that commit and digest<br/>(protected production environment)"]
        D --> D2["Run migration task from that digest,<br/>with the OIDC deployment role"]
        D2 --> D3["Update ECS services to that digest"]
        D3 --> D4["Smoke test against the running service;<br/>roll back to the previous image on failure"]
    end
    G -.->|"after a release<br/>or hotfix merge"| EV

    DBC["Database checks workflow<br/>started by hand only:<br/>migrations, grants, integration tests<br/>on a PostgreSQL service container"]

    subgraph TFW["Terraform workflow: its own entry point"]
        TP["Started by hand before a release:<br/>preview plan of the candidate commit<br/>with the read-only plan role; never applied"] --> TM["Started by hand after merge to main:<br/>a fresh plan from the merged commit, saved"]
        TM --> TR["Chathuranga Sudusinghe reviews<br/>that saved plan"]
        TR --> TA["Protected apply of exactly that plan<br/>with the separate apply role;<br/>discarded if main or the state moved;<br/>who, what, when and commit recorded"]
    end
```

Rules the pipelines follow:

- **No static AWS keys.** Workflows get short-lived credentials through OpenID Connect (OIDC). The permission to mint a token is granted only in the job that needs it.
- **Separate identities.** The image publishing, deployment, Terraform plan, Terraform apply, task execution and runtime roles are all different (M-24, M-55, M-65, M-70), and each is scoped to this project, one environment and one responsibility (M-61, M-62). Names follow `vora-<project>-<responsibility>-<environment>-role` (R-64).
- **Shared platform, own access.** The Terraform state storage and the account-level GitHub OIDC provider are shared Vora infrastructure, owned by the `vora-platform` root in a separate private repository (its current state has not been checked). This project consumes them through outputs or configuration and never recreates them (M-34, M-35, M-58). Its roles can read, write and lock only its own state paths (M-63), and each has its own trust policy scoped to this repository, environment and responsibility (M-64). The repository records what a teardown of this project removes and what it leaves (M-36).
- **Permissions and timeouts everywhere.** Every workflow declares the lowest permissions that work, per job (M-08, M-53), and every job has a timeout (M-10). CI holds no cloud credentials (M-09) and installs only from the lockfile (M-11), with `uv sync --locked` (D11).
- **Cloud plans start by hand.** Pull-request checks run only `terraform fmt` and `validate`, with no backend and no cloud credentials. A plan needs cloud access, so it is a gated run: Chathuranga Sudusinghe starts it in the Terraform workflow. If Vora's internal standard expects a plan on every pull request, this stricter rule is recorded as a deviation before Phase 4.
- **Database checks start by hand.** Under `AGENTS.md` and core §6.1 and §13, a run that changes a database schema, even in a throwaway container, needs approval for each run and never starts from an ordinary pull request or merge-queue event. The database checks therefore live in their own workflow, started by hand (decision D9). The checks on every pull request are the ones that need no database.
- **Releases decide what ships.** Under the `AGENTS.md` branch model, `main` receives only release pull requests from `dev` and hotfix pull requests, so every merge to `main` is a release. Each phase's work merges into `dev` and reaches AWS in the next release; Chathuranga Sudusinghe tags the released commit. The first release is v1.0.0, and nothing is deployed before it (D31, D32).
- **Release evidence, in two stages.** Before merge, the release pull request from `dev` or the hotfix pull request lists, for its candidate commit: the pull-request checks, the database checks started by hand, the front-end and accessibility checks, and the Terraform preview plan. After merge, against the actual `main` commit: when the release needs infrastructure changes, the reviewed Terraform plan for that commit is applied first, and the deployment workflow runs only once that apply is recorded. A release with no infrastructure change records that no apply is needed. Hotfixes follow the same two stages. Each migration is checked for compatibility with the previous application version (add, migrate, switch, then remove), and the release notes state how to recover when a rollback cannot run the previous image against the new schema.
- **Deployment is approved for an exact revision.** After the merge, the plan and any apply, Chathuranga Sudusinghe starts the deployment workflow by hand for the merged commit. It builds the image, pushes it and records its digest, then waits. Chathuranga Sudusinghe then approves that commit and digest for the named environment, through the protected environment, and only that digest is deployed. Neither merging the release nor starting the build approves the deployment (DEP-1).
- **Deployment ships only verified code.** It runs on `main` after a release or hotfix merge, for that commit only, re-runs the checks before it builds, and targets a protected environment with a branch policy. Production deployments queue rather than cancel, and no job with cloud credentials can be reached from a pull request raised from a fork.
- **Terraform** keeps remote state that is encrypted, versioned, locked and separate for each environment (M-28 to M-33). The Terraform and provider versions are both constrained and the lock file committed (M-25). A plan made before merge is a preview only. Apply uses a plan made from the merged commit on `main`, saved and reviewed by Chathuranga Sudusinghe, and applies exactly that plan (R-29); if `main` or the state changes before apply, the plan is discarded and made again. Every apply records who approved it, what was applied, when, and from which commit (M-22, M-23, M-76). Destructive changes need a recorded decision before apply (M-26).
- **Who runs what.** Under `AGENTS.md`, AI tools may write workflow and Terraform files within an approved scope. Triggering workflows, deploying and applying infrastructure are done by Chathuranga Sudusinghe only.

## Governance

- **Engineering requirements.** The [engineering requirements](planning/engineering-requirements.md) apply the AI/ML Engineering Framework v3.0.0 to this plan. Each phase must meet the criteria due in it, and its exit criterion includes them.
- **Approved AI Systems Register.** Under Vora's internal Responsible AI Use Policy, the product's use of the Anthropic Claude API is recorded in the Approved AI Systems Register (in a private governance registers repository), and approved for its scope, **before Phase 5** uses it. Being listed is not the same as being approved.
- **Retrieval sources.** The policy corpus follows Vora's internal RAG ingestion boundaries document before Phase 6 ingests anything.
- **AI risk management (D30).** An AI risk register organised by the NIST AI RMF functions, with the generative AI risks of NIST AI 600-1 checked against the assistant, and AI impact assessments for the assistant and the at-risk model (BR17). Both are reviewed before every assistant release.
- **Regulation.** The [standards baseline](standards-baseline.md) lists the UK and EU laws and standards the plan follows, how far each was checked, and the open legal questions. The legal assessment of the at-risk model (D27) is done before Phase 8.
- **Deviations.** A departure from a recommended default of the Engineering and Cloud Standard is recorded in this repository with its reason; it is not an exception. A departure from a mandatory rule needs an approved exception: it is approved under Vora's internal process, recorded in the governance registers, and time-limited with an end condition or date, and the rule stays unmet until remediation evidence exists. A deviation from a mandatory rule that is not recorded is non-compliance.

## Target repository layout

The code uses this layout from the start (decision D2). Each folder is added by the phase that first needs it. It is PROPOSED in detail.

```text
src/
  vora_aip/             the only Python package
    __init__.py
    config.py
    web/                FastAPI application and JSON API
    identity/           sessions, permissions, scopes
    records/            records services and approved operations
    db/                 connections, repositories, transactions
    assistant/          LangGraph graph, read tools, approvals, versioned prompts and tool definitions
    knowledge/          document ingestion, retrieval, source metadata
    workers/            assistant worker and executor worker (D22)
frontend/               TypeScript user interface (D14)
migrations/             ordered PostgreSQL migrations
tests/                  unit/, web/, postgres/, fixtures/ (invented data only)
evals/                  question sets and rubrics, run manually
scripts/                maintenance and data scripts, run explicitly
deploy/docker/          container definitions
infra/                  Terraform: modules and one root per environment
docs/                   architecture/, evidence/, governance/, operations/, planning/, and the plans
.github/                workflows for CI, deployment and Terraform; CODEOWNERS
docker-compose.yml      local services, including PostgreSQL
pyproject.toml          package settings, dependencies and tool configuration
uv.lock                 generated by uv and committed; never edited by hand
```

## Current status

Status terms follow [core §8.1](governance/governance-core.md#81-status-terms).

| Component | Status |
|---|---|
| Plan, university profile, workflows, system design, database requirements, standards baseline, engineering requirements and governance rules | Drafted. After the first commit, they change through reviewed pull requests |
| Python project setup: package, settings module, lock file and first tests | CI validated (Phase 1): [run 50470609384](https://github.com/chathuranga-sudusinghe/vora-academic-intelligence-platform/actions/runs/50470609384) |
| Structured logging on standard output: JSON, and readable text in `local` | CI validated (Phase 1): [run 50470609384](https://github.com/chathuranga-sudusinghe/vora-academic-intelligence-platform/actions/runs/50470609384) |
| TypeScript project setup: one plain page, lock file, checks and one component test | CI validated (Phase 1): [run 50470609384](https://github.com/chathuranga-sudusinghe/vora-academic-intelligence-platform/actions/runs/50470609384) |
| PostgreSQL 18 with pgvector in Docker, for local development | Locally validated (Phase 2) on 2026-12-20: the container checks in the [adoption record](planning/framework-adoption.md#verification) |
| Database connection: settings, pool with limits, and `GET /ready` | CI validated (Phase 2) for the unit tests with a stand-in for the pool: [run 50548801268](https://github.com/chathuranga-sudusinghe/vora-academic-intelligence-platform/actions/runs/50548801268). The behaviour with a real database is Locally validated on 2026-12-20: the database checks in the [adoption record](planning/framework-adoption.md#verification). CI does not run them (D9) |
| Alembic migrations: the first one creates an empty schema | Locally validated (Phase 2) on 2026-12-20: the same checks. CI checks the generated SQL only |
| Database roles, and the tables for institutions, faculties and staff with row-level security | Locally validated (Phase 2) on 2026-12-20: the database checks in the [adoption record](planning/framework-adoption.md#verification). CI does not run them (D9) |
| Set-up codes and sessions, with the sign-in and session functions | Locally validated (Phase 2) on 2026-12-20: the database checks in the [adoption record](planning/framework-adoption.md#verification). CI does not run them (D9) |
| Audit table, with append-only rights and the audit reviewer role | Locally validated (Phase 2) on 2026-12-20: the database checks in the [adoption record](planning/framework-adoption.md#verification). CI does not run them (D9) |
| Password hashing, and the routes for sign-in, the session and sign-out, with limits on failed attempts (D47, D48) | CI validated (Phase 2) for the unit tests: [run 50573425189](https://github.com/chathuranga-sudusinghe/vora-academic-intelligence-platform/actions/runs/50573425189). The behaviour with a real database is Locally validated on 2026-12-20: the database checks in the [adoption record](planning/framework-adoption.md#verification). CI does not run them (D9) |
| Password set-up with a one-time code, with the rules for a new password and limits on failed attempts (D49, D50) | Locally validated (Phase 2) on 2026-12-20: the unit tests, and the database checks in the [adoption record](planning/framework-adoption.md#verification). CI does not run the database tests (D9) |
| Standard error format, and a request ID in responses, logs and audit events | CI validated (Phase 2) for the unit tests: [run 50573425189](https://github.com/chathuranga-sudusinghe/vora-academic-intelligence-platform/actions/runs/50573425189). The behaviour with a real database is Locally validated on 2026-12-20: the database checks in the [adoption record](planning/framework-adoption.md#verification). CI does not run them (D9) |
| Other database tables and roles, and the import | Target design (Phase 2) |
| FastAPI service: creation from validated settings, and the health check | CI validated (Phase 1) by tests in the same process: [run 50470609384](https://github.com/chathuranga-sudusinghe/vora-academic-intelligence-platform/actions/runs/50470609384). The start of the real server was checked locally only |
| FastAPI service: every other route | Target design (from Phase 2) |
| LangGraph assistant, RAG, approval workflow | Target design |
| TypeScript front-end screens ([UI plan](ui-plan.md)) | Target design (from Phase 3) |
| Public demo with simulated data (D15) | Target design |
| At-risk insights | Target design |
| Dependency scan in CI | CI validated (Phase 1): [run 50447826130](https://github.com/chathuranga-sudusinghe/vora-academic-intelligence-platform/actions/runs/50447826130) |
| Dependabot version updates | Implemented (Phase 1). The first runs, on 2026-12-19, passed for [uv](https://github.com/chathuranga-sudusinghe/vora-academic-intelligence-platform/actions/runs/50450224817), [npm](https://github.com/chathuranga-sudusinghe/vora-academic-intelligence-platform/actions/runs/50450224883) and [GitHub Actions](https://github.com/chathuranga-sudusinghe/vora-academic-intelligence-platform/actions/runs/50450224856); no update pull request has been opened yet |
| CI for the Python and front-end checks | CI validated (Phase 1): [run 50296980720](https://github.com/chathuranga-sudusinghe/vora-academic-intelligence-platform/actions/runs/50296980720) |
| AWS deployment through GitHub Actions | Target design |
| Production operation | Target design |

## Application design rules

The detail behind these rules is in the [workflows](workflows.md), the [system design](system-design.md) and the [database requirements](database-requirements.md).

PROPOSED. These rules guide the PostgreSQL schema, the FastAPI service and the user interface. A rule becomes ACCEPTED only when Chathuranga Sudusinghe approves it, which is recorded in the issue that builds it.

**Data**

- **Keys.** Each enrolment has a short generated key, and a unique key on module, presentation and student.
- **One fact, one place.** Attributes that do not change between a student's enrolments are stored with the student. Repeated text values are stored in lookup tables.
- **Missing values.** A missing value in the source becomes `NULL` and stays visible as missing. An empty score is never stored as 0. Source files are never edited.
- **Course consistency.** An assessment result or an activity record must belong to the same course as the enrolment. The database enforces this where it can; the importer and the service check the rest.
- **Database checks.** Constraints limit scores and weights to 0 to 100.
- **Activity data.** Every source row is kept, including repeated ones. Dashboards read stored summaries, and each summary has a defined refresh rule, so a total is never silently out of date.

**Transactions and concurrency**

- **Related changes together.** A new student, the first enrolment and its registration are saved in one transaction.
- **Stale edits.** An edit states the version it was based on and is refused if the record has changed since.
- **Deletes.** Only administrators delete. They first see how many rows will go. The transaction locks in a fixed order, counts again, deletes, refreshes the affected summaries and then commits. If the counts changed or a step fails, nothing is deleted. A deadlock or lock timeout is retried a limited number of times.
- **Sessions.** Session checks and sign-out lock the same row, so no new request is admitted after sign-out commits. A session ends 8 hours after sign-in, or after 30 minutes without use. The database checks these limits, sets the time of the last use itself, and refuses any change to a session that is over, except to end an expired one. The cookie holds only a random 256-bit ID, and the database stores its hash.

**Security and audit**

- **Roles and scope.** Staff read, create and update within their scope: tutors and course leads in their own modules, support and registry staff across the institution (D35). Only administrators delete, within their scope. Only administrators with whole-university scope see the staff list and manage accounts and access (W16). The server checks the role and scope on every request.
- **Audit.** Every change records the person, the time, the record and the outcome. The person comes from the signed-in session, never from the request body. A delete also records the dependent rows it removed.
- **Response headers.** Every response, including errors, sets a Content Security Policy that blocks framing, `X-Content-Type-Options: nosniff` and `Referrer-Policy: same-origin`. Responses for signed-in users are not cached.
- **Queries.** Every value is passed as a parameter. Query text is never built from user input.
- **Uploads.** If a screen accepts files, they have a size limit and an allow-list, and the type is decided from the content, not the file name.
- **Exports.** Columns are fixed. An export above 50,000 rows is refused, not cut (D37). Text that a spreadsheet could run as a formula is neutralised.

**Errors**

- A failure is shown as a failure, never as a zero or an empty result.
- When the outcome of a write is unknown, the message says so and asks the person to check before trying again.

## MVP and first release

Decisions D31 and D32. The minimum viable product is roadmap Phases 1 to 7. Its first release to `main` is tagged v1.0.0, and that release is also the first deployment to AWS. Phase 0 ends when these documents are committed and the open checks in the [adoption record](planning/framework-adoption.md#verification) are recorded. Phases 8 and 9 come after v1.0.0.

**What v1.0.0 is.** A working product for the staff of one institution, deployed on AWS, with the public demo open: the records screens, the read-only assistant with data and policy answers (Phases 5 and 6), and one approved write with human-in-the-loop approval (Phase 7). It runs on the OULAD data and invented data only. Using an institution's real data needs the pilot gate in Phase 9, after v1.0.0.

**Requirements in the MVP.** Requirements are built by the end of Phase 7; those that need the deployed service, such as the demo gates, are verified at v1.0.0.

| Requirement | In the MVP | Note |
|---|---|---|
| BR1 to BR7, BR9, BR10, BR12, BR14, BR16, BR18, BR21, BR22, BR25 | In | Built and verified by the end of Phase 7, as each requirement's own row states |
| BR13, BR20 | In | Built by the end of Phase 7; the demo gates and the accessibility checks on the deployed interfaces are verified at v1.0.0 |
| BR8 | Partly | The retention limit for every MVP store is set and listed in the release evidence; the deletion check across every store is in Phase 9 |
| BR11 | After | At-risk insights are Phase 8 |
| BR15 | After | Processor terms are needed only for institutional data, at the Phase 9 pilot gate |
| BR17 | Partly | The AI risk register and impact assessment for the assistant are in the MVP; those for the at-risk model come with Phase 8 |
| BR19 | Partly | Monitoring (Phase 5) and the minimal incident procedure below are in the MVP; the full AI incident process is in Phase 9 |
| BR23 | Partly | The privacy acceptance record for the public demo is in the MVP; the record for a pilot institution is in Phase 9 |
| BR24 | Partly | The staff-review notice (Phases 5 and 6) and the recorded review of changes (Phase 7) are in the MVP. For at-risk flags, Phase 8 designs the review, and the live review starts only after an institution's sign-off at the Phase 9 pilot gate |

**v1.0.0 release criteria.** All of the following are recorded for the release commit on `main` before the release is announced or the demo link is shared. The evidence is kept with the release (the release pull request and the release notes), so recording it does not change the release commit:

1. The exit criteria of Phases 1 to 7.
2. The [first assistant release checklist](#first-assistant-release-checklist).
3. The records demo gate and the AI activation gate (see [Public demo](#public-demo)).
4. The two-stage release evidence (see [Delivery pipelines](#delivery-pipelines)), including the first Terraform apply for this commit.
5. The first deployment: the smoke test against the running service, the negative-access tests for the egress control, and a recovery test. There is no previous version to roll back to, so recovery for this deployment means taking the service out of traffic and restoring the database from the snapshot taken just before deployment; this is tested once on the deployed environment. The checks against a previous image and application version apply from the second release.
6. The retention limit configured for each MVP store, listed in the release evidence (BR8).
7. A minimal AI incident procedure, written before release because the full process comes in Phase 9: who is alerted, how the assistant and the demo are switched off, and how the incident is recorded (BR19).

The release itself follows [core §5.5](governance/governance-core.md#55-releases-and-hotfixes-the-owner-performs-them): a release pull request from `dev` to `main` titled `release: v1.0.0` and merged with a merge commit, the tag on that exact commit, and the release notes, which record the environment and the deployed commit. A pull request from `main` back into `dev` is then merged with a merge commit before any later release pull request. `README.md` and the [current status](#current-status) are updated afterwards, through a normal documentation issue, with the core §8.1 terms for what is actually deployed.

**Versions after v1.0.0** follow Semantic Versioning, as core §5.5 requires:

- **Major** (v2.0.0): a change that breaks compatibility of a public interface, such as the JSON API or an export format. A migration makes a release major only when it forces such an incompatible change.
- **Minor** (v1.1.0): a new capability that keeps compatibility, such as Phase 8 at-risk insights or the Phase 9 pilot features.
- **Patch** (v1.0.1): fixes, including hotfixes.

**Risk of a first deployment that is also the first release.** Local development and CI run the same services in Docker; every Terraform plan is previewed and reviewed before v1.0.0; the deployment and rollback follow the runbook written in Phase 4; and the release is announced only after the criteria above are recorded.

## Roadmap

Each phase becomes one or more GitHub issues. A phase starts when the one before it is merged into `dev` and its checks, including its [engineering criteria](planning/engineering-requirements.md#criteria), are recorded. Work reaches AWS only through a release from `dev` to `main`.

**Next issues in Phase 2,** in this order:

1. Set-up codes, sessions and the sign-in and session functions (issue #28).
2. The audit table, because every sign-in is recorded (issue #30).
3. Password hashing and the sign-in, session and sign-out routes (D36, W1; issue #32).
4. Password set-up with a one-time code (W16; issue #34).
5. The maintenance command that adds an institution and its first administrator, or recovers an administrator (W16).
6. Role-based access control (RBAC): the permissions of each role, checked on the server for every request, with account management and staff invitations (W16). The administrator passes the invitation on; the platform sends no email yet.
7. The modules table and staff access, which adds the scope of each person (D35).

Registration of an institution (W18) and invitations by email come after v1.0.0, in issues of their own, because the first release serves one institution (D31) and they need an email service. Until then, a maintenance command adds an institution and its first administrator.

**First assistant release.** Phases 5 to 7 are separate milestones merged into `dev`, but nothing is deployed until v1.0.0, which is the first release of the assistant: it answers data and policy questions (D1) and includes the first approved write (D31, D32; see [MVP and first release](#mvp-and-first-release)).

| Phase | Outcome | Main work | Exit criterion |
|---|---|---|---|
| 0 | Plan recorded | This plan, the university profile, the workflows, the system design, the database requirements, the standards baseline, the engineering requirements and the governance rules | Plan in the repository |
| 1 | Project setup | the installable `vora_aip` package under `src/` (D2), with its build settings in `pyproject.toml` and a committed `uv.lock` (D11), recording the supported Python and uv versions; the TypeScript project with its own committed lock file (D14); a minimal FastAPI service with a health check; CI that installs only from the lock files; repository templates | Tests, lint, type checks and builds for Python and TypeScript pass in CI |
| 2 | PostgreSQL database and FastAPI service | Docker Compose with pinned PostgreSQL and pgvector; the container base image, recorded with its version; a schema that meets the [database requirements](database-requirements.md), following the [application design rules](#application-design-rules), with an institution ID and row-level security on every table that holds institution data (D29); cross-institution isolation tests (BR22) and cross-module scope tests (D35); an importer that reads the raw OULAD files; migration tool; database roles; an asynchronous PostgreSQL driver with bounded connection pools and statement timeouts (D10); sign-in with a shared throttle, sessions, staff accounts and access (W16), and the records JSON API, as listed in the [system design](system-design.md#api-routes); integration tests built on the FastAPI test client against PostgreSQL | Three gates, each with recorded evidence: (1) the checks that need no database pass on pull requests; (2) the database checks with invented data pass, started by hand (D9); (3) a build from the raw OULAD files, run by Chathuranga Sudusinghe, matches the source files in counts and keys. Grants and the denial of access between modules are verified with the real roles |
| 3 | Core records ready to operate | The records, module, staff access, dashboard and export screens in the TypeScript front end ([workflows](workflows.md) W1 to W8, W16 and W17), with the Vora theme (D38); production settings refuse unsafe defaults; backup and restore drill; import verification report | The records screens work end to end on invented data; a measured restore and a verified import |
| 4 | Core records ready for AWS | Name the environment and the data allowed in it (OULAD and invented data only; no demonstration passwords); record the AWS account and a UK or EU region (M-02, BR16), the cost owner and the estimated monthly spend (M-80), and whether a staging trigger already applies; consume the platform's state storage and OIDC provider; project roles for Terraform plan, Terraform apply, image publishing, deployment, task execution and runtime; network, RDS, ECR, ECS services, Secrets Manager, CloudWatch, budget alerts; DNS and certificate set-up under M-38 to M-41; deploy workflow with migrations, smoke test and rollback; Terraform workflow, started by hand, with a preview plan before a release and a reviewed plan from the merged commit for a protected apply; cautious starting limits; the egress control and its negative-access tests (see [AWS deployment](#aws-deployment)); ASVS Level 2 checks and an accessibility check (BR20) for the records pages. Nothing is applied or deployed in this phase (D32) | Deployment code present: the Terraform and workflow definitions are complete, and their preview plans are reviewed; the deployment, smoke test and rollback are written as a runbook for v1.0.0, where the first apply and deployment are recorded (see [MVP and first release](#mvp-and-first-release)); each future apply records who approved it, what was applied, when and from which commit; Terraform and provider versions constrained; every workflow declares least-privilege permissions and job timeouts; the project's roles can reach only its own state paths and lock; the teardown boundary is documented |
| 5 | Read-only assistant | Claude API use recorded and approved in the Approved AI Systems Register; the first AI risk register and impact assessment (BR17, D30); the AI disclosure on every assistant screen (BR14); sub-processor regions recorded (BR16); basic monitoring (BR19); assistant worker separate from the executor worker (D22); named read tools; model gateway with the outbound data rules, budget and concurrency limits (D10); LangGraph with the PostgreSQL checkpointer; the retry rules, circuit breaker, queue-and-notify fallback and durable work queue (D33); LangSmith tracing with the trace policy (D16), recorded and approved with its service terms; isolation tests for the queue, checkpoints, read tools and traces (BR22), and tests that remove a person's access while their question is waiting, running and answered (D35); question set version 1, evaluated manually | Evaluation recorded above thresholds agreed before the run; records work continues with the model gateway turned off (BR9); answers about students carry the staff-review notice (BR24); the fault-injection and worker tests pass, including the provider's own retries being off, 529 handling, and a queued question that recovers before its deadline or expires after it; the queue-and-notify fallback works when no route is eligible (BR25) |
| 6 | Policy answers with citations | Design in the [RAG plan](rag-plan.md); policy corpus written for the project with a clear licence, within Vora's internal RAG ingestion boundaries; ingestion; exact pgvector search; relevance threshold, evidence sufficiency check and grounding validation, with escalation to a reviewer (D13) | Citation support and Hit@K, Recall@K, Precision@K and MRR@K (D12) measured on the question set, with thresholds agreed before the run; the escalation queue works with expiry and audit; policy retrieval passes its institution isolation tests (BR22) |
| 7 | One approved write | Approval queue with priorities; interrupt and resume; executor worker that claims execution jobs from the queue, with a fixed number of concurrent jobs; version-bound approvals with expiry; the locked approval transaction; idempotency keys and receipts | Restart, replay, stale-record, duplicate and revoked-authority cases pass; two workers on one approval, expiry during execution, and authority removed from the approver or the requester between approval and execution; a draft proposal without a checkpoint is never shown; each terminal outcome finishes a paused thread (executed from its receipt; rejected, expired, invalidated and execution failed from the recorded decision), a draft without a checkpoint is closed directly, and two resumes of one thread never run together; the reviewers' list and the executor's claims follow priority order, priority 1 first (BR5); a revocation that races an execution resolves in one order; an interrupted publication is reconciled; the human review of each change is recorded (BR24); plus two crash cases: between saving the approval with its job and starting the executor worker, and after the change commits but before the workflow finishes; and an approved request whose lease expired is completed once, with no second write; a job that runs out of attempts while a write is in flight ends either executed or execution failed, never both (BR25). A threat model of the approval workflow uses OWASP's guidance for agentic applications |
| 8 | At-risk insights | Starts only after the legal assessment (D27), and meets the high-risk requirements if they apply; a prediction date and a point-in-time feature set built only from data before that date; outcomes used only as labels; the prediction horizon, the intervention capacity and the fairness criteria agreed before training; evaluation on later course presentations; leakage check; fairness check; training run manually; reasons shown as attributions; served as a read tool | Leakage check passed; evaluation and fairness results recorded; an intervention protocol drafted for institutional sign-off: permitted uses, responsible staff, how students are told about the profiling and how they correct data or challenge a flag (BR24), an accessibility and equality review (Equality Act 2010 and local rules), and outcome monitoring, following the Jisc Code of Practice for Learning Analytics. Phase 8 produces a prototype and its evidence; the model is used live only after an institution signs off the protocol at the pilot gate |
| 9 | Production readiness | Load tests that find where latency and errors degrade, and tune the concurrency limits to sit below that point; security review against ASVS Level 2, the LLM Top 10 (2026 edition) and the NCSC guidelines; restore drill on AWS; the AI incident process (BR19); the supplier assurance decision (D28); support for the institution's data protection impact assessment; staging if a trigger applies. **First institutional pilot gate:** the institution's single sign-on and multi-factor authentication, the agreement and terms with the model provider, the processor terms, sub-processor list and transfer mechanisms (BR15), and the privacy rules of the institution's jurisdiction | Each production claim backed by recorded evidence; the deletion check across every store (BR8); a procurement evidence pack (offboarding and data export, accessibility evidence, support and incident commitments, vulnerability disclosure, audit evidence, supplier assurance, and a check of whether the EU Data Act's switching rules apply); the privacy acceptance record (BR23); the pilot gate passed before any institutional data is used |

### First assistant release checklist

This checklist applies to the first release of the assistant to staff and to every later assistant release (BR18). The AI part of the public demo uses the items that apply to it, plus its own checks in the [AI activation gate](#public-demo). Each item is recorded for the release commit, with the evidence for each surface it covers:

- The Phase 5 and 6 exit criteria are met, with the evaluation run on the held-out part of the question set.
- The intended and prohibited uses are screened (D27), and the Article 50(2) assessment is recorded (BR14). If the screen finds a prohibited or high-risk use, or Article 50(2) applies and the marking is not in place and verified, the EU launch stops until it is resolved.
- The AI disclosure is on every assistant screen, and human replies are labelled as human (BR14). Answers about students carry the staff-review notice and trigger no action by themselves (BR24).
- The AI risk register and impact assessment are reviewed (BR17), and the OWASP Top 10 for LLM Applications (2026) and the NCSC guidelines are mapped to the exposed surfaces.
- Monitoring of answer quality, refusals, escalations and cost is live (BR19), against an agreed budget (BR12).
- The AI-literacy measures and staff guidance are in place (BR21).
- The interface the assistant ships in passes its accessibility check (BR20), with same-origin routing, the API contract checks, session revocation, CSRF, caching and citation authorization checked ([UI plan](ui-plan.md#design-checks-before-the-first-screen)).
- Each outside service is recorded and approved with its service terms (D16, D21, D26), and the privacy acceptance record covers the release (BR23).

## Risks

| Risk | Mitigation |
|---|---|
| Prompt injection through questions, documents or stored data | All of them are treated as untrusted. Authorization lives in code and database grants. Only named tools are offered, with server-side validation: no general SQL, network, file or write tools. Injection tests use invented content. |
| Data made public, or an institution's data processed without its agreement | Private, access-controlled accounts only; nothing shared publicly (D3). Each outside call sends only what it needs, and logs and traces hold no secrets. Before any institutional data is used, the institution's privacy rules, its agreement and each service's terms, region and retention are checked at the pilot gate. |
| One institution sees another institution's data | Institution ID and row-level security on every institution table, set for each transaction from the session, from the claimed job for workers, or from the institution list for scheduled maintenance ([Institution context](#institution-context)); no institution records or job payloads when it is missing (D29); isolation tests in every release (BR22); retrieval, checkpoints, audit and traces carry the institution ID |
| The import loses or changes data from the source files | The import is checked against the raw files (counts, keys, course totals). Time, null and text-comparison behavior, audit attribution and concurrent edits are tested on PostgreSQL. |
| A resumed workflow repeats a write, or an approved request is stranded | Version-bound approvals, a locked approval row and a unique idempotency key, change and receipt in one transaction, writes only in the executor worker's guarded step, and an approval saved together with its one execution job. |
| Workflow state outlives consent or a code change | Approvals expire. Graph state and operation schemas are versioned. Pending proposals expire or are migrated before a new graph version is released. |
| Overload, or one slow dependency, takes the whole system down | Explicit limits on requests, connections, model calls and worker jobs; timeouts on every query and external call; controlled refusal (HTTP 503 or 429) instead of unbounded waiting; limits set from load tests. |
| Model latency, cost and outages | Records work does not depend on the model. Budgets are reserved before a call. Retries use backoff with jitter and stop at the budget or time limit; a circuit breaker stops calls to an unhealthy provider; a question that cannot be answered now is queued with a notice; a backup provider is used only once approved and evaluated (D33). Cost is measured per resolved case. |
| The public demo is abused: high model cost, automated traffic, prompt injection, or attempts to reach real data | A separate demo database and role with no path to real data; per-session, per-address and daily limits, with a hard model budget; a bot check before the model is used; stored example answers when the budget runs out; questions treated as untrusted and kept only for a short time. |
| Leaked or over-broad cloud credentials | No static AWS keys; short-lived OIDC credentials minted only in the job that needs them; one role per responsibility; protected environments with branch policies; no credentials reachable from pull requests raised from forks. |
| A broken release or infrastructure change in production | Migrations as a separate step before release; smoke test with rollback to the previous image; Terraform plan reviewed by Chathuranga Sudusinghe before a protected apply; destructive changes need a recorded decision. |
| Wrong answers that sound authoritative | Sources and effective dates shown. A relevance threshold and evidence sufficiency check before generation, and grounding validation after it; unsupported answers withheld and escalated to a person, or declined (D13). Conflicting sources surfaced. A reviewed question set before release. |
| The at-risk model is a high-risk AI system under the EU AI Act, or a new rule changes what the product may do | A legal assessment before Phase 8 (D27); the standards baseline is reviewed before each phase that depends on it; the AI disclosure is in place from the first assistant release |
| The front-end tools fall behind: TypeScript 6.0 is reported to receive only security and serious fixes, and `typescript-eslint` does not yet support TypeScript 7 | TypeScript is held on 6.0 with a `~6.0.0` range (D39). Support is reviewed when `typescript-eslint` supports TypeScript 7, and before `v1.0.0` |

## Standards and references

The laws, standards and frameworks for the first target markets, the UK and the EU, are in the [standards baseline](standards-baseline.md), together with the gaps they show in this plan.

The sources behind each decision are listed in [`references.md`](references.md), with a status that says what was read and when. The sources below are still to be read in full. Each is read and recorded before the phase or gate that relies on it:

- LangGraph documentation on interrupts and persistence
- the pgvector README
- the PostgreSQL manual (privileges, row security, timeouts, recovery)
- Docker Compose and GitHub Actions service-container guides
- the OWASP Top 10 for LLM Applications, 2026 edition
- the Anthropic tool-use, pricing and data-retention pages
- the AWS documentation for GitHub Actions OIDC federation, ECS on Fargate, RDS for PostgreSQL (including the pgvector extension) and Secrets Manager
- the privacy rules that apply to a pilot institution

This plan applies Vora's internal Engineering and Cloud Standard in the parts listed in `references.md`, and two rules of the Responsible AI Use Policy (AIM-63 and AIM-64). The standard was read in full by 2026-12-19, and the [adoption record](planning/framework-adoption.md#internal-standard) holds the result. The rest of the policy is reviewed before Phase 5, and the RAG ingestion boundaries before Phase 6.
