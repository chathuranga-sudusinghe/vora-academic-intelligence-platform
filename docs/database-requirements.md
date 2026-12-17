# Database requirements

This document states what the PostgreSQL database of Vora Academic Intelligence Platform (Vora AIP) must store, protect and prove. It is written before the schema, so that Phase 2 can be built and checked against it. The ideas it takes from real universities and education standards are in the [university data practices](university-data-practices.md). The institution is [Vora University](university-profile.md), which is simulated, and the uses of the data are in the [workflows](workflows.md).

Status: PROPOSED. No database exists yet. Table and column names are the intended ones, and the migrations fix them. The general [application design rules](project-plan.md#application-design-rules) and [database roles](project-plan.md#database-roles) are in the project plan and apply here.

## Contents

- [Requirements](#requirements)
- [Data sources](#data-sources)
- [Model overview](#model-overview)
- [Tables](#tables)
- [Keys and integrity](#keys-and-integrity)
- [Staff scope](#staff-scope)
- [Sensitive fields](#sensitive-fields)
- [Reporting views](#reporting-views)
- [Audit](#audit)
- [Transactions](#transactions)
- [Import](#import)
- [Size and performance](#size-and-performance)
- [Build order](#build-order)
- [Open questions](#open-questions)

## Requirements

| ID | The database must | Serves | Checked by |
|---|---|---|---|
| DB1 | Hold every OULAD course, assessment, student, enrolment, result, resource and activity row, without losing or changing a value | D8, DATA-2 | Counts, keys and totals against the source files |
| DB2 | Keep missing values visible as missing | DATA-2 | Counts of missing values per column against the source |
| DB3 | Refuse data that breaks a rule, even when the application has a fault | W3 to W6 | Tests that try to insert bad rows |
| DB4 | Keep each institution's rows apart | D29, BR22 | Tests with two institutions and the real roles |
| DB5 | Give each service only the rights it needs | BR7 | Grant checks and tests that must be refused |
| DB6 | Record who changed what, and when | BR6 | A test for each audited event |
| DB7 | Prevent lost edits and repeated changes | W4, W12 | Tests with two sessions at the same time |
| DB8 | Answer the [assistant's questions](workflows.md#questions-the-assistant-must-answer) within 100 rows and 5 seconds | BR1 | Timed queries on the full dataset |
| DB9 | Limit and delete data by age and by institution | BR8 | A deletion test for each store |
| DB10 | Be built again from nothing with the same result | INT-2 | Two builds compared |
| DB11 | Limit each member of staff to their scope: own modules, or the whole institution | D35, BR7 | Tests with a tutor, a support officer and a person with no scope, on every page, export, view and read tool. Access removed while work is waiting, running and finished, before an earlier conversation turn is reused, and before a request is retried |
| DB12 | Show whether a mark is provisional, confirmed or not stated in the source, and keep every earlier value with the reason for the change, for as long as the result exists | W5, W12 | Tests that a change adds a history row, that a changed mark needs a reason, and that no imported mark is shown as confirmed |
| DB13 | Keep "known", "not known yet" and "missing in the source" apart | Q1, Q8 | Tests for each state, and counts after import |
| DB14 | Have a data dictionary entry for every column | DATA-3 | A check that compares the dictionary with the schema |
| DB15 | Run named quality checks after each import and store the results | DATA-2 | A run with deliberately bad invented data |
| DB16 | Give staff access for a period, and end it without manual work | D35, BR7 | Tests on the first day, the last day and the day after, including a follow-up question and a retried request after the period ends |
| DB17 | Link each presentation to an academic session | Q2 | Counts per session after import |

DB12 to DB17 come from the [university data practices](university-data-practices.md).

## Data sources

| Source | Loaded into | When |
|---|---|---|
| OULAD, seven CSV files (CC BY 4.0) | Main database | Phase 2, by the importer |
| Vora University (simulated) profile: institution, faculties, module links, staff | Main and demo databases | Phase 2 |
| Generated invented records, from a fixed seed | Demo database | Before the demo gate |
| Small invented records | Test databases only | With each test |
| Vora University (simulated) policies, written for the project | Main and demo databases | Phase 6 |

## Model overview

```mermaid
erDiagram
    institutions ||--o{ faculties : has
    institutions ||--o{ staff : employs
    faculties ||--o{ modules : teaches
    modules ||--o{ presentations : "runs as"
    presentations ||--o{ assessments : sets
    presentations ||--o{ resources : offers
    presentations ||--o{ enrolments : receives
    students ||--o{ enrolments : makes
    enrolments ||--o{ assessment_results : earns
    assessments ||--o{ assessment_results : "is marked in"
    enrolments ||--o{ activity_records : produces
    resources ||--o{ activity_records : "is used in"
    staff ||--o{ staff_sessions : opens
    staff ||--o{ staff_access : "is given"
    staff ||--o{ audit_events : causes
```

Reference lists and derived tables are left out of the diagram.

## Tables

Every table that holds institution data also has `institution_id`. It is not repeated below. "Source" names the OULAD file, or "project" for data the project creates.

### Institution and staff

| Table | One row is | Main columns | Source |
|---|---|---|---|
| `institutions` | One institution | `name`, `is_simulated`, `is_active` | Project |
| `faculties` | One faculty | `name` | Project |
| `staff` | One staff account | `username`, `password_hash`, `full_name`, `role`, `is_active`, `row_version` | Project |
| `staff_access` | One scope given to one person | `staff_id`, `scope_type` (institution or module), the module where it applies, and the start and end of the period | Project |
| `staff_sessions` | One signed-in browser | `session_hash`, `staff_id`, `signed_in_at`, `last_seen_at`, `ended_at` | Project |

### Courses

| Table | One row is | Main columns | Source |
|---|---|---|---|
| `modules` | One module | `module_code`, `faculty_id` | `courses.csv`; the faculty is project data |
| `academic_sessions` | One teaching period | `name`, `start_month`, `start_year` | The year and letter in `code_presentation` |
| `presentations` | One run of a module | `module_id`, `academic_session_id`, `presentation_code`, `length_days`, `as_of_day` | `courses.csv`; the as-of day is project data |
| `assessments` | One assessment of a presentation | `source_assessment_id`, `assessment_type_id`, `due_day` (may be missing), `weight` | `assessments.csv` |
| `resources` | One online resource of a presentation | `source_site_id`, `activity_type_id`, `week_from`, `week_to` (both may be missing) | `vle.csv` |

### Students

| Table | One row is | Main columns | Source |
|---|---|---|---|
| `students` | One person | `student_number`, `gender_id`, `has_disability`, `row_version` | `studentInfo.csv` |
| `enrolments` | One student in one presentation | `student_id`, `presentation_id`, `age_band_id`, `region_id`, `education_level_id`, `deprivation_band_id` (may be missing), `previous_attempts`, `studied_credits`, `outcome_id`, `outcome_state` (known, not known yet, or missing in the source), `registration_day`, `withdrawal_day` (both may be missing), `row_version` | `studentInfo.csv` and `studentRegistration.csv` |
| `assessment_results` | One result of one enrolment | `enrolment_id`, `assessment_id`, `submitted_day`, `is_banked` (carried over from an earlier presentation), `score` (may be missing), `status` (provisional, confirmed, or not stated in source), `row_version` | `studentAssessment.csv`; the status is project data |
| `assessment_result_history` | One change to a result | `result_id`, old and new values, `reason`, `changed_by`, `changed_at` | Project |
| `activity_records` | Clicks by one enrolment on one resource on one day | `enrolment_id`, `resource_id`, `activity_day`, `clicks` | `studentVle.csv` |

OULAD describes region, earlier education and deprivation band as they were for that presentation, so they are stored with the enrolment. Two enrolments of one student may have different values, and both are kept.

The registration file has one row for each enrolment, so its two days are columns of `enrolments`, not a separate table. The importer stops if this is not true.

### Reference lists

`genders`, `regions`, `education_levels`, `age_bands`, `deprivation_bands`, `outcomes`, `assessment_types` and `activity_types`. Each has a short key, a unique label and a display order. They hold labels only, are shared by all institutions, and are read-only for every runtime role.

### Derived tables

| Table | One row is | Used for |
|---|---|---|
| `activity_by_type_day` | Total clicks and records for one presentation, activity type and day | Dashboard (W7), Q6 |
| `activity_by_enrolment_day` | Total clicks and records for one enrolment and day | Q5, Q7; at-risk insights |

Both keep the day, so a total can stop at any as-of day, including one in the middle of a week. Weekly figures are added up from the days. Both can be rebuilt from `activity_records` at any time. When an enrolment is deleted, its rows and the totals of its presentation are updated in the same transaction.

### Operation

| Table | One row is | Phase |
|---|---|---|
| `audit_events` | One audited event | 2 |
| `import_runs` | One import: source file checksums, importer version, counts, result | 2 |
| `data_quality_results` | One quality check in one import | 2 |
| `idempotency_keys` | One request that must not run twice, and its first result | 2 |

### Assistant

These are added by the phase that needs them. Their rules are in the [assistant workflow](project-plan.md#assistant-workflow-and-approvals), the [work queue](project-plan.md#model-call-resilience-and-work-queue) and the [RAG plan](rag-plan.md).

| Group | Holds | Phase |
|---|---|---|
| Conversations and messages | The question, the answer, its sources and its status | 5 |
| Request queue | Jobs with deadline, priority, claim, lease and attempts | 5 |
| Checkpoints | Workflow state, created and managed by LangGraph | 5 |
| Policy documents, versions and passages | Text, owner, dates, scope, licence, citation anchor and embedding | 6 |
| Policy reviewers | Who may answer questions for a policy scope (the whole university or one faculty), with start and end dates | 6 |
| Escalations | The question with student identifiers removed, the policy scope, the reviewer, the reply and the expiry | 6 |
| Proposals, approvals and receipts | The frozen change, the decision and the proof that it ran once | 7 |
| At-risk flags and reviews | The flag, its reasons, model version and as-of day; the reviewer, the decision (agree, disagree or override), the reason and the time | 8 |

**Policy scope.** Every member of staff may read policies for the whole university. A faculty policy is open to staff with a module in that faculty and to staff with whole-university scope. Being a reviewer gives access to the questions sent for that policy scope, and to no student records.

## Keys and integrity

- **Generated keys.** Each table has its own generated key. A source key, such as the student number, is kept in its own column and is unique within the institution.
- **Institution in every link.** Links between institution tables include `institution_id`, so a row can never point to another institution's row.
- **One enrolment per presentation.** Student and presentation are unique together.
- **One result per assessment.** Enrolment and assessment are unique together.
- **Same presentation.** `assessment_results` and `activity_records` also store `presentation_id`, and it is part of both of their links. The database itself then refuses a result or activity from a different presentation.
- **Value checks.** Scores and weights are 0 to 100. Clicks, credits, attempts and lengths are not negative. `last_seen_at` is not before `signed_in_at`.
- **Exact types.** Scores and weights are exact decimals, never floating point. Days relative to a presentation are whole numbers and may be negative. Real times are stored with a time zone.
- **Repeated activity rows.** The source has more than one row for the same student, resource and day. All are kept under a generated key.
- **Deletes.** Deleting a result removes its history. Deleting an enrolment removes its results, their history and its activity. A student, module, presentation, assessment or resource that is still in use cannot be deleted. A staff account is made inactive, never deleted, so the audit trail keeps its meaning.

## Staff scope

Decision D35. `staff_access` holds each person's scope. A tutor has one row per module, and support and registry staff have one row for the institution. No row means no records.

- A scope on a module covers all its presentations, with their enrolments, results and activity.
- A student is visible to a tutor only through an enrolment in one of the tutor's modules. Enrolments in other modules stay hidden.
- The person is read from the signed-in session, or from the job created in that session. It is never taken from the request or from the model.
- **Saved work never widens access.** A job records the scope the person had when they asked. That is an upper limit. What the job may use is the part that is still in the person's current scope.
- **Current scope is checked at every step:** before a worker reads records, before an answer or proposal is published, each time a saved answer, reviewer reply, proposal or receipt is opened, and before an approved change runs. For a change, both the person who asked and the approver are checked.
- **Reused content is checked too.** An earlier conversation turn is sent to the model only if every module its answer used is still in the person's current scope. A retried request returns its stored first result only if that result is still in scope. Otherwise the reply says only that the request was already handled, and nothing runs again.
- Each saved answer records the modules it used. If any of them is no longer in the reader's scope, the answer is withheld and the page says why.
- An account that is made inactive has no scope. Its waiting questions are closed, and its open proposals are invalidated.
- The assistant's read tools apply the scope of the person who asked. Dashboard totals and group counts cover that scope only.
- A change to a person's scope takes effect on their next request and is audited.
- Row security enforces the scope as well as the institution, so a missing filter in the code cannot show another module's records. The policy design is PROPOSED. Its result is a Phase 2 acceptance check with the real runtime roles, for reads, writes, views and exports, and for read tools from Phase 5.
- **Shared student facts.** The `students` row serves every module, so only people with whole-university scope add or edit it, and only an administrator with that scope deletes it. Being an administrator does not replace a scope. A tutor edits only the enrolments and results in their own modules.

## Sensitive fields

The records are about people, even though the dataset is anonymised. They are handled as a real institution's would be.

| Field | Rule |
|---|---|
| `has_disability` | Health-related. Shown only on the student page to staff who need it. Never given to the assistant, and not in exports |
| `deprivation_band`, `gender`, `region`, `age_band`, `education_level` | The assistant sees them only as counts over groups, and small groups are hidden |
| `student_number` | Shown to staff within scope. Replaced by a placeholder before any text goes to the model ([outbound data](project-plan.md#outbound-data)) |
| `password_hash`, `session_hash` | Readable only by the web runtime role. Never in a view, export, log or audit record |
| `assessment_result_history` | Holds old and new scores. Read only by administrators, within scope, and never by the assistant |
| `score`, `outcome` | Never written to logs or audit records |

Using a sensitive field for a fairness check in Phase 8 is a separate decision.

## Reporting views

The assistant reads named views only, never the tables. Each view keeps row security and returns only the fields listed here.

| View | Answers | Fields | Stops at the as-of day |
|---|---|---|---|
| `report_presentation_outcomes` | Q1, Q2 | Module, presentation, session, outcome, outcome state, number of enrolments | No: outcomes have no date, and the answer says that they are end-of-presentation outcomes |
| `report_withdrawals` | Q8 | Module, presentation, withdrawal day, number of enrolments | Yes, by withdrawal day |
| `report_assessment_scores` | Q3 | Module, presentation, assessment type, number of results, average score, mark status | Yes, by submission day |
| `report_missing_submissions` | Q4 | Module, presentation, student number, assessment, due day | Yes, by due day and submission day |
| `report_engagement_daily` | Q5, Q7 | Module, presentation, student number, day, clicks | Yes, by activity day |
| `report_activity_by_type` | Q6 | Module, presentation, activity type, day, clicks | Yes, by activity day |
| `report_enrolment_results` | Q7 | Module, presentation, student number, assessment, score, mark status, submission day | Yes, by submission day |
| `report_group_counts` | Q9 | Module, presentation, group, number of enrolments; small groups hidden | No: the groups are fixed at enrolment |

- A view may return a score to a person whose scope covers it. The rule in [Sensitive fields](#sensitive-fields) keeps scores out of logs and audit records, not out of an authorized answer.
- Each view that stops at the as-of day gives that day, and the answer shows it. Outcomes and group counts have no as-of day, and the answer says so.
- Scores and mark statuses are the current values for work submitted by the as-of day. A later correction therefore changes the figure, and the answer says that the scores are current. The views do not rebuild what a score was on an earlier day.
- Tests use an as-of day in the middle of a week, a result submitted after the as-of day, and a score corrected after it was first saved.

`outcome` and `withdrawal_day` describe what happened later, so they are never used as inputs to an at-risk insight (Phase 8).

## Audit

- `audit_events` holds the time, institution, staff member or service, event, record type, record key, names of the changed fields, outcome and request ID. It holds no record values.
- The event is written in the same transaction as the change. If it cannot be written, the change is not saved.
- Runtime roles can add events, but cannot change, delete or read them. Only the audit reviewer role reads them.
- A result delete records how many history entries went with it. An enrolment delete records how many results, history entries and activity records went with it.
- The import does not write one event per row. `import_runs` is its record.

The full event list is in the [project plan](project-plan.md#audit-events).

## Transactions

| Change | In one transaction |
|---|---|
| Add a student | Student, first enrolment, audit event |
| Edit a record | Version check, update, new version, audit event |
| Record a result | Lock the enrolment, check, insert or update, history row for a change, audit event |
| Delete an enrolment | Lock the presentation, then the enrolment; count again; delete; update the derived tables; audit event |
| Approve a proposal | Approval, its one execution job, audit event |
| Execute an approved correction | Lock and check the approval and the current scope of both people, version check, update, history row, audit event, receipt, approval marked as used |

Locks are always taken in the order shown: presentation, enrolment, result. A deadlock is retried a limited number of times.

## Import

1. **Check the source.** The version, licence, download date and checksum match the manifest. Otherwise the import stops.
2. **Load** the CSV files into temporary tables, as text.
3. **Validate.** Types, ranges, duplicate keys, missing parents, and a gender or disability value that differs between enrolments of the same student. Problems are reported and never fixed silently.
4. **Write** the reference lists, courses, students, enrolments, results and activity, in that order.
5. **Build** the derived tables.
6. **Verify.** Compare the counts per table, the missing values per column, the total clicks and the totals per presentation with the source files.
7. **Check quality.** Run the named checks and store their results. A failed critical check marks the data as not ready for use.
8. **Record** the run in `import_runs`. A failed import leaves the database as it was, or empty.

The import uses its own role. It never runs from a web request, and it writes only to an empty database, so it cannot overwrite staff edits. Only Chathuranga Sudusinghe runs it on the dataset.

## Size and performance

The dataset's publication describes 22 presentations, 32,593 enrolments and 10,655,280 activity rows ([reference](references.md#open-university-learning-analytics-dataset-oulad)). The importer confirms the real numbers.

- Almost all rows are in `activity_records`. Screens and the assistant read the derived tables, not that table.
- Starting indexes cover each link between tables, the student number, and the filters in W2. More are added only when a measured query needs them.
- Partitioning `activity_records` is not planned. It is considered only if measurements or deletion times show a need.
- Targets are in the [non-functional requirements](project-plan.md#non-functional-requirements). Nothing has been measured.

## Build order

1. Roles, institutions, faculties, staff, access and sessions, with row security from the first table.
2. Reference lists, courses, students, enrolments and results.
3. Activity records and derived tables.
4. Audit events, import runs and idempotency keys.
5. Reporting views and their grants.
6. The importer and its verification report.

Each step is one or more migrations, with tests on invented data. Step 4's audit table is created before any route that changes a record.

## Open questions

| Question | Recommendation | Needed before |
|---|---|---|
| Is `as_of_day` fixed, or can an administrator change it? | Fixed by the seed data at first | The `presentations` migration |
| How small is a small group? | Fewer than 10 students, reviewed at the privacy check | The reporting views |
| Are roles a column or a table? | A checked column until a role needs its own settings | The `staff` migration |
| Which quality checks are critical? | Counts, keys, missing parents and totals | The importer |
| How long is each kind of data kept? | Set per table, with the BR8 limits | v1.0.0 |
