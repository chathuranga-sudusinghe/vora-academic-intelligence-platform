# Workflows

This document describes how people will use Vora Academic Intelligence Platform (Vora AIP), step by step. The setting is [Vora University](university-profile.md), a simulated institution. It is the bridge between the [business requirements](project-plan.md#business-requirements) and the code: a screen, an API route or a table should serve one of these workflows.

Status: PROPOSED and not built. Each workflow becomes ACCEPTED in the issue that builds it.

## Contents

- [Roles](#roles)
- [Overview](#overview)
- [Rules for every workflow](#rules-for-every-workflow)
- [Records workflows](#records-workflows)
- [Insight workflows](#insight-workflows)
- [Assistant workflows](#assistant-workflows)
- [Oversight and demo workflows](#oversight-and-demo-workflows)
- [Questions the assistant must answer](#questions-the-assistant-must-answer)
- [Open questions](#open-questions)

## Roles

| Action | `staff` | `administrator` | `auditor` (future) | Demo visitor |
|---|---|---|---|---|
| Read records and the dashboard, within scope | Yes | Yes | No | Invented data only |
| Add and edit student details shared by all modules | With whole-university scope | With whole-university scope | No | No |
| Add and edit enrolments and results, within scope | Yes | Yes | No | No |
| Delete results and enrolments, within scope | No | Yes | No | No |
| Delete students | No | With whole-university scope | No | No |
| Export to CSV | Yes | Yes | No | No |
| Ask the assistant | Yes | Yes | No | Yes, within limits |
| Approve a change proposed by the assistant | No (see [open questions](#open-questions)) | Yes | No | Simulation only |
| Answer an escalated policy question | If named as a reviewer | If named as a reviewer | No | No |
| See the staff list | No | Yes | No | No |
| Read the audit trail | No | No (see [open questions](#open-questions)) | Yes | No |

**Scope** (decision D35) decides which records a role applies to, for administrators too:

| Person | Scope |
|---|---|
| Module tutor or course lead | Only their own modules: the enrolments, results and activity in them, and the students enrolled in them |
| Student support officer | The whole university |
| Academic registry administrator | The whole university |

A tutor who opens a student sees only that student's enrolments in the tutor's own modules. A person with no scope sees no records. The same scope applies to lists, the dashboard, exports and the assistant.

The server checks the role and scope on every request. A hidden button is never the control.

## Overview

| ID | Workflow | Who | Requirements | Phase |
|---|---|---|---|---|
| W1 | Sign in and sign out | All staff | BR7 | 2 and 3 |
| W2 | Find a student | Staff | BR7, BR22 | 2 and 3 |
| W3 | Add a student or an enrolment | Staff | BR6, BR7 | 2 and 3 |
| W4 | Edit a record | Staff | BR6, BR7 | 2 and 3 |
| W5 | Record an assessment result | Staff | BR6, BR7 | 2 and 3 |
| W6 | Delete a record | Administrator | BR6, BR7, BR8 | 2 and 3 |
| W7 | Review the dashboard | Staff | BR7 | 3 |
| W8 | Export records | Staff | BR6, BR7, BR8, D35 | 3 |
| W9 | Ask a question about the data | Staff | BR1, BR3, BR24, BR25 | 5 |
| W10 | Ask a policy question | Staff | BR2, BR3 | 6 |
| W11 | Answer an escalated question | Reviewer | BR3, BR6 | 6 |
| W12 | Correct a result with the assistant | Staff and approver | BR4, BR5, BR6, BR24 | 7 |
| W13 | Review the audit trail | Auditor | BR6 | 9 |
| W14 | Try the public demo | Visitor | BR13, BR14, BR23 | v1.0.0 |
| W15 | Review at-risk insights | Student support | BR11, BR24 | 8 |

```mermaid
flowchart LR
    SI["Sign in<br/>W1"] --> FS["Find a student<br/>W2"]
    SI --> DB["Dashboard<br/>W7"]
    SI --> AS["Assistant<br/>W9, W10"]
    FS --> ED["Add, edit, record results<br/>W3 to W5"]
    FS --> DL["Delete<br/>W6, administrator"]
    DB --> EX["Export<br/>W8"]
    AS -->|"evidence missing"| ES["Person answers<br/>W11"]
    AS -->|"change proposed"| AP["Person approves<br/>W12"]
    AP --> CH["Change written once"]
    ED --> AU["Audit trail<br/>W13"]
    DL --> AU
    EX --> AU
    AS --> AU
    CH --> AU
```

## Rules for every workflow

1. The person, role and institution come from the signed-in session, never from the request body.
2. Every value is checked on the server. The message names the field and says what is wrong.
3. A record outside the person's scope gives the same answer as one that does not exist.
4. Every change is saved completely or not at all, and is audited in the same transaction.
5. An edit is refused if the record changed after the person opened it. The current values are shown.
6. If the database is busy, the page says that nothing was saved. If the outcome is unknown, it says that instead and asks the person to check.
7. A retried request never makes a second change.
8. Waiting and saved work follows the person's current access. If access to a module ends, questions, answers and proposals about it are no longer shown or run ([staff scope](database-requirements.md#staff-scope)).
9. Before a person sends a request to the assistant, the page says what is stored: the request, its answer and its processing state, including any draft proposal.

## Records workflows

### W1. Sign in and sign out

1. The staff member enters a user name and password.
2. The server checks them, starts a new session and records the sign-in.
3. The session ends at sign-out, after 8 hours, or after 30 minutes without use.

**Refused:** a wrong name and a wrong password give the same message. Repeated failures are slowed down. An inactive account cannot sign in, and deactivating an account ends its sessions.

### W2. Find a student

1. The staff member searches by student number, or filters by module, presentation, outcome or region.
2. The list shows matching enrolments in pages, in a fixed order.
3. The student page shows the student's enrolments. The enrolment page shows its results and a summary of online activity.

**Refused:** a badly formed filter is reported, not ignored. A search with no match says so.

### W3. Add a student or an enrolment

1. For a new student, a staff member with whole-university scope enters the student details and the first enrolment together.
2. For an existing student, the staff member adds another enrolment, in a module within their scope. A tutor can do this only for a student already in their scope. For any other student number, the message is the same whether or not the student exists: contact the Academic Registry.
3. The server saves the student, the enrolment and the registration day in one transaction.

**Refused:** a student number that cannot be used (the message does not say who has it), a second enrolment in the same presentation, or a value that is not in the reference list.

### W4. Edit a record

1. The staff member opens an enrolment and changes the allowed fields. Student details shared by all modules are changed only by staff with whole-university scope.
2. The server compares the version the person opened with the current one, then saves.

**Refused:** an edit based on an old version. The student and the presentation of an enrolment never change; a wrong one is deleted and added again. Saving without a change writes nothing.

### W5. Record an assessment result

1. The staff member opens an enrolment and chooses an assessment from the same presentation that has no result yet.
2. They enter the submission day and the score. An empty score means "not recorded" and is never stored as 0.
3. The server saves the result. A new result is `provisional` until it is confirmed. An existing result is changed through W4's version check, with a reason, and its earlier value is kept.

**Refused:** a score outside 0 to 100, an assessment from another presentation, or a second result for the same assessment.

### W6. Delete a record

1. An administrator chooses a result, an enrolment or a student.
2. The page shows what will go with it: for a result, the number of history entries; for an enrolment, the number of results, history entries and activity records.
3. The administrator confirms.
4. In one transaction, the server locks the records in a fixed order, counts again, deletes, updates the activity summaries and writes the audit record with the counts.

**Refused:** the counts changed after the page was shown, or the student still has enrolments. Nothing is deleted.

## Insight workflows

### W7. Review the dashboard

1. The staff member opens the dashboard for the whole scope or for one presentation.
2. It shows the number of students, enrolments and results, the outcomes, online activity by type, and the enrolments in each presentation.
3. Every chart has a table alternative. Activity and results stop at the as-of day, which is shown. Scores are the current values for work submitted by that day. Outcomes are shown as end-of-presentation outcomes.

**Failure:** a panel that cannot be loaded says so. It never shows 0 in place of a failure.

### W8. Export records

1. The staff member exports enrolments or a dashboard table as CSV, with the filters in use.
2. The server keeps only records in the person's current scope, checks the size, writes fixed columns and records the export in the audit trail.

**Refused:** an export above the row limit. It is refused, not cut short.

## Assistant workflows

The detailed design is in the [assistant workflow](project-plan.md#assistant-workflow-and-approvals) and the [RAG plan](rag-plan.md).

### W9. Ask a question about the data

1. The staff member sees that this is an AI system, then asks a question in plain English.
2. The server stores the question on the request queue and confirms that it was received.
3. The assistant worker chooses named read tools and reads the records within the person's scope.
4. The answer shows the figures, the data source and the as-of day. Figures without an as-of day, such as final outcomes, are labelled as such. An answer about a student carries the staff-review notice.

**Other outcomes:** an unclear question gets a clarifying question. One outside the person's scope, or that no tool can answer, is declined. If the model is unavailable, the question waits in the queue with a notice, and expires if it passes its deadline. Records pages keep working.

### W10. Ask a policy question

1. The staff member asks about a policy of Vora University (simulated).
2. The assistant searches the policies that are in force and in the person's scope.
3. It checks that the passages are enough, drafts the answer from them only, and checks each claim.
4. The answer cites each document, section, version and effective date.

**Other outcomes:** with missing or conflicting evidence, the assistant offers to send the question to a reviewer. The staff member sees the exact text, with student identifiers removed, and confirms before it is sent (W11). With no reviewer, the assistant names the responsible office.

### W11. Answer an escalated question

1. A reviewer named for the policy's scope (the whole university or one faculty) opens the review queue. They see the question text, but no student records.
2. They answer, point to an approved source, or close the question as unanswerable.
3. The staff member sees the reply, labelled as coming from that person.

**Expiry:** an unanswered escalation expires after a set time, and the staff member is told.

### W12. Correct a result with the assistant

Example: a tutor finds that a score of 58 was entered as 85.

1. The tutor asks the assistant to correct the score and gives the reason.
2. The assistant reads the current result and prepares a proposal. Nothing is written.
3. The proposal fixes the student, the assessment, the old score, the new score, the reason and the record version.
4. The approver opens the approval queue and sees the exact change and its evidence.
5. The approver approves or rejects it.
6. After approval, the executor worker checks again: the current access of both the tutor and the approver, the expiry and the record version.
7. It writes the new score, the audit record and a receipt in one transaction.
8. The tutor sees the final outcome.

**Every proposal ends in one outcome:** executed, rejected, expired, invalidated (the record changed first) or execution failed.

## Oversight and demo workflows

### W13. Review the audit trail

1. The auditor filters by person, record, event or time.
2. The trail shows who did what, when, and the outcome. It shows the fields that changed, not their values.

The audit trail is written from Phase 2. Its screen comes with the `auditor` role.

### W14. Try the public demo

1. A visitor chooses **Demo**, passes a bot check and starts a short session without an account.
2. Every screen says that Vora University and its data are simulated.
3. The visitor browses invented records and asks the assistant data and policy questions, within limits.
4. The session ends, and the visitor's own rows are deleted.

### W15. Review at-risk insights

1. A student support officer opens a list of students who may need help, with the reasons.
2. They check the evidence, then agree, disagree or override. The decision is stored with the flag, the model version, the reviewer, the reason and the time.

The platform contacts no one and decides nothing. This workflow starts as a prototype, after the legal assessment (decision D27).

## Questions the assistant must answer

These are the starting points for the data questions in the Phase 5 question set. The database must hold what each one needs.

| # | Question | Data needed |
|---|---|---|
| Q1 | How many students passed, failed or withdrew in this presentation? | Enrolments, outcomes |
| Q2 | How does the pass rate compare between presentations of a module? The pass rate is Pass plus Distinction, divided by all enrolments with a known outcome, including withdrawals. The answer also shows how many outcomes are not known yet or missing in the source. With no known outcome, there is no rate | Enrolments, outcomes, presentations |
| Q3 | What is the average score for each type of assessment? | Results, assessments |
| Q4 | Which students have not submitted an assessment that is now due? | Enrolments, results, due days, as-of day |
| Q5 | Which students were active before and have stopped? The rule is stated in the answer: no activity for a set number of days, 10 at first ([source](university-data-practices.md#ideas-for-v100)) | Activity per enrolment, as-of day |
| Q6 | Which kinds of online resource are used most? | Activity summaries |
| Q7 | What are this student's results and recent activity? | One enrolment, results, daily activity |
| Q8 | How many students withdrew, and when? | Enrolments, registration and withdrawal days |
| Q9 | How are enrolments spread across regions or earlier education? | Enrolments, reference lists; small groups are hidden |

## Open questions

| Question | Recommendation | Needed before |
|---|---|---|
| May the person who asked for a change approve it? | No: two people | Phase 7 |
| Who confirms a provisional mark, and when? | An administrator, for a whole assessment at once. Imported marks stay `not stated in source` | Phase 2 schema |
| Who approves a result correction? | An administrator first. Add course leads later if needed | Phase 7 |
| Who reads the audit trail before the `auditor` role exists? | Chathuranga Sudusinghe, directly in the database through the audit reviewer role | Phase 2 |
