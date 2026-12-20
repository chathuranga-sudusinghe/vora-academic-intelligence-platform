# Database requirements

This document states what the PostgreSQL database of Vora Academic Intelligence Platform (Vora AIP) must store, protect and prove. It is written before the schema, so that Phase 2 can be built and checked against it. The ideas it takes from real universities and education standards are in the [university data practices](university-data-practices.md). The institution is [Vora University](university-profile.md), which is simulated, and the uses of the data are in the [workflows](workflows.md).

Status: PROPOSED, except for `institutions`, `faculties` and `staff`, which the migration `0002` creates, `staff_setup_codes` and `staff_sessions`, which the migration `0003` creates, and `audit_events`, which the migration `0004` creates. The other table and column names are the intended ones, and the migrations fix them. The general [application design rules](project-plan.md#application-design-rules) and [database roles](project-plan.md#database-roles) are in the project plan and apply here.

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
| DB15 | Run named quality checks after each import and store the results | DATA-2 | A run with deliberately bad invented data, including outcomes and withdrawal days that do not agree |
| DB16 | Give staff access for a period, and end it without manual work | D35, BR7 | Tests on the first day, the last day and the day after, including a follow-up question and a retried request after the period ends |
| DB17 | Link each presentation to an academic session | Q2 | Counts per session after import |
| DB18 | Identify each institution by a unique identifier, and each user name within its institution | D36, W1 | The same user name in two institutions signs in to the right one |
| DB19 | Keep at least one usable administrator in each institution, except during the two maintenance cases (both defined in W16), and keep ended periods of access | W16 | Two administrators removing each other at the same time; dated access reaching its end; an administrator who has not set a password; the maintenance command refused while another usable administrator exists |
| DB20 | Make a set-up code work once, and only while it is the newest code of an active account | W16 | Two uses at the same time; an older, expired or cancelled code; the old password after a new code; a sign-in that overlaps a new code, a set-up or a deactivation |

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
    staff ||--o{ staff_setup_codes : "is sent"
    staff ||--o{ audit_events : causes
```

Reference lists and derived tables are left out of the diagram.

## Tables

Every table that holds institution data also has `institution_id`. It is not repeated below. "Source" names the OULAD file, or "project" for data the project creates.

### Institution and staff

| Table | One row is | Main columns | Source |
|---|---|---|---|
| `institutions` | One institution | `identifier` (the server uses it at sign-in), `name`, `time_zone`, `is_simulated`, `is_active` | Project |
| `faculties` | One faculty | `name` | Project |
| `staff` | One staff account | `username`, `password_hash` (empty until the person sets one), `full_name`, `role`, `is_active`, `row_version` | Project |
| `staff_access` | One scope given to one person | `staff_id`, `scope_type` (institution or module), the module where it applies, the start and end of the period, `ended_at` when it is ended or cancelled early, and `row_version` | Project |
| `staff_setup_codes` | One single-use code to set a password | `staff_id`, `code_hash`, `created_by`, `created_at`, `expires_at`, `used_at`, `cancelled_at`. An account has one open code at most. The database refuses a code that lasts longer than 24 hours, and any change to a used or cancelled one | Project |
| `staff_sessions` | One signed-in browser | `session_hash`, `staff_id`, `signed_in_at`, `last_seen_at`, `ended_at` | Project |
| `sign_in_attempts` | The counted attempts of one user name or network address, for sign-in or for password set-up | `kind`, `subject_hash` (SHA-256), `attempts`, `window_ends_at`. A hash can be tested with guesses, so it is personal data. A row is deleted during a later attempt, after its window of 15 minutes | Project |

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
| `audit_events` | One audited event. Its columns are under [Audit](#audit) | 2 |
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
| Policy reviewers | Who may answer questions for a policy scope (the whole university or one faculty), with start and end dates, `ended_at` and `row_version` | 6 |
| Escalations | The question with student identifiers removed, the policy scope, the reviewer, the reply and the expiry | 6 |
| Proposals, approvals and receipts | The frozen change, the decision and the proof that it ran once | 7 |
| At-risk flags and reviews | The flag, its reasons, model version and as-of day; the reviewer, the decision (agree, disagree or override), the reason and the time | 8 |

**Policy scope.** Every member of staff may read policies for the whole university. A faculty policy is open to staff with a module in that faculty and to staff with whole-university scope. Being a reviewer gives access to the questions sent for that policy scope, and to no student records.

## Keys and integrity

- **Generated keys.** Each table has its own generated key. A source key, such as the student number, is kept in its own column and is unique within the institution. So is a user name, which is stored in lower case. The institution identifier is unique across the platform.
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
- A change to a person's scope takes effect on their next request and is audited. Scope is given, changed and ended through [W16](workflows.md#w16-manage-staff-accounts-and-access). Two periods for the same person never overlap when both are for the same module, or both are for the whole institution. A person may have both kinds at once; the wider one decides.
- An end date is the last day of access, by the institution's time zone. `ended_at` stops access at that moment, whatever the end date says. Access cancelled before it starts never applies. Overlap is judged by the time the access really applied, so ended or cancelled access does not block a replacement. Ended access is never changed or reopened; new access is added. The same rules hold for reviewer appointments.
- Row security enforces the scope as well as the institution, so a missing filter in the code cannot show another module's records. The policy design is PROPOSED. Its result is a Phase 2 acceptance check with the real runtime roles, for reads, writes, views and exports, and for read tools from Phase 5.
- **Shared student facts.** The `students` row serves every module, so only people with whole-university scope add or edit it, and only an administrator with that scope deletes it. Being an administrator does not replace a scope. A tutor edits only the enrolments and results in their own modules.

## Sensitive fields

The records are about people, even though the dataset is anonymised. They are handled as a real institution's would be.

| Field | Rule |
|---|---|
| `has_disability` | Health-related. Shown only on the student page to staff who need it. Never given to the assistant, and not in exports |
| `deprivation_band`, `gender`, `region`, `age_band`, `education_level` | The assistant sees them only as counts over groups, and small groups are hidden |
| `student_number` | Shown to staff within scope. Replaced by a placeholder before any text goes to the model ([outbound data](project-plan.md#outbound-data)) |
| `password_hash`, `session_hash`, `code_hash` | Readable only by the web runtime role, after the institution is set. One exception: the owner of the [session function](system-design.md#database-context), a role that cannot sign in, reads `session_hash` to find a session. Never in a view, export, log or audit record |
| `subject_hash` | Made from a user name or a network address. Read only to count attempts to sign in or set a password. Never in a view, export, log or audit record |
| `assessment_result_history` | Holds old and new scores. Read only by administrators, within scope, and never by the assistant |
| `score`, `outcome` | Never written to logs or audit records |

Using a sensitive field for a fairness check in Phase 8 is a separate decision.

## Reporting views

The assistant reads named views only, never the tables. Each view keeps row security and returns only the fields listed here.

| View | Answers | Fields | Stops at the as-of day |
|---|---|---|---|
| `report_presentation_outcomes` | Q1, Q2 | Module, presentation, session, outcome, outcome state, number of enrolments | No: outcomes have no date, and the answer says that they are end-of-presentation outcomes |
| `report_withdrawals` | Q8 | Module, presentation, withdrawal day, number of enrolments; and, as separate counts calculated from the current records, outcomes and withdrawal days that do not agree | Yes, by withdrawal day. The separate counts have no as-of day |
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

- `audit_events` holds the time, institution, staff member or service, event, record type, record key, names of the changed fields, outcome and request ID. When a sign-in replaces the session of another person in the same browser, the sign-out names the new person as the actor and the earlier account as the record. It holds no record values. The one exception is W16: the old and new role, scope and dates of a person's access are kept, because they show who could see what, and when. They contain no student data.
- The event is written in the same transaction as the change. If it cannot be written, the change is not saved.
- Runtime roles can add events, but cannot change, delete or read them. Only the audit reviewer role reads them, for one institution at a time. A trigger refuses every change, delete and truncation, also by the owner of the table and a superuser, as long as the trigger is in place and switched on. Those two can remove it or switch it off, so it prevents mistakes and not a deliberate act (D46).
- The table refuses an unknown event, a refusal without a reason, a success without a record, and a success from the web service without a person. A web event always has a request ID.
- A result delete records how many history entries went with it. An enrolment delete records how many results, history entries and activity records went with it.
- The import does not write one event per row. `import_runs` is its record.

| Column | Holds |
|---|---|
| `occurred_at`, `written_by` | The time, and the database login that wrote the event. The database sets both, and the web service has no right to them |
| `actor_staff_id` | The signed-in person. Empty for a refused sign-in or set-up, because nobody has proved who they are, and for a maintenance command |
| `event`, `outcome`, `reason` | A name from a fixed list; `succeeded` or `refused`; and a short fixed name for a refusal |
| `record_type`, `record_key` | The record concerned. It is an account for every event so far. There is no link to the record, because the event must remain after the record is deleted |
| `changed_fields` | Names of the changed fields, in lower case. The database checks the form only, so the service must never pass a value here |
| `request_id` | A UUID, the same one as in the logs and the error response |

The old and new role, scope and dates of W16 and the counts of a delete are not columns yet. Each is added by the issue that writes it.

The full event list is in the [project plan](project-plan.md#audit-events).

## Transactions

| Change | In one transaction |
|---|---|
| Add a student | Student, first enrolment, audit event |
| Edit a record | Version check, update, new version, audit event |
| Change an account, access or a reviewer appointment | Lock the institution row, so that only one such change runs at a time in an institution; lock the staff records of the administrator and the person; check the administrator's authority again; update; check that a usable administrator remains; cancel codes and end sessions where needed; audit event |
| Count an attempt to sign in or set a password | Count it for the address, then for the user name; refuse and undo both if one is over its limit; delete old rows that nobody has locked |
| Sign in | After the password check, lock the staff record; confirm that the account is active and the password is the one that was checked; end the earlier session of the browser; add the session; audit event; give the counted attempt back |
| Set a password with a code | After the password is hashed, check the account and its open code without a lock, and refuse there; lock the staff record, then the code; check both again; mark the code used; save the password; end sessions; give the counted attempt back; audit event |
| Record a result | Lock the enrolment, check, insert or update, history row for a change, audit event |
| Delete an enrolment | Lock the presentation, then the enrolment; count again; delete; update the derived tables; audit event |
| Approve a proposal | Check the current access of the requester and the approver; approval, its one execution job, audit event |
| Execute an approved correction | Lock both staff records, the job and the approval; check the claim, the approval and the current scope of both people; version check, update, history row, audit event, receipt, approval marked as used |

Locks are always taken in one order:

1. institution
2. staff records, by key
3. set-up code
4. session
5. access or reviewer appointment
6. job
7. approval
8. presentation, enrolment, result
9. counted attempts: address, then user name

Every service and worker follows this order and skips what it does not need. Staff records are locked for update by a W16 change, a password set-up and the last step of a sign-in, and are shared by everything else.

- **The executor worker** reads the requester and the approver from the frozen proposal, which never changes. It locks both staff records first, then the job and the approval, and checks all of them again before it writes.
- **A decision** locks the staff records, the session and the approval, then adds the job. A repeated decision finds the stored one and changes nothing.
- **Recovery of a failed job** locks the job, then the approval.

Tests run these together: a repeated decision during an execution, a W16 change during both, and recovery during an execution.

A W16 change never locks a job or an approval. It does not close waiting questions or proposals itself. The current scope check stops them at once, and the workers then record their final outcome. The institution lock is of a kind that does not stop ordinary work on records. A deadlock is retried a limited number of times.

## Import

1. **Check the source.** The version, licence, download date and checksum match the manifest. Otherwise the import stops.
2. **Load** the CSV files into temporary tables, as text.
3. **Validate.** Types, ranges, duplicate keys, missing parents, and a gender or disability value that differs between enrolments of the same student. Problems are reported and never fixed silently.
4. **Write** the reference lists, courses, students, enrolments, results and activity, in that order.
5. **Build** the derived tables.
6. **Verify.** Compare the counts per table, the missing values per column, the total clicks and the totals per presentation with the source files.
7. **Check quality.** Run the named checks and store their results. A failed critical check marks the data as not ready for use. The outcome and withdrawal check, below, is one of them, but is not critical.
8. **Record** the run in `import_runs`. A failed import leaves the database as it was, or empty.

**Outcome and withdrawal check** (`outcome_matches_withdrawal`). The final outcome and the withdrawal day come from different source files and may not agree. For each presentation, the check counts:

- enrolments with the outcome Withdrawn and no withdrawal day
- enrolments with a withdrawal day and another known outcome
- enrolments with a withdrawal day and no known outcome

It reports the differences and changes no value. The stored result is a record of that import. It does not change when staff edit records later, so answers never use it: `report_withdrawals` counts the same differences from the current records.

The import uses its own role. It never runs from a web request, and it writes only to an empty database, so it cannot overwrite staff edits. Only Chathuranga Sudusinghe runs it on the dataset.

## Size and performance

The dataset's publication describes 22 presentations, 32,593 enrolments and 10,655,280 activity rows ([reference](references.md#open-university-learning-analytics-dataset-oulad)). The importer confirms the real numbers.

- Almost all rows are in `activity_records`. Screens and the assistant read the derived tables, not that table.
- Starting indexes cover each link between tables, the student number, and the filters in W2. More are added only when a measured query needs them.
- Partitioning `activity_records` is not planned. It is considered only if measurements or deletion times show a need.
- Targets are in the [non-functional requirements](project-plan.md#non-functional-requirements). Nothing has been measured.

## Build order

1. Roles, institutions, faculties, staff, set-up codes, sessions, audit events and sign-in attempts, with row security from the first table. A staff role is a checked column until a role needs its own settings.
2. Reference lists, courses, staff access (a module scope links to a module), students, enrolments and results.
3. Activity records and derived tables.
4. Import runs and idempotency keys.
5. Reporting views and their grants.
6. The importer and its verification report.

Each step is one or more migrations, with tests on invented data. The audit table comes first, before any route that signs a person in or changes a record.

## Open questions

| Question | Recommendation | Needed before |
|---|---|---|
| Is `as_of_day` fixed, or can an administrator change it? | Fixed by the seed data at first | The `presentations` migration |
| How small is a small group? | Fewer than 10 students, reviewed at the privacy check | The reporting views |
| Which quality checks are critical? | Counts, keys, missing parents and totals. The outcome and withdrawal check is not | The importer |
| How long is each kind of data kept? | Set per table, with the BR8 limits | v1.0.0 |
