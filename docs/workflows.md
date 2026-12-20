# Workflows

This document describes how people will use Vora Academic Intelligence Platform (Vora AIP), step by step. The setting is [Vora University](university-profile.md), a simulated institution. It is the bridge between the [business requirements](project-plan.md#business-requirements) and the code: a screen, an API route or a table should serve one of these workflows. The routes are listed in the [system design](system-design.md#api-routes).

Status: PROPOSED and not built. A workflow becomes ACCEPTED only when Chathuranga Sudusinghe approves it, which is recorded in the issue that builds it.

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
| See the staff list, manage accounts and give access (W16) | No | With whole-university scope | No | No |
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
| W16 | Manage staff accounts and access | Administrator | BR6, BR7, D35 | 2 and 3; policy reviewers in 6 |
| W17 | Browse modules and presentations | Staff | BR7, BR22 | 2 and 3 |
| W18 | Register an institution | Authorized person of the institution, and the platform operator | BR6, BR7, BR22, D45 | After v1.0.0 |

```mermaid
flowchart LR
    SI["Sign in<br/>W1"] --> FS["Find a student<br/>W2"]
    SI --> DB["Dashboard<br/>W7"]
    SI --> MO["Browse modules<br/>W17"]
    SI --> MA["Manage staff access<br/>W16, administrator"]
    SI --> AS["Assistant<br/>W9, W10"]
    FS --> ED["Add, edit, record results<br/>W3 to W5"]
    FS --> DL["Delete<br/>W6, administrator"]
    DB --> EX["Export<br/>W8"]
    AS -->|"evidence missing"| ES["Person answers<br/>W11"]
    AS -->|"change proposed"| AP["Person approves<br/>W12"]
    AP --> CH["Change written once"]
    ED --> AU["Audit trail<br/>W13"]
    DL --> AU
    MO --> FS
    MA --> AU
    EX --> AU
    AS --> AU
    CH --> AU
```

## Rules for every workflow

1. After sign-in, the person, role and institution come from the session, never from the request.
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

1. The staff member opens the sign-in page of their institution. It shows the institution's name and asks for the user name and the password only (decision D36).
2. The server takes the institution from the deployment's settings or from the web address, checks the name and password within it, starts a new session and records the sign-in.
3. The session ends at sign-out, after 8 hours, or after 30 minutes without use.

**Refused:** an unknown institution, a wrong name, a wrong password, a password not set yet and an inactive account all give the same message. After 10 failures for one user name, or 100 from one network address, within 15 minutes, sign-in is refused until those 15 minutes are over, whether or not the account exists (D48). Open sessions continue. An inactive account cannot sign in, and deactivating an account ends its sessions.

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

**Refused:** an export of more than 50,000 rows (decision D37). It is refused, not cut short, and the message asks for a narrower filter.

### W17. Browse modules and presentations

1. The staff member opens the list of modules in their scope, grouped by faculty, with the presentations of each.
2. A presentation page shows its academic session, length, as-of day, assessments with type, due day and weight, and the number of online resources of each type.
3. From there they open its enrolments (W2) or its dashboard (W7).

These pages are read-only. Modules, presentations, assessments and resources come from the import.

**Refused:** a module outside the person's scope gives the same answer as one that does not exist. A person with no scope sees an empty list that says whom to ask.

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

The audit trail is written from Phase 2 (D46). The sign-in routes write its first events. Its screen comes with the `auditor` role.

### W16. Manage staff accounts and access

Only an administrator with whole-university scope can do this.

The first administrator comes from the registration of the institution (W18). Until that is built, a maintenance command adds the institution and its first administrator (see below).

**Invite a member of staff**

1. The administrator enters the user name, the full name, the role and the department, and the access: the whole institution or certain modules.
2. The server creates the account without a password, and an invitation. The invitation holds the address of the institution's sign-in page, the user name and a one-time set-up code. It is shown once.
3. The administrator gives the invitation to the person. After v1.0.0 the platform can also send it by email.
4. The person opens the address, enters the user name and the code, and chooses a password that nobody else knows. The password has at least 15 characters and is not a common one (D49). The code works once and for 24 hours at most. It cannot be used to sign in.
5. The person signs in and sees only what their role and access allow.

**Give access**

1. The administrator chooses the whole university or one module, a start date and an end date. Access to a module always has an end date. Whole-university access may have none.
2. The access starts and ends by itself, by the institution's own date. Both dates are included.

**Change or end access**

1. The administrator changes the end date, ends the access now, cancels access that has not started, changes the role, or makes the account inactive.
2. The change takes effect on the person's next request. An inactive account and a changed role also end the person's sessions.
3. Waiting questions and open proposals follow the person's new access ([staff scope](database-requirements.md#staff-scope)).
4. Ended and cancelled access is kept, with the time it ended, so that a later review can show who had access and when.

**Replace a forgotten password**

1. The administrator issues a new set-up code.
2. At once, the old password stops working, every older code is cancelled and the person's sessions end.

Making an account inactive also removes its password and cancels its codes. If the account is made active again, the person needs a new code.

**Name a policy reviewer** (from Phase 6): the administrator chooses a policy scope, a start date and an end date (W11). It is changed, ended and cancelled in the same way as access.

Every step is audited in the same transaction. Access that ends on its end date writes no new event, because the date was audited when it was set. The audit record names the account and the changed fields. For access and reviewer appointments it also holds the old and new scope and dates, so that a reviewer can see when access ended. It never holds a password or a code.

**Refused:**

- a change to the administrator's own role, access, account or reviewer appointment
- a change that would leave the institution without a usable administrator: an active administrator who has set a password and has current whole-university access with no end date
- an end date before the start date, or a second period that overlaps one for the same module, for the whole university, or for the same reviewer scope. Only the time the access really applied counts, so ended or cancelled access does not block a replacement
- a user name already used in the institution
- a set-up with a wrong, used, cancelled or expired code, an unknown user name or an inactive account. All give the same message. After 10 failures for one user name, or 100 from one network address, within 15 minutes, set-up is refused until those 15 minutes are over (D50)
- a change based on an old version of the account

**First administrator and recovery.** A maintenance command, run by Chathuranga Sudusinghe and never through a web page, covers the only two cases where an institution may have no usable administrator for a time:

- **First administrator.** It runs only when the institution has no administrator account. It creates one with whole-university access, no end date and a set-up code.
- **Recovery.** It runs only when no other usable administrator exists. It issues a new set-up code to an active administrator who has whole-university access with no end date.

Each ends when that person sets a password. The command uses its own database role, takes the same institution lock and writes its own audit event. No web route can skip the rule.

### W18. Register an institution

Decision D45. Built after v1.0.0.

1. An authorized person of the institution opens the registration page and enters the institution's name, the wanted web address, their own name and their official email address.
2. The server sends a message to that address. The application goes on only after the person confirms it.
3. The platform operator checks that the institution exists and that this person may act for it, then approves or refuses the application. No automatic rule can approve one.
4. On approval, the server creates the institution and the account of that person as its first administrator, in one transaction, and sends them an invitation as in W16.
5. The first administrator adds the departments and invites the other staff.

Until the approval there is only an application: no institution, no account and no access. The first sign-in of the authorized person is therefore possible only after a person has checked them, and only with the one-time code sent to the confirmed address. The decision records who decided, when and why, and applies to exactly the application that was shown. If the application changes, it needs a new decision.

**Refused:** a web address that is already taken, an email address that was not confirmed, a second decision on the same application, and repeated applications from one source. The page does not say which institutions use the platform.

Registration gives no right to use real data. No institutional data is used before the Phase 9 pilot gate, so a registered institution works with simulated data until then.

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
| Q1 | How many students passed, failed or withdrew in this presentation? Withdrawals are counted by final outcome | Enrolments, outcomes |
| Q2 | How does the pass rate compare between presentations of a module? The pass rate is Pass plus Distinction, divided by all enrolments with a known outcome, including withdrawals. The answer also shows how many outcomes are not known yet or missing in the source. With no known outcome, there is no rate | Enrolments, outcomes, presentations |
| Q3 | What is the average score for each type of assessment? | Results, assessments |
| Q4 | Which students have not submitted an assessment that is now due? | Enrolments, results, due days, as-of day |
| Q5 | Which students were active before and have stopped? The rule is stated in the answer: no activity for a set number of days, 10 at first ([source](university-data-practices.md#ideas-for-v100)) | Activity per enrolment, as-of day |
| Q6 | Which kinds of online resource are used most? | Activity summaries |
| Q7 | What are this student's results and recent activity? | One enrolment, results, daily activity |
| Q8 | How many students withdrew, and when? Withdrawals are counted by withdrawal day, up to the as-of day. The total can differ from Q1, and the answer says why. Days after the as-of day are not counted. Separately, a Withdrawn outcome may have no withdrawal day, and a withdrawal day may not match the outcome | Enrolments, registration and withdrawal days |
| Q9 | How are enrolments spread across regions or earlier education? | Enrolments, reference lists; small groups are hidden |

## Open questions

| Question | Recommendation | Needed before |
|---|---|---|
| May the person who asked for a change approve it? | No: two people | Phase 7 |
| Who confirms a provisional mark, and when? | An administrator, for a whole assessment at once. Imported marks stay `not stated in source` | Phase 2 schema |
| Who approves a result correction? | An administrator first. Add course leads later if needed | Phase 7 |
| How does a set-up code reach the person? | The administrator gives the invitation in person or through the institution's own channel. Email comes with W18 | Phase 2 sign-in |
| What is a department: a faculty, or a level below it? | A faculty, the table that exists now, until an institution needs both | Phase 2 invitations |
| Which service sends email, and what does it cost? | Chosen with a decision of its own | W18 |
| Which time zone decides the first and last day of access? | The institution's, stored with the institution | The `staff_access` migration |
| Who reads the audit trail before the `auditor` role exists? | Chathuranga Sudusinghe, directly in the database through the audit reviewer role, `vora_aip_audit_reviewer` (decided, D46) | Phase 2 |
