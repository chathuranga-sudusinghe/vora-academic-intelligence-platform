# University data practices

This document records what universities and education standards do with student data, and which ideas Vora Academic Intelligence Platform (Vora AIP) takes from them. It supports the [database requirements](database-requirements.md) and the [workflows](workflows.md).

Status: researched on 2026-12-17 through web search of the pages named in the [references](references.md#university-data-practices). The pages were not read in full, so each source is read before the phase that relies on it. Every idea is PROPOSED. Nothing is built, and using an idea is not a claim of compliance with a standard.

## Contents

- [What the sources agree on](#what-the-sources-agree-on)
- [Ideas for v1.0.0](#ideas-for-v100)
- [Ideas for later](#ideas-for-later)
- [Not taken](#not-taken)
- [How our names match the standards](#how-our-names-match-the-standards)

## What the sources agree on

1. **A course and one run of it are different things.** HESA, the body that collects UK student data, separates a module from a module instance. The 1EdTech Edu-API standard separates a course from its offerings.
2. **A mark has a life cycle.** Universities record a mark as provisional, and it becomes final only when an assessment board confirms it.
3. **"Not known yet" is a fact.** HESA has its own code for a module result that is not known yet, instead of leaving a gap.
4. **Every field has a meaning and a person responsible.** Universities keep a data dictionary, name data stewards and set quality limits.
5. **Engagement alerts can start with a simple rule.** Nottingham Trent University alerts staff after a set number of days with no activity.

## Ideas for v1.0.0

| ID | Idea | Seen in | What Vora AIP would do | Requirement |
|---|---|---|---|---|
| U1 | Provisional and confirmed marks | University of Edinburgh, Sheffield Hallam University, York St John University, University of Strathclyde | Each result is `provisional`, `confirmed` or `not stated in source`. Screens and answers show which. A confirmed mark is changed only with a reason | DB12 |
| U2 | History of a mark | Our addition, so that a correction can be explained later | Each change keeps the old score, the new score, the reason, the person and the time in a restricted table | DB12 |
| U3 | "Not known yet" as a value | HESA module outcome | An outcome is known, not known yet, or missing in the source. The three are never mixed | DB13 |
| U4 | Data dictionary | Stony Brook University, George Washington University | Every column has a meaning, source, owner, sensitivity and allowed use. A check fails if a column has no entry | DB14 |
| U5 | Data quality checks with limits | Northeastern University, Stony Brook University | Named checks run after each import. Their results are stored, and a failed critical check stops the data from being used | DB15 |
| U6 | Access with start and end dates | PostgreSQL temporal constraints | A tutor's access to a module has a start and an end, so it ends by itself when the teaching ends | DB16 |
| U7 | Academic sessions | 1EdTech Edu-API | A presentation belongs to a session, such as October 2013, so runs can be compared | DB17 |
| U8 | A simple no-engagement rule | Nottingham Trent University, TASO evaluation | Question Q5 uses a stated rule: no activity for a set number of days. The same rule is the baseline that the Phase 8 model must beat | BR1, EXP-2 |
| U9 | A retention period for each kind of record | Jisc retention schedules | Each table has a period, a reason and a deletion rule before v1.0.0 | DB9 |

**About U1.** OULAD does not say whether a mark was confirmed. Imported marks are set to `not stated in source`, and are never shown as confirmed. `confirmed` is used only for a mark confirmed in Vora AIP.

**About U8.** Nottingham Trent University's published evaluation used 10 consecutive days in term time for a first alert. It may have used a longer period for later years of study, which is not yet verified. Vora AIP starts from 10 days for everyone. This is the project's own setting, not a proven limit. No activity can have good reasons, so the rule only asks a person to look.

## Ideas for later

| ID | Idea | Seen in | When |
|---|---|---|---|
| U10 | Programmes of study, with each student's years and credits | HESA engagement and course session | When a source has this data. OULAD has modules only |
| U11 | Standard import and export of courses and enrolments | 1EdTech Edu-API | A pilot that connects a student record system |
| U12 | Standard learning events: who did what to which resource | 1EdTech Caliper Analytics | A pilot with a live learning platform |
| U13 | Extension and support cases with their own status | Our addition, from the support workflows | After v1.0.0 |
| U14 | Links to a student's identifiers in other systems | Ed-Fi unique identifiers | With U11 |

## Not taken

| Idea | Reason |
|---|---|
| A complete student record system: admissions, fees, timetables, accommodation | Outside the [scope](project-plan.md#what-the-platform-does). Vora AIP supports student success and does not replace the university's main system |
| The Ed-Fi data model as a whole | Made mainly for schools, not universities |
| Copying the HESA return | Made for yearly statutory reporting. Vora AIP uses its ideas, not its file format |
| Demographic fields in the engagement rule | Activity alone is enough, and the fields are [sensitive](database-requirements.md#sensitive-fields) |

## How our names match the standards

These are close matches for people who know the standards, not exact equivalents.

| Vora AIP | HESA | 1EdTech Edu-API | OULAD |
|---|---|---|---|
| `modules` | Module | Course | `code_module` |
| `presentations` | No direct match; dates are on the module instance | Course offering | `code_presentation` |
| `academic_sessions` | No direct match | Academic session | Part of `code_presentation` |
| `enrolments` | Module instance (one student on one module) | Enrolment | One row of `studentInfo.csv` |
| `faculties` | No direct match | Organization | None |
