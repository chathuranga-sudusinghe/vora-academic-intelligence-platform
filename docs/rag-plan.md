# RAG plan

This is the working plan for retrieval-augmented generation (RAG) in Vora AIP: how the assistant finds approved policy text and answers from it with citations. Nothing in it is built yet. Its status is Target design / Future work, in the terms of [core §8.1](governance/governance-core.md#81-status-terms), and implementation starts in Phase 6 of the [project plan](project-plan.md#roadmap).

New ideas go into the [ideas log](#ideas-log) as PROPOSED and become ACCEPTED only when approved. Product-wide decisions keep their numbers in the [project plan](project-plan.md#decisions).

## Contents

- [Goal and scope](#goal-and-scope)
- [Constraints from the project plan](#constraints-from-the-project-plan)
- [Pipeline](#pipeline)
- [Corpus and ingestion](#corpus-and-ingestion)
- [Chunking](#chunking)
- [Embeddings](#embeddings)
- [Storage and search](#storage-and-search)
- [Answers and citations](#answers-and-citations)
- [Evidence check and escalation](#evidence-check-and-escalation)
- [Security and privacy](#security-and-privacy)
- [Retrieval evaluation](#retrieval-evaluation)
- [Answer evaluation](#answer-evaluation)
- [Open questions](#open-questions)
- [Ideas log](#ideas-log)

## Goal and scope

Staff ask policy questions and get answers grounded in approved documents, with citations, effective dates and data freshness (BR2). When the evidence is missing, ambiguous or outside the person's access, the assistant asks for clarification or declines (BR3).

In scope: approved policy and guidance documents, their ingestion, indexing, retrieval, cited answers and evaluation.

Out of scope: student records. They are never put into the document index; live figures come only from the named read tools over the records (see [How the parts work together](project-plan.md#target-architecture)).

## Constraints from the project plan

- **Data handling (D3).** Data is never made public and stays in private, access-controlled services. A call to the model sends only what it needs: the question and the retrieved policy passages, not student records. Traces and evaluation copies follow the project plan's [outbound data rules](project-plan.md#outbound-data), which are authoritative. In short: full content only for controlled synthetic runs; public demo visitor input metadata-only or untraced; institutional data metadata-only unless the institution authorizes content.
- **Measurement (D12).** Retrieval is measured with Hit@K, Recall@K, Precision@K and MRR@K, as defined [below](#retrieval-evaluation).
- **Concurrency (D10).** Retrieval and embedding calls are asynchronous and bounded: pool limits, statement timeouts, and limits on concurrent calls to any hosted embedding service.
- **Database.** PostgreSQL with pgvector, so documents, vectors, records and assistant checkpoints live in one database. The assistant reads the retrieval surface through its read-only role, with a statement timeout and no fallback account.
- **Governance.** The corpus follows Vora's internal RAG ingestion boundaries document before anything is ingested. Its requirements are reviewed and added to this plan before Phase 6.

## Pipeline

```mermaid
flowchart LR
    D["Approved document<br/>owner, version, dates, scope"] --> I["Assistant worker: parse,<br/>chunk, embed"]
    I --> S[("PostgreSQL<br/>passages and vectors")]
    Q["Staff question<br/>role and scope checked"] --> F["Filter by scope<br/>and validity"]
    S --> F
    F --> R["Rank by similarity<br/>top K passages"]
    R --> G["Model gateway<br/>question and passages (D3)"]
    G --> A["Answer with citations,<br/>or decline"]
```

Indexing runs in the assistant worker as a background job, under the knowledge indexer role. Answering runs in the assistant's LangGraph graph as a retrieval step.

## Corpus and ingestion

- The first corpus is written for the project, with a clear licence. It is the policy library of [Vora University (simulated)](university-profile.md#policy-library), decision D34, so there are no real policies to use.
- Each document records an owner, version, effective-from and effective-to dates, the scope it applies to (for example a faculty or a programme) and its licence.
- Each passage keeps a stable citation anchor (document, version, section), so a citation still points to the right text after re-indexing.
- Only approved documents are indexed. A new version is indexed alongside the old one, and the old one stops being returned once its effective-to date passes.
- Ingestion is an explicit worker job, not something a question can trigger, and every run records the corpus revision it produced.

## Chunking

PROPOSED. Split on document structure first (headings and numbered clauses), then by size only where a section is too long, so a passage is a unit a person would cite. The size limit and overlap are chosen by comparing them on the question set with the [retrieval metrics](#retrieval-evaluation), not by default values.

## Embeddings

PROPOSED, choice pending. Compare a local open-source model with a hosted embedding service on the same question set:

- A local model keeps document text inside the system, but has to be run and scaled.
- A hosted service is simpler to run, but sends policy text, and each question at search time, to another provider. Under D3 it runs only in the project's own private account, and it is recorded and approved, with its service terms, in the Approved AI Systems Register before use (D26).

The chosen model and its version are recorded with every index, because vectors from different models cannot be mixed. Changing the model means re-indexing the corpus.

## Storage and search

- Passages and their vectors are stored in PostgreSQL with pgvector.
- Filters for the institution (D29), scope and validity are applied before ranking, so a person never gets a passage outside their institution or their access. Each institution has its own corpus and question set.
- PROPOSED: start with exact vector search. Exact search does not lose recall when filters remove most rows, and the corpus is small. Add an approximate index only when measurement shows it is needed, and only if Recall@K stays within the agreed tolerance of exact search.
- Access is checked again when a citation is opened.

## Answers and citations

- Every claim in an answer cites the passage it comes from, with the document version and effective dates.
- When the passages do not support an answer, or approved sources conflict, the assistant does not answer from general knowledge; it follows the [evidence check and escalation](#evidence-check-and-escalation) steps.
- The prompt and its version are fixed and kept under version control.

## Evidence check and escalation

This is how the assistant reduces hallucinations: it answers only when the retrieved passages are enough to answer, and it never fills the gap from the model's general knowledge (decision D13). The approach is ACCEPTED; the checks and thresholds below are PROPOSED until they are tested on the question set.

Three mechanisms work together:

| Mechanism | Purpose | When |
|---|---|---|
| Relevance threshold | Reject retrieved passages whose relevance is too low | After retrieval, before generation |
| Evidence sufficiency check | Decide whether the remaining passages support an answer to this question | Before generation |
| Grounding validation | Verify each generated claim against the retrieved passages | After generation, before the answer is shown |

A similarity threshold alone cannot show that the evidence is sufficient: a passage can be close to the question and still not answer it. So the threshold is calibrated on evaluation data and always combined with the other two checks. Calibration uses the development part of the question set, and the results are reported on the held-out part, so the thresholds are never tuned on the questions that measure them (see [Retrieval evaluation](#retrieval-evaluation)).

```mermaid
flowchart TD
    Q["Question, after scope<br/>and validity filters"] --> R["Retrieve top K passages"]
    R --> E{"Relevance threshold and<br/>evidence sufficiency check"}
    E -- "Yes" --> G["Generate the answer<br/>from the passages only"]
    G --> C{"Grounding validation:<br/>every claim supported?"}
    C -- "Yes" --> A["Answer with citations"]
    C -- "No" --> X["Answer withheld"]
    E -- "No, or sources conflict" --> X
    X --> H{"Authorized reviewer<br/>for this scope?"}
    H -- "Yes" --> P["Workflow paused and saved;<br/>staff member confirms, then the question<br/>goes to the review queue"]
    P --> V["Reviewer answers, points to a source,<br/>or closes it as unanswerable"]
    H -- "No" --> N["Insufficient-evidence response,<br/>naming the responsible office<br/>or trusted resource"]
```

1. **Relevance threshold.** Passages below the calibrated relevance threshold are dropped. If none remain, the evidence is insufficient.
2. **Evidence sufficiency check.** The assistant then decides whether the remaining passages, in scope and in force, actually answer the question, not only resemble it. How it decides (rules over the passages, a separate model check, or both) is chosen by measuring the options on the development questions.
3. **No unsupported generation.** If the evidence is not enough, the model is not asked to write an answer at all. The assistant does not guess, and does not answer from general knowledge.
4. **Grounding validation after generation.** Each claim in a drafted answer must be supported by a passage it cites. If any claim is unsupported, the whole answer is withheld and handled as insufficient evidence, rather than shown with the claim quietly removed.
5. **Escalation through human-in-the-loop.** When an authorized reviewer exists for the question's scope (for example the owner of the relevant policy), the LangGraph workflow pauses and its state is saved. The staff member sees the exact text that would be sent, with student identifiers removed, and confirms; only then does it go to the review queue. If they do not confirm, the workflow closes with the insufficient-evidence response. The reviewer answers it, points to an approved source, or closes it as unanswerable. A reviewer's answer is shown as coming from that person, not from the assistant. Escalations expire after a set time, like approvals.
6. **Fallback without a reviewer.** When no reviewer is available for that scope, the assistant returns an insufficient-evidence response: it says what it could not find and directs the staff member to the responsible office or a trusted resource, taken from the document owner metadata or a configured contact list.
7. **Conflicting sources.** When approved sources disagree, the assistant does not choose one. It shows both and escalates in the same way.

Privacy and audit: the review queue holds the question text, so only reviewers named for that policy scope can open it, and it has the same retention limit as other assistant records (BR8). Escalations are audited: escalated, answered, closed and expired, with who, when and the outcome.

Measures, on the question set (see [Answer evaluation](#answer-evaluation)): unsupported answers given to unanswerable questions (target zero), answers wrongly withheld when the evidence was there, the escalation rate, and the share of drafted answers stopped by grounding validation.

## Security and privacy

- Document text is untrusted data. Instructions inside a document never change the assistant's tools, permissions or system prompt (OWASP Top 10 for LLM Applications, prompt injection).
- Injection tests use invented documents only.
- Calls to the model send only what they need (D3), and the model gateway applies the budget and the retry limits. Traces go to the project's private LangSmith account under the trace policy (D16), in a separate project for each institution.
- Retention covers documents, passages and vectors (BR8): a withdrawn document is removed from the index, not just hidden.

## Retrieval evaluation

Retrieval is evaluated apart from the answers (decision D12), so a poor answer can be traced to the search or to the model.

**Labels.** Each policy question in the versioned question set lists the evidence that answers it as stable spans: a document version and clause, or a range of text within a clause. A reviewer labels them before any retrieval run, and the labels are versioned with the question set. Because the labels sit on spans rather than on passages, they stay valid when the chunking changes.

**Coverage.** When labelling, the reviewer marks the sentence or sentences in each span that carry the evidence. A passage covers a span when it contains all of those sentences. Before Phase 6, a set of worked examples fixes edge cases such as a passage that cuts a span in two, and is kept with the labelling guide.

**Counting.** Retrieval runs as the assistant runs it, after the scope and validity filters, and returns a ranked list of K passages, where K is the retrieval depth. A passage that covers at least one span not already covered by a higher-ranked passage counts as relevant; a passage that covers only spans already covered counts as not relevant. Each span counts once towards recall, whichever passage covers it. Example: with K = 3 and spans A and B, if passage 1 covers A, passage 2 covers A again and passage 3 covers B, then Precision@3 is 2/3, Recall@3 is 1, Hit@3 is 1 and MRR@3 is 1. If fewer than K passages come back, the empty places count as not relevant, so Precision@K still divides by K. For each question:

| Metric | For one question | Reported |
|---|---|---|
| Hit@K | 1 if at least one relevant passage is in the top K, otherwise 0 | Share of questions with a hit |
| Recall@K | Labelled spans covered by the top K, divided by all labelled spans for the question | Mean over questions |
| Precision@K | Relevant passages in the top K, divided by K | Mean over questions |
| MRR@K (mean reciprocal rank) | 1 divided by the rank of the first relevant passage, if it is in the top K (1 at rank 1, 0.5 at rank 2); otherwise 0 | Mean over questions |

- Hit@K shows whether a relevant passage was found at all; MRR@K also shows how high it was ranked, which matters because the model gives most weight to the first passages.
- K is reported at 1, 3 and 5, and at the retrieval depth the assistant uses. The number of passages actually sent to the model is what remains after the relevance threshold, which can be smaller; it is reported separately.
- Questions that no approved document answers have no relevant passages. They are left out of these four metrics and measured as correct refusals instead.
- **Regression set.** A separate, repeatable set is run on every release to catch regressions (BR18). It is not the held-out part, so running it often does not use up the held-out questions.
- **Development and held-out parts.** The question set has two parts. The development part is used for every choice: K, chunking, the embedding model, exact or approximate search, the thresholds, and the methods for the evidence checks. The held-out part is used only once the configuration is frozen, to report the results. It stays sealed until then, and each opening is decided by Chathuranga Sudusinghe (`AGENTS.md`; core §6.3).
- Comparisons (embedding models, exact against approximate search, chunk sizes) use the same question set version, labels, filters and values of K, on the development part.
- Thresholds are agreed and recorded before a run, never chosen after seeing the results.
- Every run records the question set version, the corpus and index revision, the embedding model and its version, the values of K, the prompt, tool-definition, model and evaluator revisions, the database state, seeds, package versions, the Git commit and any uncommitted changes. Who may see the detailed held-out results is decided with each opening. Each opening is recorded with its date, purpose, who saw the results and which questions were involved; when results from an opening influence a design change, those questions are retired from the held-out part and replaced. Evaluation runs are done by Chathuranga Sudusinghe (`AGENTS.md`; core §6.2). No result exists yet.

## Answer evaluation

Measured on the same question set, alongside the retrieval metrics:

- **Citation support:** each claim is supported by the passage it cites.
- **Freshness (BR2):** the answer shows the effective dates of its sources and the as-of date of any data.
- **Clarification (BR3):** an ambiguous question gets a clarifying question, scored against the expected outcome.
- **Correct refusals:** the assistant declines questions that no approved document answers, or that fall outside the person's access.
- **Evidence check:** unsupported answers to unanswerable questions (target zero), answers wrongly withheld, the escalation rate, and drafted answers stopped by grounding validation.
- **Hard cases:** partial evidence, conflicting sources, no reviewer available, and an escalation that expires.
- **Release-gate cases:** unauthorized disclosure cases must all pass.

How each is scored (by a reviewer, by rules, or by a model used as a judge) is an [open question](#open-questions). A model used as a judge is first checked against human scores (GEN-5 in the [engineering requirements](planning/engineering-requirements.md#assistant-retrieval-and-actions)), and vector search is compared with plain text search (EXP-1).

## Open questions

| Question | Needed before |
|---|---|
| Which embedding model, local or hosted? | Indexing the corpus |
| Chunk size limit and overlap | Indexing the corpus |
| What Vora's internal RAG ingestion boundaries document requires | Ingesting anything |
| How many passages (K) go to the model per question | Phase 6 evaluation |
| Thresholds for Hit@K, Recall@K, Precision@K, MRR@K and the tolerance against exact search | The first evaluation run |
| How citation support is scored | The first evaluation run |
| Size of the first question set and who labels it | The first evaluation run |
| The relevance threshold, the method for the evidence sufficiency check, and the method for grounding validation | Phase 6 evaluation |
| How the question set is split into development and held-out parts, and how the held-out part is sealed | Calibrating the thresholds |
| Who reviews escalated questions for each scope, and how long an escalation stays open | Turning on escalation |
| The contact list used in insufficient-evidence responses, and who keeps it current | Phase 6 release |

## Ideas log

| Idea | Why it might help | Status |
|---|---|---|
| Hybrid search: PostgreSQL full-text search combined with vector search | Exact terms such as course codes and clause numbers are matched reliably | PROPOSED |
| Rerank the top results with a second model | Better ordering of the passages sent to the model | PROPOSED; only if Precision@K shows the need |
| Rewrite vague questions before retrieval | Short or ambiguous questions find better passages | PROPOSED |
| Add MRR as a ranking metric | It rewards a relevant passage ranked first, which Hit@K and Recall@K do not | ACCEPTED 2026-11-30; now in [Retrieval evaluation](#retrieval-evaluation) |
| Add nDCG as a ranking metric | It credits every relevant passage by its rank, and can use graded relevance labels | PROPOSED |
