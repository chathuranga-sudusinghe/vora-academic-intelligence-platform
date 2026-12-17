# Vora University: simulated institution profile

**Vora University is not a real university.** It is a simulated institution created for Vora Academic Intelligence Platform (Vora AIP), so that the platform has one consistent organization to serve. It teaches no one, awards nothing and has no students, staff or premises. The name does not refer to any existing institution.

Status: the use of Vora University is ACCEPTED (decision D34 in the [project plan](project-plan.md#decisions)). The details below are PROPOSED. No data has been created or loaded.

## Contents

- [Why a simulated university](#why-a-simulated-university)
- [The university](#the-university)
- [Staff and access](#staff-and-access)
- [What is real and what is invented](#what-is-real-and-what-is-invented)
- [Two databases](#two-databases)
- [Time](#time)
- [Policy library](#policy-library)
- [Rules for using the name](#rules-for-using-the-name)
- [Open questions](#open-questions)

## Why a simulated university

No institution has agreed to a pilot (decision D4). A simulated one gives the workflows, the database, the policy library and the demo a shared setting, and lets every feature be shown from start to finish without anyone's private records.

It proves nothing about a real institution. Claims about saved time, better decisions or student outcomes still need a real pilot.

## The university

| Area | Description |
|---|---|
| Type | A medium-sized university that teaches mostly online |
| Teaching unit | A **module**, taught in one or more **presentations** (one run of a module with a start and a length in days) |
| Student record | A student has one **enrolment** for each presentation taken |
| Assessment | Tutor-marked assignments, computer-marked assignments and exams, each with a weight |
| Online learning | Each presentation has online resources. The number of clicks per student, resource and day is recorded |
| Outcome | Distinction, Pass, Fail or Withdrawn, or no outcome recorded yet |
| Faculties | Faculty of Science and Technology; Faculty of Social Sciences |
| Central offices | Academic Registry; Student Support; Data Protection and IT |

## Staff and access

All staff are invented.

| Staff member | Work | Platform role |
|---|---|---|
| Module tutor or course lead | Follows engagement and results in their own modules only (D35) | `staff` |
| Student support officer | Finds students who may need help across the university, and looks up policy | `staff` |
| Academic registry administrator | Corrects records, deletes records, sees the staff list | `administrator` |
| Data protection and IT officer | Reviews the audit trail and access | `auditor` (future) |

What each role can do is set out in the [workflows](workflows.md#roles). Demonstration passwords are never written in the repository.

## What is real and what is invented

| Content | Origin |
|---|---|
| Modules, presentations, assessments, students, enrolments, results and online activity in the main database | The Open University Learning Analytics Dataset (OULAD): real, anonymised, historical Open University data, CC BY 4.0 |
| Vora University, its faculties, offices, staff, accounts and policies | Invented |
| The link between each OULAD module and a Vora University faculty | Invented. It is stored as Vora University data, and the source values are not changed |
| Everything in the demo database | Invented |

The OULAD records come from the Open University, not from Vora University. Vora AIP is not connected with, or endorsed by, the Open University. Any page, report or result that uses OULAD data credits the source and says that it is loaded into a simulated institution. The attribution is in the [README](../README.md#license).

No one tries to identify a person in the dataset, and it is never combined with other data for that purpose.

## Two databases

| | Main database | Demo database |
|---|---|---|
| Used by | Signed-in staff accounts, development and evaluation | Visitors to the [public demo](project-plan.md#public-demo) |
| Institution | Vora University | Vora University |
| Records | OULAD | Invented only |
| Policies | The Vora University policy library | A copy of the same library |
| Path between them | None | None |

Automated tests use their own invented records. Isolation tests also add a second invented institution, so that they can show that one institution never sees the other's data (BR22).

## Time

OULAD gives dates as a number of days from the start of a presentation: day 0 is the start, and a negative day is before it. It is also historical, so "this month" has no meaning against today's date.

- Every presentation has an **as-of day**: the day up to which the platform treats its data as known.
- Screens and answers about engagement use the as-of day and show it.
- Records after the as-of day are not used for engagement questions or at-risk insights.
- Sign-in times, audit records and approvals use real time.

## Policy library

The policies are written for the project, so that policy questions have approved sources to cite. The first set covers:

| Policy | Example question |
|---|---|
| Assessment extensions | "Who can approve an extension after the deadline?" |
| Resits and repeat attempts | "How many attempts does a student have?" |
| Withdrawal from a module | "What happens to submitted work when a student withdraws?" |
| Student support referral | "When should a tutor refer a student to Student Support?" |
| Correcting an academic record | "What evidence is needed to correct a score?" |
| Use of student data | "Who may see a student's activity data?" |

Each has an owner office, a version, effective dates, a scope (the whole university or one faculty) and a licence. At least one has an older version, and at least one question has no answer in the library, so that dates and refusals can be tested. The ingestion rules are in the [RAG plan](rag-plan.md#corpus-and-ingestion).

The policies are examples, not legal or academic advice, and are not copied from a real university's policies.

## Rules for using the name

- Use "Vora University (simulated)" on first use in a document, and in the label on every demo screen.
- Never present it as a customer, partner or pilot institution.
- Never use it to offer courses, qualifications or student services.
- A real pilot institution would be a separate institution in the database, never an edit of Vora University.

A web search on 2026-12-17 found no institution with this name. That is not a trademark or company-name check.

## Open questions

| Question | Needed before |
|---|---|
| The as-of day for each presentation: fixed in the data, or chosen by an administrator | Phase 2 schema |
| Which faculty each OULAD module is linked to | Phase 2 import |
| Who approves a result correction: an administrator only, or also the course lead | Phase 7 |
| The wording of the first policies | Phase 6 |
