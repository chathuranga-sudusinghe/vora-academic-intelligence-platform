# Engineering requirements

This record applies the [AI/ML Engineering Framework v3.0.0](https://github.com/chathuranga-sudusinghe/ai-ml-engineering-framework/tree/v3.0.0/framework) (commit `88e7282fa96a0220a0846884f336ae12cbb0afe8`) to Vora Academic Intelligence Platform (Vora AIP). It states which requirement families apply, the project criterion for each, where the design is, and the phase that must supply the evidence. Chathuranga Sudusinghe accepts each result.

**Status:** Adopted on 2026-12-17. The requirements are selected and mapped. The [Phase 1 results](#phase-1-results) are recorded. No application feature is built, so the evidence for every criterion that needs one is **unavailable**. A criterion passes only when its phase records a result for an exact revision.

## Contents

- [Applicability](#applicability)
- [Criteria](#criteria)
- [Phase 1 results](#phase-1-results)
- [How a phase uses this record](#how-a-phase-uses-this-record)
- [Decisions and the evidence they need](#decisions-and-the-evidence-they-need)
- [Protected evaluation](#protected-evaluation)
- [When to revisit](#when-to-revisit)

## Applicability

The system holds student records, answers staff questions with a generative model, retrieves policy text, and later makes one approved write. A wrong answer or write can affect a student, so checks on access, writes and disclosure are critical: a failure or missing evidence stops the affected release.

| Family | Applies | Reason |
| --- | --- | --- |
| REQ, ARCH, RISK, EVAL, ADOPT | Yes, from Phase 0 | Common core |
| DATA, INT | Yes, from Phase 1 | The dataset, the policy corpus, the JSON API, the model service and the packages it depends on |
| GEN | Yes, from Phase 5 | The assistant generates answers and proposals |
| RAG | Yes, from Phase 6 | Policy answers are grounded in approved documents |
| AUTH | Yes, from Phase 5; writes from Phase 7 | Read tools, then one approved write |
| EXP | Yes, where candidates are compared | Embedding model and search method in Phase 6; the at-risk model in Phase 8 |
| REL, DEP, OPS | Yes, from Phase 4; first used for v1.0.0 | Versioned releases on AWS that staff and demo visitors rely on |
| CHANGE | Yes, from the first assistant release | Changes of model, prompt, tool, corpus, index or schema |
| PROTO | No | Tools run inside the application, and no agent protocol or outside peer is used. Reassess if one is proposed |
| MODAL | No | The assistant works with text only. Reassess if it is to read images, audio or video |

**Coverage check.** On 2026-12-17 the text of all 17 families, read at the pinned commit, was compared with this record. RISK-5, ADOPT-2 and OPS-3 were added as a result. `PROTO` and `MODAL` are excluded for the reasons above. An independent comparison is still open in the [adoption record](framework-adoption.md#verification).

## Criteria

IDs are stable. "Design" points to the [project plan](../project-plan.md) (BR and D numbers), the [RAG plan](../rag-plan.md), the [UI plan](../ui-plan.md) or the [standards baseline](../standards-baseline.md).

### Core

| ID | Criterion | Design | Evidence due |
| --- | --- | --- | --- |
| REQ-1 | Each business requirement has an origin, a measurable check and a phase | [Business requirements](../project-plan.md#business-requirements) | Phase 0, then each phase |
| REQ-2 | Time to resolve a case, cases returned for correction and cases resolved without leaving the platform are compared with the current manual process before any claim of improvement | [Pilot-ready assumptions](../project-plan.md#pilot-ready-assumptions) | Pilot, Phase 9 |
| REQ-3 | Users see that they are using an AI system, what it is for, its limits, and how to reach a person | BR14, BR21, BR24 | Phases 5 to 7 |
| REQ-4 | Key workflows, including refusal and fallback, pass the accessibility checks | BR20 | Phases 3 and 5 to 7 |
| ARCH-1 | Each important choice records its reason and, where it adds complexity, the simpler option rejected | [Decisions](../project-plan.md#decisions) | Phase 0, then each decision |
| ARCH-2 | Normal, degraded and failure scenarios are walked through and then tested: model outage, database outage, worker crash, overload | BR9, BR25, D33 | Phases 2, 5, 7 and 9 |
| RISK-1 | Each material harm in the risk register has a control, a test and a person who accepts the remaining risk | [Risks](../project-plan.md#risks), BR17 | Before Phase 5, then each release |
| RISK-2 | Every role and service identity is denied what it does not need, shown by tests that must fail | BR7, BR22, [Database roles](../project-plan.md#database-roles) | Phases 2, 5 and 7 |
| RISK-3 | Each secret has a store, an owner, a rotation period and a revocation step, and none appears in code, logs, traces or model context | [Credential boundary](../project-plan.md#credential-boundary) | Phase 4, then each release |
| RISK-4 | Logs and traces hold only the fields they need, resist change, and are deleted on schedule | BR6, BR8, D16 | Phases 5 and 9 |
| RISK-5 | Each release states where and by whom the assistant may be used, and the conditions that stop it or pass a case to a person | BR19, D13, [First assistant release checklist](../project-plan.md#first-assistant-release-checklist) | Phase 5, then each release |
| EVAL-1 | Candidate, conditions, measures, slices and thresholds are fixed before a deciding run | BR10, D12 | Phases 5, 6 and 8 |
| EVAL-2 | Component, integration, workflow and intended-use results are reported separately; a strong component never makes up for a failed system check | [First assistant release checklist](../project-plan.md#first-assistant-release-checklist) | Phases 5 to 7 |
| EVAL-3 | Abuse cases are run and recorded: prompt injection, disclosure across institutions, unauthorized and duplicate writes, resource exhaustion | [Non-functional requirements](../project-plan.md#non-functional-requirements) | Phases 5 to 7, and the demo gates |
| ADOPT-1 | Versions, applicability, exceptions and evidence are recorded and reviewed when they change | [Adoption record](framework-adoption.md) | Phase 0, then each change |
| ADOPT-2 | People who decide on a release get its evidence, limits, risks and current status in plain language | [Current status](../project-plan.md#current-status) | Each release |

### Data and integration

| ID | Criterion | Design | Evidence due |
| --- | --- | --- | --- |
| DATA-1 | A source manifest records the OULAD version, license, download date and checksum. The importer refuses a file that does not match | D8, [Database requirements](../database-requirements.md#import) | Phase 2 |
| DATA-2 | Counts, keys and totals after import match the source files. Missing, duplicate and orphan rows are reported, never silently fixed | [Application design rules](../project-plan.md#application-design-rules) | Phase 2 |
| DATA-3 | Each use of personal data has a purpose, a minimum set of fields, a destination and a retention limit | BR8, BR15, BR23, [Outbound data](../project-plan.md#outbound-data) | Phases 5 and 9 |
| DATA-4 | Known gaps and biases of the dataset are written down, and claims are limited to what it can support | [Pilot-ready assumptions](../project-plan.md#pilot-ready-assumptions) | Phases 2 and 8 |
| INT-1 | The JSON API has one versioned contract. The front-end types come from it, and malformed input is rejected in tests | D14, [UI plan](../ui-plan.md#proposed-architecture) | Phases 2 and 3 |
| INT-2 | Every build and evaluation run can be traced to its commit, lock files, container digest, schema, prompts, tool definitions, model and index versions | D11, BR18 | Phases 1, 5 and 6 |
| INT-3 | Dependencies are locked and scanned. Each finding has an owner, a decision and a review date | [Delivery pipelines](../project-plan.md#delivery-pipelines) | Phase 1, then each release |

### Assistant, retrieval and actions

| ID | Criterion | Design | Evidence due |
| --- | --- | --- | --- |
| GEN-1 | Each answer follows a checked output contract, and output that fails the check is never used | [Non-functional requirements](../project-plan.md#non-functional-requirements) | Phase 5 |
| GEN-2 | Text from users, records, documents and tools is treated as data. Direct and indirect injection cases cannot change instructions, scope or permissions | `AGENTS.md`, runtime agent requirements | Phases 5 and 6 |
| GEN-3 | Task success, unsupported answers, refusals and escalations are measured on the question set | BR1 to BR3, D13 | Phases 5 and 6 |
| GEN-4 | Limits on tokens, time, tool calls and cost are tested at the limit, and the result is a safe message | BR12, BR25 | Phase 5 |
| GEN-5 | A model used as a judge is checked against human scores before its result counts as evidence | [Answer evaluation](../rag-plan.md#answer-evaluation) | Phase 6 |
| RAG-1 | Each document records its rights, owner, approver, version and effective dates | [Corpus and ingestion](../rag-plan.md#corpus-and-ingestion) | Phase 6 |
| RAG-2 | Retrieval, grounding and answer relevance are measured separately | D12, [Retrieval evaluation](../rag-plan.md#retrieval-evaluation) | Phase 6 |
| RAG-3 | A withdrawn, expired or out-of-scope document appears in neither the answer nor a citation, including its title | BR22, [Security and privacy](../rag-plan.md#security-and-privacy) | Phase 6 |
| RAG-4 | Only approved people change the corpus. A bad document or index version can be found, removed and rolled back | [Corpus and ingestion](../rag-plan.md#corpus-and-ingestion) | Phase 6 |
| RAG-5 | Absent, stale and conflicting evidence each give the agreed fallback | D13, [Evidence check](../rag-plan.md#evidence-check-and-escalation) | Phase 6 |
| AUTH-1 | Identity, scope, current state and approval are checked outside the model, at the moment of execution | BR4, [Assistant workflow](../project-plan.md#assistant-workflow-and-approvals) | Phases 5 and 7 |
| AUTH-2 | Denied authority, expired approval, repeated requests and interrupted writes are tested, with no second write | BR5, BR25, D33 | Phase 7 |
| AUTH-3 | Saved workflow state cannot widen permissions. Damaged or altered state can be isolated and the case closed safely | D19 | Phases 5 and 7 |

### Experiments

| ID | Criterion | Design | Evidence due |
| --- | --- | --- | --- |
| EXP-1 | Vector search is compared with plain PostgreSQL text search before its added complexity is accepted | D25, D26 | Phase 6 |
| EXP-2 | The at-risk model is compared with the simple no-activity rule ([U8](../university-data-practices.md#ideas-for-v100)) on later course presentations | [Roadmap](../project-plan.md#roadmap) | Phase 8 |
| EXP-3 | Each comparison fixes its data, split, measures and stopping rule first, records seeds and versions, and keeps failed and unclear results | `AGENTS.md`, data and models | Phases 6 and 8 |

### Release, operation and change

| ID | Criterion | Design | Evidence due |
| --- | --- | --- | --- |
| REL-1 | The release names its commit, image digests, checks, known limits and approval | [MVP and first release](../project-plan.md#mvp-and-first-release) | v1.0.0 |
| DEP-1 | Deployment is approved for the exact revision and target, after intended-use acceptance, with working access limits, stop conditions and tested recovery | D32, [AWS deployment](../project-plan.md#aws-deployment) | v1.0.0 |
| OPS-1 | Quality, refusal, cost, latency and drift measures have thresholds, a time window and a named responder | BR19 | Phase 5, then v1.0.0 |
| OPS-2 | A test alert reaches the responder and is acknowledged, and the backup route is tried | BR19 | v1.0.0 |
| OPS-3 | Drift, a stale policy or an old dataset has a trigger for review, a named person who decides, and a recorded choice: keep, refresh or replace | BR18, BR19 | Phase 6, then each release |
| CHANGE-1 | A change of model, prompt, tool, corpus, index or schema lists what it affects, repeats those checks before promotion, and keeps a way back | BR18 | Each assistant release |
| CHANGE-2 | Retiring a component covers its data, access, retention and the people who depend on it | BR8 | Each retirement |

## Phase 1 results

**Acceptance:** Chathuranga Sudusinghe accepts Phase 1 by merging the pull request for issue #20 into `dev`. The results apply to commit `238d533`, whose checks passed on `dev` on 2026-12-19 in [run 50470609384](https://github.com/chathuranga-sudusinghe/vora-academic-intelligence-platform/actions/runs/50470609384).

| ID | Result | Evidence and limits |
| --- | --- | --- |
| REQ-1 | Pass | Each of the 25 [business requirements](../project-plan.md#business-requirements) has an origin and a check tied to a phase, a release or a gate. Phase 1 changed none of them |
| ARCH-1 | Pass | The Phase 1 choices have their reasons: the package (D2), uv (D11), the front end (D14, D39), and CI and its scanners in the [delivery pipelines](../project-plan.md#delivery-pipelines) |
| ADOPT-1 | Pass | Versions, exceptions, settings and evidence are in the [adoption record](framework-adoption.md). The [internal standard](framework-adoption.md#internal-standard) is reviewed, and the departures from its recommended defaults are accepted. The enabled Dependabot rule is identified and stays on. Checks that are still open are listed in that record |
| INT-1 | Inapplicable | Due in Phases 2 and 3. It was first due from Phase 1, but the only route in Phase 1 is the health check. The records API, which is the contract between the two parts, starts in Phase 2 |
| INT-2 | Pass | Each CI run belongs to one commit, installs from the lock files, and prints the commit and tool versions. Container digests, schema, prompts and models do not exist yet |
| INT-3 | Pass | In that run, `uv audit` found no known vulnerability in 33 packages, and `npm audit` found none at any level. A vulnerability service that answers incompletely was not tested |

## How a phase uses this record

1. Each issue names the criteria it addresses.
2. The issue states the expected result before the check is run.
3. The pull request records the revision, conditions, result and limits as **pass**, **fail**, **unavailable** or **inapplicable**. Failed results are kept.
4. A phase is accepted only when its due criteria pass, or an exception records its reason, remaining risk, approval and expiry. No exception covers a critical check on access, writes or disclosure.

Depth follows risk. A small, reversible change needs focused checks; a change to access, writes, personal data or the model needs wider evidence. The status terms in [core §8.1](../governance/governance-core.md#81-status-terms) still apply to every claim.

## Decisions and the evidence they need

| Decision | Needs | If evidence is missing |
| --- | --- | --- |
| Start building a phase | REQ, ARCH, RISK and ADOPT criteria for its scope | Clarify the scope or design first |
| Accept input data or the corpus | DATA, RAG-1 and RAG-4 | Limit or stop the use |
| Accept a comparison | EXP and EVAL-1 | Treat the result as exploratory |
| Accept the assistant for its intended use | EVAL, GEN, RAG, AUTH and RISK criteria for the exact revision | Withhold acceptance |
| Release | REL-1 and INT | Hold the release |
| Deploy | Accepted intended use, the release, DEP-1 and RISK-3 | Hold or recover |
| Rely on the service | OPS over an agreed window | Limit exposure |

These are separate decisions. Accepting a release does not authorize a deployment, and a deployment does not show that the service can be relied on.

## Protected evaluation

The held-out questions and the later course presentations stay sealed until the candidate is fixed. The record names who opened them, when, for which candidate and what was seen. If a result influences a design choice, it becomes exploratory, and a new held-out set is needed for a confirming claim. See the [retrieval evaluation](../rag-plan.md#retrieval-evaluation).

## When to revisit

This selection is reviewed when the intended use, a capability, the data, a key dependency, the operating environment, the risks or the framework version changes.
