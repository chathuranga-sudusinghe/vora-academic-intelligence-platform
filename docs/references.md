# References

Sources that the documents in this repository rely on, grouped by topic. Each entry records the version, what was checked, why the source matters and where it is used. An entry is added when a document or code first relies on a source. A new version of a source gets its own entry.

Many sources gave ideas, and a listed source does not have to be read in full. A reading set for a phase covers only the part that the work in that phase depends on.

Each entry starts its verification line with one status. The [standards baseline](standards-baseline.md) uses the same terms.

| Status | Meaning |
| --- | --- |
| Read | The sections this project relies on were read at the source |
| Partly read | Some of those sections were read; the entry names what was read or what is left |
| Summary checked | Only the publisher's summary, a catalogue entry or listing, or the text shown in search results was checked. The full text was not read |
| To read before a named phase or gate | The source was not read, and its link may not have been opened. It is read before anything that depends on it is settled |

"A review" in an entry means a separate read-only AI-assisted review. What it reported is marked that way and does not raise the status of the source. The reviews of 2026-11-30, 2026-12-02 and 2026-12-17 also suggested several of the sources that are still to be read.

## Data

### Open University Learning Analytics Dataset (OULAD)

- **Title:** Open University Learning Analytics dataset
- **Publisher:** *Scientific Data*; authors J. Kuzilek, M. Hlosta and Z. Zdrahal
- **Version or date:** volume 4, article 170171, 2017
- **Link:** https://doi.org/10.1038/sdata.2017.171; https://research.stem.open.ac.uk/ouanalyse/dataset/
- **Access date:** not recorded for the first use; 2026-12-17 through web search. The download date and checksum are recorded with the Phase 2 importer (DATA-1)
- **Verification:** Summary checked. Found: 22 presentations, 32,593 registered students, 10,655,280 activity rows, the CC BY 4.0 license, days counted from the start of the presentation, and B and J for starts in February and October, and region, highest education and deprivation band described for the time of the presentation. The full text is read before the Phase 2 import
- **Purpose:** source and license (CC BY 4.0) of the academic records the project will load
- **Used in:** `docs/university-profile.md`; `docs/database-requirements.md`; the planned dataset importer, the attribution in `README.md`, and the project profile in `docs/planning/framework-adoption.md`

## University data practices

### HESA student record: module instance and module outcome

- **Title:** HESA coding manual (2022/23 collection), ModuleInstance entity and MODULEOUTCOME field; data model 2024/25
- **Publisher:** HESA (Jisc)
- **Version or date:** collections 22056 and 2024/25
- **Link:** https://codingmanual.hesa.ac.uk/22056/entity/ModuleInstance; https://codingmanual.hesa.ac.uk/22056/ModuleInstance/field/MODULEOUTCOME/; https://consultation.hesa.ac.uk/data-innovation/itt-record-2024-25-student-record/supporting_documents/Data_Model_202425_with_ITT.pdf
- **Access date:** 2026-12-17, through web search
- **Verification:** Summary checked. Found: a module instance records one student's engagement with a module and its outcome, and a code for a result that is not known yet. The current collection year was not checked. The full text is read before Phase 2
- **Purpose:** module and run separation, and the "not known yet" state (U3)
- **Used in:** `docs/university-data-practices.md`; `docs/database-requirements.md`

### 1EdTech Edu-API

- **Title:** Edu-API specification, version 1.0
- **Publisher:** 1EdTech
- **Version or date:** version 1.0, Candidate Final, March 2025; the current status was not checked
- **Link:** https://www.1edtech.org/Edu-API; https://www.imsglobal.org/edu-api
- **Access date:** 2026-12-17, through web search
- **Verification:** Summary checked. Found: courses, course offerings, academic sessions, organizations and enrolments, for exchange from student information systems. The full text is read before Phase 2
- **Purpose:** academic sessions (U7), name matching and a later integration (U11)
- **Used in:** `docs/university-data-practices.md`; `docs/database-requirements.md`

### 1EdTech Caliper Analytics 1.2

- **Title:** Caliper Analytics 1.2 Specification
- **Publisher:** 1EdTech
- **Version or date:** 1.2, March 2020
- **Link:** https://www.imsglobal.org/spec/caliper/v1p2
- **Access date:** 2026-12-17, through web search
- **Verification:** Summary checked. Found: events are modelled as an actor, an action and an object. The full text is read before the Phase 9 pilot gate
- **Purpose:** learning events in a later integration (U12)
- **Used in:** `docs/university-data-practices.md`; `docs/database-requirements.md`

### Ed-Fi: key structure

- **Title:** Key Structure in the Ed-Fi ODS / API
- **Publisher:** Ed-Fi Alliance
- **Version or date:** living documentation
- **Link:** https://docs.ed-fi.org/reference/ed-fi-api/technical-articles/key-structure-in-the-ed-fi-ods-api
- **Access date:** 2026-12-17, through web search
- **Verification:** Summary checked. Found: natural keys enforce uniqueness, with separate unique identifiers for people. The standard is mainly for schools. The full text is read before the Phase 9 pilot gate
- **Purpose:** identifier design (U14) and the reason the model is not adopted
- **Used in:** `docs/university-data-practices.md`; `docs/database-requirements.md`

### Provisional and confirmed marks at UK universities

- **Title:** Provisional marks (Edinburgh); Grades and results (Sheffield Hallam); Recording and notification of results 2025/26 (York St John); Procedure for returning marks (Strathclyde)
- **Publisher:** the four universities named
- **Version or date:** living pages and policies; York St John 2025/26
- **Link:** https://registryservices.ed.ac.uk/student-systems/support-guidance/professional-services/student-admin-colleges-schools/assessment-hub/publishing-provisional-marks; https://shu.ac.uk/myhallam/university-life/university-rules-and-regulations/assessment-policies-and-regulations/principles-and-procedures-for-assessment/13---grades-and-results; https://www.yorksj.ac.uk/media/content-assets/registry/policies/code-of-practice-for-assessment/46.Recording-and-notification-of-results-policy-202526.pdf; https://www.strath.ac.uk/media/ps/cs/gmap/academicaffairs/policies/Procedure_for_Returning_Marks_and_Disseminating_Results.pdf
- **Access date:** 2026-12-17, through web search
- **Verification:** Summary checked. Found at all four: marks stay provisional until a board confirms them. The full text is read before Phase 2
- **Purpose:** provisional and confirmed marks (U1)
- **Used in:** `docs/university-data-practices.md`; `docs/database-requirements.md`

### TASO: Nottingham Trent University learning analytics evaluation

- **Title:** Implementation and process evaluation report, Nottingham Trent University
- **Publisher:** TASO (Transforming Access and Student Outcomes in Higher Education)
- **Version or date:** January 2024
- **Link:** https://cdn.taso.org.uk/wp-content/uploads/2024-01-15_TASO_IPE_Nottm-Trent-Uni_LearnerAnalytics_Report_01_15_2024.pdf
- **Access date:** 2026-12-17, through web search
- **Verification:** Summary checked. Found: a first alert after 10 consecutive days with no engagement in term time. A review reported 14 days for students after their first year; this is not verified. The separate impact report found is marked as a draft that must not be cited, so it is not used. The full text is read before Phase 5
- **Purpose:** the no-engagement rule (U8) and the Phase 8 baseline
- **Used in:** `docs/university-data-practices.md`; `docs/database-requirements.md`

### University data governance: dictionaries, stewards and quality limits

- **Title:** Data governance pages of Stony Brook University, Northeastern University and George Washington University
- **Publisher:** the three universities named
- **Version or date:** living pages
- **Link:** https://www.stonybrook.edu/datagovernance/structure-standards/; https://uds.northeastern.edu/data-governance/policy/; https://it.gwu.edu/node/12431
- **Access date:** 2026-12-17, through web search
- **Verification:** Summary checked. Found: data stewards, dictionaries with clear definitions, quality limits and a way to report data issues. The full text is read before Phase 2
- **Purpose:** the data dictionary (U4) and quality checks (U5)
- **Used in:** `docs/university-data-practices.md`; `docs/database-requirements.md`

### Jisc: records retention management

- **Title:** Records retention management
- **Publisher:** Jisc
- **Version or date:** living guidance
- **Link:** https://www.jisc.ac.uk/guides/records-retention-management
- **Access date:** 2026-12-17, through web search
- **Verification:** Summary checked. Found: retention schedules for universities to adapt. The periods themselves were not seen. The full text is read before Phase 5
- **Purpose:** retention periods per record type (U9, BR8)
- **Used in:** `docs/university-data-practices.md`; `docs/database-requirements.md`

### PostgreSQL: temporal tables and constraints

- **Title:** Temporal Tables
- **Publisher:** PostgreSQL Global Development Group
- **Version or date:** current documentation; the constraints are available from PostgreSQL 18
- **Link:** https://www.postgresql.org/docs/current/ddl-temporal-tables.html
- **Access date:** 2026-12-17, through web search
- **Verification:** Summary checked. Found: keys that stop periods from overlapping (`WITHOUT OVERLAPS`) and foreign keys on periods (`PERIOD`). They may need the `btree_gist` extension, which must be available on the chosen host. The full text is read before Phase 2
- **Purpose:** staff access periods without overlaps (U6)
- **Used in:** `docs/university-data-practices.md`; `docs/database-requirements.md`

## Frameworks, internal standards and tools

### Vora Engineering and Cloud Standard (internal)

- **Title:** Engineering and Cloud Standard (`VORA-ENG-STD-001`)
- **Publisher:** Vora, internal operating documents (private repository)
- **Version or date:** version 1.3, effective 2026-09-14, last reviewed 2026-09-17
- **Link:** none; the document is private
- **Access date:** 2026-11-28 and 2026-12-19
- **Verification:** Read: Parts 0, 2, 4, 5, 6 (6.1 to 6.5), 8, 9, 10 (10.1 to 10.3), 11, 12, 13, 14 and 16.1 on 2026-11-28; Parts 1, 3, 7, 15 and 16.2 on 2026-12-19, when Parts 4 and 9 were read again for the CI workflow
- **Purpose:** Vora's internal rules for the cloud platform (AWS, M-01, M-02), the recommended stack (R-01 to R-07), separate CI, deployment and Terraform workflows (M-07 to M-33, R-29), the shared state platform and its ownership (M-34 to M-36), repository, branch and test practice (M-03 to M-06, R-08 to R-17), domains and certificates (M-38 to M-41, R-49), the GitHub Actions orchestration model (M-50 to M-53), cloud identity and project access boundaries (M-54 to M-65, R-64), the security baseline (M-66 to M-70), environments (M-71 to M-74, R-71), releases (M-75 to M-77, R-25, R-73), observability and cost (M-78 to M-80, R-75, R-80) and deviations (Part 16). Rules are mandatory, recommended or project-specific, and the project records its own choices.
- **Used in:** `docs/project-plan.md` (decisions D5 and D6, AWS deployment, delivery pipelines, governance, Phase 4), `docs/planning/framework-adoption.md`

### Vora Responsible AI Use Policy (internal)

- **Title:** Responsible AI Use Policy (`policies/responsible-ai-use.md`)
- **Publisher:** Vora, internal operating documents (private repository)
- **Version or date:** not recorded
- **Link:** none; the document is private
- **Access date:** 2026-11-28, rules AIM-63 and AIM-64 only
- **Verification:** Partly read: AIM-63 and AIM-64 (a system is approved when an approval scope recorded in the register passes its check; being listed does not make it approved). The rest is read before Phase 5
- **Purpose:** registering and approving the product's use of the Claude API and LangSmith in the Approved AI Systems Register before use
- **Used in:** `docs/project-plan.md` (governance, decisions D16 and D26, Phase 5)

### Vora RAG ingestion boundaries (internal)

- **Title:** RAG Ingestion Boundaries (`docs/20-rag-ingestion-boundaries.md`)
- **Publisher:** Vora, internal operating documents (private repository)
- **Version or date:** version 1.2, as listed in the repository; content not read
- **Link:** none; the document is private
- **Access date:** none yet
- **Verification:** To read before Phase 6, before any document is ingested
- **Purpose:** the boundaries for the policy corpus before Phase 6 ingests anything
- **Used in:** `docs/project-plan.md` (governance, Phase 6); `docs/rag-plan.md`

### AI Agent Governance Framework v3.2.0

- **Title:** AI Agent Governance Framework: governance core, project adoption procedure and AI tool governance
- **Publisher:** Chathuranga Sudusinghe (public repository)
- **Version or date:** v3.2.0; tag `v3.2.0`, commit `409d624d8fefa2fe3a36835530df7f5a558be6d4`
- **Link:** https://github.com/chathuranga-sudusinghe/ai-agent-governance-framework/tree/v3.2.0
- **Access date:** 2026-12-17
- **Verification:** Read at the tagged commit, through the GitHub API, on 2026-12-17; the release was confirmed as the highest published stable version and the tag was resolved to the commit. Read: `docs/governance-core.md`, `docs/project-adoption.md`, `docs/ai-tool-governance.md` and the changelog
- **Purpose:** the governance this repository's `AGENTS.md` follows
- **Used in:** `AGENTS.md`; `docs/governance/`; `docs/planning/framework-adoption.md`

### AI/ML Engineering Framework v3.0.0

- **Title:** AI/ML Engineering Framework
- **Publisher:** Chathuranga Sudusinghe (public repository)
- **Version or date:** v3.0.0; tag `v3.0.0`, commit `88e7282fa96a0220a0846884f336ae12cbb0afe8`
- **Link:** https://github.com/chathuranga-sudusinghe/ai-ml-engineering-framework/tree/v3.0.0
- **Access date:** 2026-12-17
- **Verification:** Read at the tagged commit, through the GitHub API, on 2026-12-17; the release was confirmed as the highest published stable version and the tag was resolved to the commit. Read: `framework/` (requirements, profiles, lifecycle, evidence, verification and acceptance), `docs/project-adoption.md` and `templates/project-adoption-record.md`
- **Purpose:** the engineering requirements applied to this project
- **Used in:** `docs/planning/engineering-requirements.md`; `docs/planning/framework-adoption.md`; `README.md`

### Account repository governance v1.2.0

- **Title:** Account governance, review, rights and publication policies (`.github` repository)
- **Publisher:** Chathuranga Sudusinghe (public repository)
- **Version or date:** v1.2.0; tag `v1.2.0`, commit `41ac62fe7359991391c0762fc62d3fc160713f85`
- **Link:** https://github.com/chathuranga-sudusinghe/.github/tree/v1.2.0
- **Access date:** 2026-12-17
- **Verification:** Read at the tagged commit, through the GitHub API, on 2026-12-17; the release was confirmed as the highest published stable version and the tag was resolved to the commit. Read at the tag: `docs/repository-security.md`, the classification, sole-owned, contribution and framework adoption sections of `GOVERNANCE.md`, and the setup and adoption sections of `docs/repository-setup-checklist.md`. `COPYRIGHT.md` was read on `dev`
- **Purpose:** repository policy, the sole-owned designation and the licensing standard
- **Used in:** `docs/planning/framework-adoption.md`; `LICENSE`; `README.md`; `CONTRIBUTING.md`

### OpenAI Codex: custom instructions with AGENTS.md

- **Title:** Custom instructions with AGENTS.md
- **Publisher:** OpenAI
- **Version or date:** living documentation
- **Link:** https://developers.openai.com/codex/guides/agents-md
- **Access date:** 2026-11-30
- **Verification:** Summary checked: the official page. Found: one instruction file per directory from the project root to the working directory, `AGENTS.override.md` before `AGENTS.md`, and a combined default limit of 32 KiB (`project_doc_max_bytes`). The advanced configuration page was not read
- **Purpose:** the size limit that `AGENTS.md` must stay within for Codex
- **Used in:** `docs/planning/framework-adoption.md`

### Claude Code: AGENTS.md as project instructions

- **Title:** Claude Code documentation, "How Claude remembers your project" (section on `AGENTS.md`)
- **Publisher:** Anthropic
- **Version or date:** living documentation; support for `AGENTS.md` from Claude Code 2.1.277
- **Link:** https://code.claude.com/docs/en/memory#agentsmd
- **Access date:** 2026-11-30
- **Verification:** To read before the open check on loading `AGENTS.md` in the adoption record is closed. The official page was found through web search on 2026-11-30. Reviews on 2026-11-30 and 2026-12-02 reported that its "AGENTS.md" section confirms support from 2.1.277, the three ancestor-file conditions (`CLAUDE.md`, `.claude/CLAUDE.md`, `CLAUDE.local.md`), and exceptions through settings and the plugin state; this matches the framework's tool guidance
- **Purpose:** the documented conditions under which Claude Code loads `AGENTS.md`
- **Used in:** `docs/planning/framework-adoption.md`

### Semantic Versioning 2.0.0

- **Title:** Semantic Versioning
- **Publisher:** Tom Preston-Werner and contributors
- **Version or date:** 2.0.0
- **Link:** https://semver.org/
- **Access date:** none yet
- **Verification:** To read before `v1.0.0`
- **Purpose:** version numbers from v1.0.0
- **Used in:** `docs/project-plan.md` (MVP and first release)

### Conventional Commits 1.0.0

- **Title:** Conventional Commits
- **Publisher:** Conventional Commits contributors
- **Version or date:** 1.0.0
- **Link:** https://www.conventionalcommits.org/en/v1.0.0/
- **Access date:** 2026-12-19, through web search
- **Verification:** Summary checked. Found: a type, a colon with a space and a description are required; a scope in parentheses is optional; types other than `feat` and `fix` are allowed; a breaking change is marked with `!` or a `BREAKING CHANGE` footer. That is enough for this use, so no further reading is planned
- **Purpose:** commit message format
- **Used in:** `AGENTS.md`; `CONTRIBUTING.md`

## Application security

### NIST SP 800-63B: authentication and session management

- **Title:** NIST Special Publication 800-63B, revision 4
- **Publisher:** National Institute of Standards and Technology (NIST)
- **Version or date:** revision 4; the online page read was dated 26 August 2025
- **Link:** https://pages.nist.gov/800-63-4/sp800-63b.html; https://pages.nist.gov/800-63-4/sp800-63b/session/
- **Access date:** 2026-11-26 and 2026-11-27
- **Verification:** Read: the passages of the online page that support the limits and cookie rules in the purpose. No other section is recorded as read
- **Purpose:** session limits and session cookies. At AAL2 the overall reauthentication timeout SHOULD be no more than 24 hours and the inactivity timeout SHOULD be no more than 1 hour (Section 2); the planned limits are 8 hours and 30 minutes. The session secret has at least 64 bits of entropy, the cookie is opaque and SHALL carry `Secure`, `HttpOnly` and `SameSite` SHOULD be set, and a session ends at a timeout or at sign-out (Section 5)
- **Used in:** `docs/project-plan.md` (application design rules)

### OWASP Application Security Verification Standard (ASVS)

- **Title:** OWASP Application Security Verification Standard
- **Publisher:** OWASP Foundation
- **Version or date:** 5.0.0, May 2025
- **Link:** https://github.com/OWASP/ASVS/tree/v5.0.0; https://asvs.owasp.org/
- **Access date:** chapter V7 read on 2026-11-26 and 2026-11-27
- **Purpose:** the Level 2 security target, and the session requirements: V7.1.1 (document the limits), V7.2.4 (a new token at sign-in), V7.3.1 (inactivity timeout), V7.3.2 (absolute lifetime) and V7.4.1 (an ended session cannot be used again)
- **Verification:** Partly read: chapter V7. The project page was checked on 2026-11-30 for the release and its three levels. The Level 2 requirements for sign-in, access control and the API are read before Phase 2, and the rest before Phase 4
- **Used in:** `docs/project-plan.md` (non-functional requirements, application design rules, Phase 9); `docs/ui-plan.md` (security); `docs/standards-baseline.md`

### OWASP Session Management Cheat Sheet

- **Title:** Session Management Cheat Sheet
- **Publisher:** OWASP Cheat Sheet Series
- **Version or date:** no version or date shown on the page
- **Link:** https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html
- **Access date:** 2026-11-27
- **Verification:** Partly read: the session ID and storage passages were read in full; the timeout, logout and expiry passages were read only through a summary, and are read before Phase 2
- **Purpose:** idle timeouts of 15 to 30 minutes for low-risk applications and an absolute timeout example of 4 to 8 hours, random session IDs that carry no user data, storing a hash of the ID, and ending the session on the server
- **Used in:** `docs/project-plan.md` (application design rules)

### OWASP Logging Cheat Sheet

- **Title:** Logging Cheat Sheet
- **Publisher:** OWASP Cheat Sheet Series
- **Version or date:** no version or date checked
- **Link:** https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html
- **Access date:** 2026-12-20, through web search
- **Verification:** Summary checked. Found: an event records when, where, who and what, and can add the object, the result and its reason; passwords, session identifiers and sensitive personal data stay out; stored events are protected against unauthorized reading, change and deletion
- **Purpose:** the columns and the rights of the audit table (D46)
- **Used in:** `docs/database-requirements.md` (audit)

### OWASP HTTP Headers Cheat Sheet

- **Title:** HTTP Headers Cheat Sheet
- **Publisher:** OWASP Cheat Sheet Series
- **Version or date:** no version or date shown on the page
- **Link:** https://cheatsheetseries.owasp.org/cheatsheets/HTTP_Headers_Cheat_Sheet.html
- **Access date:** 2026-11-27
- **Verification:** Partly read: the sheet was used for the headers in the purpose. How much of it was read was not recorded, so these headers are checked against it again before Phase 2
- **Purpose:** response security headers: `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, CSP `frame-ancestors` where supported, an explicit `Referrer-Policy`, and `Cache-Control: no-store` for sensitive responses. The planned application uses `Referrer-Policy: same-origin`, which is stricter than the sheet's example value.
- **Used in:** `docs/project-plan.md` (application design rules)

### OWASP cheat sheets for the browser

- **Title:** OWASP Cheat Sheet Series: Session Management, Cross-Site Request Forgery Prevention, Content Security Policy, HTML5 Security
- **Publisher:** OWASP Foundation
- **Version or date:** living documentation; no version recorded
- **Link:** https://cheatsheetseries.owasp.org/
- **Access date:** none yet
- **Verification:** To read before Phase 2
- **Purpose:** keeping sessions in `HttpOnly` cookies rather than browser storage, the CSRF header, the Content Security Policy and safe rendering in the front end
- **Used in:** `docs/ui-plan.md` (security)

### OWASP Authentication Cheat Sheet

- **Title:** Authentication Cheat Sheet
- **Publisher:** OWASP Cheat Sheet Series
- **Version or date:** no version or date recorded
- **Link:** https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html
- **Access date:** 2026-12-17, through web search
- **Verification:** Summary checked. Found: a failed sign-in gives one generic message, whether the user name or password is wrong, the account does not exist, or it is locked or disabled. A review on 2026-12-17 reported that the page also covers differences in timing and response. A search on 2026-12-20, for the sign-in issue, also found: failures are counted for the account and not only for the source address, within a set period, and a lockout must not become a way to block other people
- **Purpose:** one message for every failed sign-in, including an unknown institution, which is this project's extension of the rule; the limits on failed attempts (D48)
- **Used in:** `docs/system-design.md` (API rules, error format); `docs/workflows.md` (W1); `docs/project-plan.md` (D48)

### OWASP Password Storage Cheat Sheet

- **Title:** Password Storage Cheat Sheet
- **Publisher:** OWASP Cheat Sheet Series
- **Version or date:** no version or date recorded
- **Link:** https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html
- **Access date:** 2026-12-20, through web search
- **Verification:** Summary checked. Found: Argon2id with at least 19 MiB of memory, 2 passes and 1 lane; scrypt when Argon2id is not available; bcrypt for older systems, with a 72-byte limit. The search service showed an old copy of the page, and two searches gave the same values
- **Purpose:** the choice of Argon2id and its values (D47)
- **Used in:** `docs/project-plan.md` (D47); `src/vora_aip/identity/passwords.py`

### argon2-cffi and the packages it installs

- **Title:** argon2-cffi, argon2-cffi-bindings, cffi and pycparser on the Python Package Index
- **Publisher:** Hynek Schlawack; the cffi project; the pycparser project
- **Version or date:** argon2-cffi 25.1.0 (3 June 2025). The exact versions are in `uv.lock`
- **Link:** https://pypi.org/project/argon2-cffi/; https://pypi.org/project/argon2-cffi-bindings/; https://pypi.org/project/cffi/; https://pypi.org/project/pycparser/
- **Access date:** 2026-12-20, through web search
- **Verification:** Summary checked. Found: licences MIT, MIT, MIT-0 and BSD-3-Clause, in that order. The argon2-cffi licence was shown for an older version only. The bindings have ready-built packages for Linux
- **Purpose:** the password hashing package (D47)
- **Used in:** `pyproject.toml`; `docs/project-plan.md` (D47)

### NIST SP 800-63B: limit on failed attempts

- **Title:** NIST Special Publication 800-63B, revision 4
- **Publisher:** National Institute of Standards and Technology (NIST)
- **Version or date:** revision 4
- **Link:** https://pages.nist.gov/800-63-4/sp800-63b.html
- **Access date:** 2026-12-20, through web search
- **Verification:** Summary checked. Found: at most 100 failed attempts in a row for one account, and a lower limit is allowed; a password used alone has at least 15 characters. A search on 2026-12-20, for the password set-up issue, also found: a new password on a list of common, expected or compromised ones is refused with the reason, and each Unicode code point counts as one character. The rules on a maximum length and on names were not confirmed
- **Purpose:** the comparison with the sign-in limits, which do not meet the rule of 100 (D48), and the rules for a new password (D49)
- **Used in:** `docs/project-plan.md` (D48, D49); `src/vora_aip/identity/password_rules.py`

### SecLists: the NCSC list of common passwords

- **Title:** SecLists, `Passwords/Common-Credentials/100k-most-used-passwords-NCSC.txt`
- **Publisher:** Daniel Miessler and contributors. The file name gives the National Cyber Security Centre (NCSC) as its origin
- **Version or date:** revision `e43bcbec4a09ceb4ddadc5e689993d3f5e5fbba9`. SHA-256 of the file: `c2e5696882c603b76bb67a47ee970897e5a76fc4c3f5547abe3d0ca340c576e0`
- **Link:** https://github.com/danielmiessler/SecLists
- **Access date:** 2026-12-20, downloaded by the Owner
- **Verification:** Read: the licence file of that revision, which is MIT, and the 331 entries of 15 characters or more among the 99,840 lines. Many of them look like names of private people with a year of birth, and one is an email address, so they are not copied. 89 entries were chosen by hand
- **Purpose:** the list of common passwords (D49)
- **Used in:** `src/vora_aip/identity/common_passwords.txt`, with the licence text; `docs/project-plan.md` (D49)

### OWASP Forgot Password Cheat Sheet

- **Title:** Forgot Password Cheat Sheet
- **Publisher:** OWASP Cheat Sheet Series
- **Version or date:** no version or date recorded
- **Link:** https://cheatsheetseries.owasp.org/cheatsheets/Forgot_Password_Cheat_Sheet.html
- **Access date:** 2026-12-17, through web search
- **Verification:** Summary checked. Found: a reset code is random, long, linked to one person, stored securely, used once and expires; attempts are limited; the person is not signed in automatically; existing sessions can be ended automatically. The full text is read before Phase 2
- **Purpose:** the life of a set-up code. Stopping the old password as soon as a code is issued is this project's choice
- **Used in:** `docs/workflows.md` (W16); `docs/database-requirements.md` (DB20)

### OWASP Cross-Site Request Forgery Prevention Cheat Sheet: origin check

- **Title:** Cross-Site Request Forgery Prevention Cheat Sheet, using standard headers to verify origin
- **Publisher:** OWASP Cheat Sheet Series
- **Version or date:** no version or date recorded
- **Link:** https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html
- **Access date:** 2026-12-17, through web search
- **Verification:** Summary checked. Found: the `Origin` header must match the target origin, and a missing header or a `null` origin is no evidence of a same-origin request. The page also allows a fallback to the `Referer` header, which this project does not use. The full text is read before Phase 2
- **Purpose:** the check on the three routes used before a session exists
- **Used in:** `docs/system-design.md` (API rules)

### NIST SP 800-218

- **Title:** Secure Software Development Framework (SSDF) Version 1.1: Recommendations for Mitigating the Risk of Software Vulnerabilities
- **Publisher:** National Institute of Standards and Technology (US)
- **Version or date:** Version 1.1, February 2022
- **Link:** https://csrc.nist.gov/pubs/sp/800/218/final
- **Access date:** none yet
- **Verification:** To read before Phase 4
- **Purpose:** secure development practices for the codebase
- **Used in:** `docs/standards-baseline.md`

## Back end and database

### pgvector

- **Title:** pgvector README
- **Publisher:** pgvector project
- **Version or date:** not recorded
- **Link:** https://github.com/pgvector/pgvector
- **Access date:** none yet
- **Verification:** To read before Phase 2
- **Purpose:** vector storage in PostgreSQL; exact and approximate search and filtering
- **Used in:** `docs/project-plan.md` (decisions, architecture, Phase 6); `docs/rag-plan.md`

### PostgreSQL manual

- **Title:** PostgreSQL documentation: privileges, row security policies, `statement_timeout`, continuous archiving and point-in-time recovery
- **Publisher:** PostgreSQL Global Development Group
- **Version or date:** current release; the version to deploy is not yet chosen
- **Link:** https://www.postgresql.org/docs/current/ddl-priv.html; https://www.postgresql.org/docs/current/ddl-rowsecurity.html; https://www.postgresql.org/docs/current/runtime-config-client.html; https://www.postgresql.org/docs/current/continuous-archiving.html
- **Access date:** none yet
- **Verification:** To read before Phase 2
- **Purpose:** database roles, read-only assistant role, query time limits, connection limits for sizing the connection pools, backup and recovery targets, and row-level security for separating institutions (D29)
- **Used in:** `docs/project-plan.md` (database roles, non-functional requirements, D29, BR22, Phases 2 and 3)

### PostgreSQL: versioning policy

- **Title:** PostgreSQL documentation, "Versioning Policy"
- **Publisher:** PostgreSQL Global Development Group
- **Version or date:** living page; 18.7 listed as the current minor release of 18
- **Link:** https://www.postgresql.org/support/versioning/
- **Access date:** 2026-12-19, through web search
- **Verification:** Summary checked. Found: each major version is supported for 5 years; version 18 was first released on 25 September 2025 and has its final release on 14 November 2030
- **Purpose:** how long PostgreSQL 18 is supported
- **Used in:** `docs/project-plan.md` (D40)

### pgvector 0.8.7 changelog

- **Title:** pgvector changelog, and the 0.8.7 notice on the PostgreSQL announcement list
- **Publisher:** pgvector project
- **Version or date:** 0.8.7, 1 October 2026
- **Link:** https://pgxn.org/dist/vector/CHANGELOG.html
- **Access date:** 2026-12-19, through web search
- **Verification:** Summary checked. Found: 0.8.7 fixes a buffer overflow in IVFFlat index builds, which the announcement names CVE-2026-103484 and says could allow arbitrary code execution, and an error in the `avg` aggregate. The CVE record was not opened
- **Purpose:** why this pgvector release is used
- **Used in:** `docker-compose.yml`; `docs/project-plan.md` (D40)

### PostgreSQL Docker image

- **Title:** Docker Official Image `postgres`, image description
- **Publisher:** Docker Official Images (docker-library)
- **Version or date:** living page; the PostgreSQL 18 image
- **Link:** https://hub.docker.com/_/postgres; https://github.com/docker-library/postgres/pull/1259
- **Access date:** 2026-12-19, through web search
- **Verification:** Summary checked. Found: from version 18 the data is in `/var/lib/postgresql/18/docker` and the volume is `/var/lib/postgresql`; `POSTGRES_PASSWORD` is the only required variable. The search found no listing of the `pgvector/pgvector` image. On 2026-12-20 the registry gave the pinned digest for its `0.8.7-pg18` tag, and data kept in a volume at this path was still there after the container was created again
- **Purpose:** the volume path and the password setting
- **Used in:** `docker-compose.yml`

### Python asyncio

- **Title:** Python documentation, `asyncio`, including "Developing with asyncio"
- **Publisher:** Python Software Foundation
- **Version or date:** living documentation; no version recorded
- **Link:** https://docs.python.org/3/library/asyncio.html; https://docs.python.org/3/library/asyncio-dev.html
- **Access date:** none yet
- **Verification:** To read before Phase 2
- **Purpose:** asynchronous input and output, and keeping blocking work off the event loop (D10)
- **Used in:** `docs/project-plan.md` (concurrency and stability, Phases 2 and 5)

### FastAPI concurrency

- **Title:** FastAPI documentation, "Concurrency and async / await"
- **Publisher:** FastAPI project
- **Version or date:** living documentation; no version recorded
- **Link:** https://fastapi.tiangolo.com/async/
- **Access date:** none yet
- **Verification:** To read before Phase 2
- **Purpose:** asynchronous routes and the thread pool used for synchronous ones (D10)
- **Used in:** `docs/project-plan.md` (concurrency and stability)

### FastAPI: OpenTelemetry

- **Title:** FastAPI documentation, "OpenTelemetry"; the installed source, `fastapi/telemetry/`
- **Publisher:** FastAPI
- **Version or date:** living documentation; the package read was FastAPI 0.168.1
- **Link:** https://fastapi.tiangolo.com/advanced/opentelemetry/
- **Access date:** 2026-12-17; the page through web search, the installed source directly
- **Verification:** Partly read: traces, metrics and logs are on by default, and `FASTAPI_OTEL_AUTO_CONFIGURE` with an endpoint address can add an export to another service. An explicit value in the code overrides that variable
- **Purpose:** why the application turns this feature off until a decision says what may be collected
- **Used in:** `src/vora_aip/web/app.py`

### FastAPI: schema and documentation addresses

- **Title:** FastAPI documentation, "Metadata and Docs URLs"
- **Publisher:** FastAPI
- **Version or date:** living documentation; the package used was FastAPI 0.168.1
- **Link:** https://fastapi.tiangolo.com/tutorial/metadata/
- **Access date:** 2026-12-17, through web search
- **Verification:** Summary checked. Found: `openapi_url=None` turns off the schema and both documentation pages. The unit tests check this
- **Purpose:** no public schema in production
- **Used in:** `src/vora_aip/web/app.py`

### Starlette: test client

- **Title:** Starlette documentation, "Test Client"
- **Publisher:** Starlette
- **Version or date:** living documentation; the package used was Starlette 1.10.0
- **Link:** https://starlette.dev/testclient/
- **Access date:** 2026-12-17, through web search
- **Verification:** Summary checked. Found: the client needs `httpx2`, and `httpx` is deprecated for it. The installed source shows the same
- **Purpose:** the choice of `httpx2` for the tests
- **Used in:** `pyproject.toml`; `tests/unit/test_app.py`

### Uvicorn: settings

- **Title:** Uvicorn documentation, "Settings"
- **Publisher:** Uvicorn
- **Version or date:** living documentation; the package used was Uvicorn 0.58.0
- **Link:** https://uvicorn.dev/settings/
- **Access date:** 2026-12-17, through web search
- **Verification:** Summary checked. Found: `--factory` calls a function that returns the application, and the default address is `127.0.0.1`. A search on 2026-12-20 also found that forwarded addresses are trusted from `127.0.0.1` by default; the code of the installed 0.58.0 has `proxy_headers` on by default
- **Purpose:** the command that starts the service, and forwarded addresses being ignored
- **Used in:** `AGENTS.md`; `README.md`; `src/vora_aip/__main__.py`

### structlog: standard library logging

- **Title:** structlog documentation, "Standard Library Logging"; the installed source, `structlog/stdlib.py` and `structlog/tracebacks.py`
- **Publisher:** Hynek Schlawack and the structlog contributors
- **Version or date:** 26.1.0
- **Link:** https://www.structlog.org/en/stable/standard-library.html
- **Access date:** 2026-12-17; the page through web search, the installed source directly
- **Verification:** Partly read: the page was not read in full. Found: `ProcessorFormatter` formats records from structlog and from Python's `logging` in one place. The installed source shows that the library's own exception formatter always includes the exception message, so the project uses its own
- **Purpose:** one safe output for every log record: JSON, and readable text in the `local` environment. The simpler option, Python's `logging` alone, was not chosen because named fields and JSON output would need more code of the project's own
- **Used in:** `src/vora_aip/log_setup.py`; `AGENTS.md`

### Python: logging

- **Title:** Python documentation, "Logging HOWTO" and the `logging` library reference
- **Publisher:** Python Software Foundation
- **Version or date:** Python 3 documentation, living document
- **Link:** https://docs.python.org/3/howto/logging.html; https://docs.python.org/3/library/logging.html
- **Access date:** 2026-12-17, through web search
- **Verification:** Summary checked. Found: one logger for each module, named with `__name__`, and one handler on the highest logger, so that no record is written twice
- **Purpose:** module loggers and a single handler
- **Used in:** `src/vora_aip/log_setup.py`; `AGENTS.md`

### Uvicorn and Starlette: log output

- **Title:** the installed source, `uvicorn/config.py`, `uvicorn/lifespan/on.py`, `uvicorn/protocols/http/h11_impl.py` and `starlette/routing.py`
- **Publisher:** the Uvicorn and Starlette projects
- **Version or date:** Uvicorn 0.58.0; Starlette 1.10.0
- **Link:** https://pypi.org/project/uvicorn/; https://pypi.org/project/starlette/
- **Access date:** 2026-12-17, the installed source
- **Verification:** Read: Uvicorn sets up its handlers before it creates the application. Its access log holds the client address and the query string. Starlette sends a failed start-up or shutdown as a traceback in plain text, which Uvicorn logs as an ordinary message. When the port is in use, Uvicorn logs the exception itself as the message. The unit tests cover the request, start-up and shutdown cases through the code of both libraries, and the port case with the same kind of record. The optional WebSocket support, which is not installed, also logs client addresses and query strings, so it needs a review before it is added
- **Purpose:** why the access log is off and why that text is replaced
- **Used in:** `src/vora_aip/log_setup.py`

### CPython: asyncio and logging failures

- **Title:** the installed source, `asyncio/events.py`, `asyncio/base_events.py` and `logging/__init__.py`
- **Publisher:** Python Software Foundation
- **Version or date:** Python 3.12.3
- **Link:** https://docs.python.org/3.12/library/asyncio-eventloop.html#error-handling-api
- **Access date:** 2026-12-17, the installed source; the page was not read
- **Verification:** Partly read: the message for a failed callback holds the arguments of the callback. A record that cannot be formatted is printed with its message and arguments to standard error. Both were reproduced, and the unit tests cover them
- **Purpose:** why some messages are replaced by a fixed text
- **Used in:** `src/vora_aip/log_setup.py`

### OWASP Logging Cheat Sheet

- **Title:** Logging Cheat Sheet, "Data to exclude" and event data sanitization
- **Publisher:** OWASP Foundation
- **Version or date:** living documentation; no version recorded
- **Link:** https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html
- **Access date:** 2026-12-17, through web search
- **Verification:** Summary checked. Found: tokens, passwords, connection strings and sensitive personal data are kept out of logs, and line breaks in event data are neutralized
- **Purpose:** what the logs leave out, and the test that a line break cannot create a second record
- **Used in:** `src/vora_aip/log_setup.py`; `AGENTS.md`

### FastAPI: handling errors

- **Title:** Handling Errors
- **Publisher:** FastAPI
- **Version or date:** living documentation
- **Link:** https://fastapi.tiangolo.com/tutorial/handling-errors/
- **Access date:** 2026-12-17, through web search
- **Verification:** Summary checked. Found: an application can replace the default response for invalid request data with its own handler, and an example response that includes the received body. That example uses a custom handler. A review on 2026-12-17 reported, from the FastAPI default handler source and the Pydantic error fields, that the default error can also contain the submitted input. A Phase 2 test checks this. The full text is read before Phase 2
- **Purpose:** one error format for every route
- **Used in:** `docs/system-design.md` (error format)

### FastAPI: default exception handlers

- **Title:** `fastapi/exception_handlers.py`
- **Publisher:** FastAPI
- **Version or date:** branch `master`; no release recorded
- **Link:** https://github.com/fastapi/fastapi/blob/master/fastapi/exception_handlers.py
- **Access date:** none yet
- **Verification:** To read before Phase 2. A review on 2026-12-17 reported that the default handler returns the validation errors in the response. A Phase 2 test checks this against the pinned version
- **Purpose:** why the default error body is replaced
- **Used in:** `docs/system-design.md` (error format)

### Pydantic: error fields

- **Title:** Error handling, error fields
- **Publisher:** Pydantic
- **Version or date:** living documentation; no version recorded
- **Link:** https://docs.pydantic.dev/latest/errors/errors/
- **Access date:** none yet
- **Verification:** To read before Phase 2. A review on 2026-12-17 reported that an error can carry the submitted input. The same Phase 2 test checks this
- **Purpose:** why the default error body is replaced
- **Used in:** `docs/system-design.md` (error format)

### RFC 9457: Problem Details for HTTP APIs

- **Title:** RFC 9457, Problem Details for HTTP APIs
- **Publisher:** IETF (RFC Editor)
- **Version or date:** July 2023, Proposed Standard; obsoletes RFC 7807
- **Link:** https://www.rfc-editor.org/rfc/rfc9457
- **Access date:** 2026-12-17, through web search
- **Verification:** Summary checked. Found: the title, date, status, the five standard fields in section 3.1 and extension fields in section 3.2. A review on 2026-12-17 reported checking the media type `application/problem+json` in the text. The full text is read before Phase 2
- **Purpose:** the error format of the API
- **Used in:** `docs/system-design.md` (error format)

### RFC 9110: 401 Unauthorized

- **Title:** RFC 9110, HTTP Semantics, section 15.5.2 (401 Unauthorized)
- **Publisher:** IETF (RFC Editor)
- **Version or date:** June 2022, Internet Standard
- **Link:** https://www.rfc-editor.org/rfc/rfc9110#section-15.5.2
- **Access date:** 2026-12-17, through web search
- **Verification:** Summary checked. Found: a 401 response must send a `WWW-Authenticate` header with at least one challenge. How browsers treat a scheme name of the project's own was not checked, and is tested in Phase 2. The full text is read before Phase 2
- **Purpose:** the header on 401 responses
- **Used in:** `docs/system-design.md` (error format)

### OpenAPI Specification

- **Title:** OpenAPI Specification, version 3.1.0
- **Publisher:** OpenAPI Initiative
- **Version or date:** 3.1.0
- **Link:** https://spec.openapis.org/oas/v3.1.0
- **Access date:** none yet
- **Verification:** To read before Phase 2
- **Purpose:** the API description that FastAPI produces, from which the front end's TypeScript types are generated
- **Used in:** `docs/ui-plan.md` (proposed architecture); `docs/system-design.md` (API contract)

### Pydantic documentation

- **Title:** Pydantic documentation: models and validation
- **Publisher:** Pydantic
- **Version or date:** living documentation; no version recorded
- **Link:** https://docs.pydantic.dev/latest/concepts/models/
- **Access date:** none yet
- **Verification:** To read before Phase 2
- **Purpose:** validating API inputs, tool arguments, tool results, frozen proposals and structured model output
- **Used in:** `docs/project-plan.md` (non-functional requirements, assistant workflow and approvals)

### PostgreSQL: CREATE FUNCTION

- **Title:** CREATE FUNCTION, writing `SECURITY DEFINER` functions safely
- **Publisher:** PostgreSQL Global Development Group
- **Version or date:** PostgreSQL 18 manual
- **Link:** https://www.postgresql.org/docs/18/sql-createfunction.html; https://www.postgresql.org/docs/18/sql-alterfunction.html; https://www.postgresql.org/docs/18/sql-createpolicy.html
- **Access date:** 2026-12-20, through web search
- **Verification:** Summary checked. Found: keep untrusted schemas out of `search_path`, put `pg_temp` last, and remove the default right of `PUBLIC` to run the function in the transaction that creates it. To give a function to another role, the current role must be able to `SET ROLE` to it, and that role needs `CREATE` on the schema. Several permissive policies on a table are combined with OR, and a policy can apply to one role only. That a function with its owner's rights is checked against the policies of that owner is covered by the integration tests
- **Purpose:** the functions that run before the institution is known (D44)
- **Used in:** `docs/system-design.md` (database context); `migrations/versions/0003_create_setup_codes_and_sessions.py`

### PostgreSQL: CREATE VIEW

- **Title:** CREATE VIEW (`security_invoker`)
- **Publisher:** PostgreSQL Global Development Group
- **Version or date:** current release
- **Link:** https://www.postgresql.org/docs/current/sql-createview.html
- **Access date:** none yet
- **Verification:** To read before Phase 2
- **Purpose:** view ownership and row security for institution isolation
- **Used in:** `docs/project-plan.md` (database roles)

### PostgreSQL: SELECT locking clause (SKIP LOCKED)

- **Title:** PostgreSQL documentation, SELECT, "The Locking Clause" (`FOR UPDATE ... SKIP LOCKED`)
- **Publisher:** PostgreSQL Global Development Group
- **Version or date:** current release; `SKIP LOCKED` available since PostgreSQL 9.5
- **Link:** https://www.postgresql.org/docs/current/sql-select.html#SQL-FOR-UPDATE-SHARE
- **Access date:** 2026-12-02
- **Verification:** Summary checked. Found: the syntax (`FOR UPDATE` with `NOWAIT` or `SKIP LOCKED`), that skipped rows give an incomplete view, and that the option suits queue-like tables. A review on 2026-12-02 reported checking the official text directly: the current manual's "The Locking Clause" and the PostgreSQL 9.5 release notes confirm queue suitability, skipped rows and the version that introduced the option; the manual does not cover leases or publication. The full text is read before Phase 5
- **Purpose:** the atomic claim in the durable work queue
- **Used in:** `docs/project-plan.md` (decision D33, BR25, model-call resilience and work queue)

### PostgreSQL: table partitioning and routine vacuuming

- **Title:** PostgreSQL documentation, "Table Partitioning" and "Routine Vacuuming"
- **Publisher:** PostgreSQL Global Development Group
- **Version or date:** current release
- **Link:** https://www.postgresql.org/docs/current/ddl-partitioning.html; https://www.postgresql.org/docs/current/routine-vacuuming.html
- **Access date:** none yet
- **Verification:** To read before the cleanup design in Phase 5. A review on 2026-12-02 reported that "Partition Maintenance" describes detaching a partition (including without blocking) and the lock an ordinary drop takes, and that "Recovering Disk Space" explains that vacuum makes space reusable rather than returning it to the operating system
- **Purpose:** removing old queue data by dropping time partitions, and how space is reclaimed after deletes
- **Used in:** `docs/project-plan.md` (model-call resilience and work queue)

### PostgreSQL: UUID generation

- **Title:** PostgreSQL documentation, "UUID Functions" (`gen_random_uuid`)
- **Publisher:** PostgreSQL Global Development Group
- **Version or date:** current release; built in from PostgreSQL 13
- **Link:** https://www.postgresql.org/docs/current/functions-uuid.html
- **Access date:** none yet
- **Verification:** To read before Phase 5
- **Purpose:** the claim token in the work-queue example
- **Used in:** `docs/project-plan.md` (model-call resilience and work queue)

### psycopg 3: installation and connection pools

- **Title:** psycopg 3 documentation, "Installation", "Connection pools" and the `psycopg_pool` reference
- **Publisher:** The Psycopg Team
- **Version or date:** living documentation; the packages used are psycopg 3.3 and psycopg-pool 3.3
- **Link:** https://www.psycopg.org/psycopg3/docs/basic/install.html; https://www.psycopg.org/psycopg3/docs/advanced/pool.html; https://www.psycopg.org/psycopg3/docs/api/pool.html
- **Access date:** 2026-12-20, through web search
- **Verification:** Summary checked. Found: the binary package is recommended for most users and holds its own client library, while a build linked to the system library is preferred for a production site; an asynchronous pool is opened with `async with` and not in its constructor; waiting for a connection ends with `PoolTimeout`; `check` tests a connection before it is handed out; failed attempts are repeated with growing waits until `reconnect_timeout`
- **Purpose:** the PostgreSQL driver, the pool and its limits
- **Used in:** `docs/project-plan.md` (D41); `src/vora_aip/db/pool.py`

### PostgreSQL 18: row-level locks

- **Title:** PostgreSQL 18 documentation, "Explicit Locking", row-level locks
- **Publisher:** PostgreSQL Global Development Group
- **Version or date:** PostgreSQL 18
- **Link:** https://www.postgresql.org/docs/18/explicit-locking.html
- **Access date:** 2026-12-20, through web search
- **Verification:** Summary checked. Found: `FOR KEY SHARE` waits for `FOR UPDATE`. The result did not cover which lock a foreign key check takes, so a test with two connections covers that
- **Purpose:** the actor of a replaced session, so that two sign-ins never wait for each other
- **Used in:** `src/vora_aip/identity/sign_in.py`

### Alembic: configuration and offline mode

- **Title:** Alembic documentation, "Configuration", "Runtime Objects" and "Generating SQL Scripts (a.k.a. "Offline Mode")"
- **Publisher:** SQLAlchemy project
- **Version or date:** Alembic 1.20.1, October 2026
- **Link:** https://alembic.sqlalchemy.org/en/latest/api/config.html; https://alembic.sqlalchemy.org/en/latest/api/runtime.html; https://alembic.sqlalchemy.org/en/latest/offline.html
- **Access date:** 2026-12-20, through web search
- **Verification:** Summary checked. Found: `--sql` prints the SQL without a connection, and `is_offline_mode()` reports it; `cmd_opts` holds the options of the command line; version 1.20 needs SQLAlchemy 2.0 or later
- **Purpose:** the migration tool and its set-up
- **Used in:** `docs/project-plan.md` (D42); `alembic.ini`; `migrations/env.py`

### PostgreSQL 18: client timeouts

- **Title:** PostgreSQL 18 documentation, "Client Connection Defaults" and "Database Connection Control Functions"
- **Publisher:** PostgreSQL Global Development Group
- **Version or date:** PostgreSQL 18
- **Link:** https://www.postgresql.org/docs/18/runtime-config-client.html; https://www.postgresql.org/docs/18/libpq-connect.html
- **Access date:** 2026-12-20, through web search
- **Verification:** Summary checked. Found: `statement_timeout` stops a statement that runs too long, and `lock_timeout` one that waits too long for a lock; `connect_timeout` is in seconds and applies to each host
- **Purpose:** the time limits of the service and the migrations
- **Used in:** `src/vora_aip/db/pool.py`; `migrations/env.py`

### PostgreSQL 18: row security, roles and passwords

- **Title:** PostgreSQL 18 documentation, "Row Security Policies", "Role Membership", "GRANT" and "CREATE ROLE"
- **Publisher:** PostgreSQL Global Development Group
- **Version or date:** PostgreSQL 18
- **Link:** https://www.postgresql.org/docs/18/ddl-rowsecurity.html; https://www.postgresql.org/docs/18/role-membership.html; https://www.postgresql.org/docs/18/sql-grant.html; https://www.postgresql.org/docs/18/sql-createrole.html
- **Access date:** 2026-12-20, through web search
- **Verification:** Summary checked. Found: superusers and roles with `BYPASSRLS` always bypass row security, and a table owner does unless it is forced; a table without a policy shows no row; key and reference checks bypass row security; a membership with `INHERIT FALSE` and `SET TRUE` gives rights only after `SET ROLE`; a password in `CREATE ROLE` is sent in clear text and can reach the server log, so it is hashed first, and statement logging is off for the script. That a setting is empty, and not missing, after the transaction that set it is covered by the integration tests
- **Purpose:** the database roles and the separation of institutions (D29, D43)
- **Used in:** `scripts/set_up_database_roles.py`; `migrations/versions/0002_create_institutions_faculties_staff.py`; `src/vora_aip/db/`

### PostgreSQL 18: triggers and row security for the audit table

- **Title:** PostgreSQL 18 documentation, "CREATE TRIGGER", "Overview of Trigger Behavior" and "Row Security Policies"
- **Publisher:** PostgreSQL Global Development Group
- **Version or date:** PostgreSQL 18
- **Link:** https://www.postgresql.org/docs/18/sql-createtrigger.html; https://www.postgresql.org/docs/18/trigger-definition.html; https://www.postgresql.org/docs/18/ddl-rowsecurity.html
- **Access date:** 2026-12-20, through web search
- **Verification:** Summary checked. Found: a trigger for `TRUNCATE` works for a whole statement only; a trigger for a statement runs even when no row changes; row security does not cover `TRUNCATE`; `RETURNING` needs the right to read. The integration tests cover each of these on the audit table
- **Purpose:** audit events that cannot be changed or deleted (D46)
- **Used in:** `migrations/versions/0004_create_audit_events.py`

### Python packages of the project

- **Title:** the packages named in `pyproject.toml`, with the versions locked in `uv.lock`
- **Publisher:** see the table; downloaded from the Python Package Index (https://pypi.org)
- **Version or date:** as locked on 2026-12-17; the database packages as locked on 2026-12-20
- **Link:** https://pypi.org/project/ followed by the package name
- **Access date:** 2026-12-17; 2026-12-20 for the database packages
- **Verification:** Partly read: the version and the license of each installed package were read from its metadata. The license of `uv_build` was found on its PyPI page through web search. The license of `colorama` was reported by a review on 2026-12-17 and not checked here. The license of `httpx2-jsfetch` was found through web search in its source repository (https://github.com/hoodmane/httpx2-jsfetch), and a review on 2026-12-17 reported the same from its PyPI metadata; its PyPI page was not opened here. The license of `tzdata` was reported by a review on 2026-12-20, from its PyPI page, and not checked here. The license texts were not read
- **Purpose:** see the table
- **Used in:** `pyproject.toml`; `uv.lock`; `src/vora_aip/`; `migrations/`; `tests/`

Named in `pyproject.toml`:

| Package | Version | License | Type | Reason |
| --- | --- | --- | --- | --- |
| `fastapi` | 0.168.1 | MIT | Runtime | The web framework of the JSON API |
| `uvicorn` | 0.58.0 | BSD-3-Clause | Runtime | The server that runs the application |
| `pydantic` | 2.14.4 | MIT | Runtime | Validates settings now, and API data later |
| `pydantic-settings` | 2.16.4 | MIT | Runtime | Reads settings from the environment, so that no secret is written in code |
| `structlog` | 26.1.0 | MIT or Apache-2.0 | Runtime | Writes log records with named fields, as JSON or readable text, together with Python's `logging` |
| `psycopg` | 3.3.10 | LGPL-3.0-only | Runtime | The PostgreSQL driver (D41) |
| `psycopg-pool` | 3.3.4 | LGPL-3.0-only | Runtime | The connection pool (D41) |
| `alembic` | 1.20.1 | MIT | Runtime | Runs the database migrations (D42) |
| `sqlalchemy` | 2.1.10 | MIT | Runtime | Needed by Alembic and used in `migrations/env.py` only |
| `httpx2` | 2.18.1 | BSD-3-Clause | Development | Needed by the test client, which calls the application without a network |
| `mypy` | 2.5.0 | MIT | Development | Type checks |
| `pytest` | 9.2.0 | MIT | Development | Tests |
| `ruff` | 0.17.7 | MIT | Development | Lint and formatting |
| `uv_build` | 0.13 series; not in the lock file | MIT or Apache-2.0 | Build | Builds the `vora_aip` package |

Needed by those packages:

| Package | Version | License | Type | Needed by |
| --- | --- | --- | --- | --- |
| `annotated-doc` | 0.0.7 | MIT | Runtime | `fastapi` |
| `anyio` | 4.16.0 | MIT | Runtime | `fastapi`, `starlette`, `httpx2` |
| `click` | 8.5.1 | BSD-3-Clause | Runtime | `uvicorn` |
| `h11` | 0.16.0 | MIT | Runtime | `uvicorn`, `httpcore2` |
| `idna` | 3.22 | BSD-3-Clause | Runtime | `anyio`, `httpx2` |
| `opentelemetry-api` | 1.46.2 | Apache-2.0 | Runtime | `fastapi` |
| `starlette` | 1.10.0 | BSD-3-Clause | Runtime | `fastapi` |
| `annotated-types` | 0.8.0 | MIT | Runtime | `pydantic` |
| `pydantic-core` | 2.50.5 | MIT | Runtime | `pydantic` |
| `python-dotenv` | 1.2.4 | BSD-3-Clause | Runtime | `pydantic-settings` |
| `psycopg-binary` | 3.3.10 | LGPL-3.0-only | Runtime | `psycopg`, through its `binary` extra |
| `mako` | 1.4.3 | MIT | Runtime | `alembic` |
| `markupsafe` | 3.0.4 | BSD-3-Clause | Runtime | `mako` |
| `tzdata` | 2026.6 | Apache-2.0, reported by a review | Runtime, Windows only; not installed here | `psycopg` |
| `typing-extensions` | 4.16.0 | PSF-2.0 | Runtime | `alembic`, `psycopg`, `psycopg-pool`, `sqlalchemy`, `fastapi`, `starlette`, `anyio`, `opentelemetry-api`, `pydantic`, `pydantic-core`, `pydantic-settings`, `typing-inspection`, `httpx2`, `mypy` |
| `typing-inspection` | 0.4.5 | MIT | Runtime | `fastapi`, `pydantic`, `pydantic-settings` |
| `httpcore2` | 2.18.1 | BSD-3-Clause | Development | `httpx2` |
| `truststore` | 0.10.5 | MIT | Development | `httpx2`, `httpcore2` |
| `httpx2-jsfetch` | 1.0 | BSD-3-Clause | Development, for Python in a browser only; not installed here | `httpx2` |
| `ast-serialize` | 0.13.1 | MIT | Development | `mypy` |
| `librt` | 0.17.0 | MIT | Development | `mypy` |
| `mypy-extensions` | 1.2.0 | MIT | Development | `mypy`, `librt` |
| `pathspec` | 1.1.1 | MPL-2.0 | Development | `mypy` |
| `iniconfig` | 2.3.1 | MIT | Development | `pytest` |
| `packaging` | 26.4 | Apache-2.0 or BSD-2-Clause | Development | `pytest` |
| `pluggy` | 1.7.0 | MIT | Development | `pytest` |
| `pygments` | 2.21.0 | BSD-2-Clause | Development | `pytest` |
| `colorama` | 0.4.6 | BSD-3-Clause | Development, Windows only; not installed here | `pytest` |

### uv: build backend and settings

- **Title:** uv documentation, "Build backend" and "Settings"
- **Publisher:** Astral
- **Version or date:** living documentation; the tool used was uv 0.13.0
- **Link:** https://docs.astral.sh/uv/concepts/build-backend/; https://docs.astral.sh/uv/reference/settings/
- **Access date:** 2026-12-17, through web search
- **Verification:** Summary checked. Found: `uv_build` with a limit on the next minor version, the `src/` layout as the default, and `no-build`, which refuses to build other projects' source packages while the project itself is still built
- **Purpose:** building the package, and running no third-party build script during an install
- **Used in:** `pyproject.toml`

### Pydantic: settings management

- **Title:** Settings Management
- **Publisher:** Pydantic
- **Version or date:** living documentation; the package used was pydantic-settings 2.16.4
- **Link:** https://docs.pydantic.dev/latest/concepts/pydantic_settings/
- **Access date:** 2026-12-17, through web search
- **Verification:** Summary checked. Found: how a name prefix works, and that a misspelled environment variable is ignored without an error. For this reason `VORA_AIP_ENVIRONMENT` has no default. The refusal of bad values is covered by the unit tests. The installed source shows that the library logs raw values in its debug mode, so its logger is turned off and a test checks this
- **Purpose:** reading settings from the environment
- **Used in:** `src/vora_aip/config.py`

### pytest: configuration and layout

- **Title:** Configuration; Good Integration Practices
- **Publisher:** pytest
- **Version or date:** stable documentation; the package used was pytest 9.2.0
- **Link:** https://docs.pytest.org/en/stable/reference/customize.html; https://docs.pytest.org/en/stable/explanation/goodpractices.html
- **Access date:** 2026-12-17, through web search
- **Verification:** Summary checked. Found: the `[tool.pytest]` table from version 9, the `importlib` import mode recommended for new projects, and the `src/` layout
- **Purpose:** the test configuration
- **Used in:** `pyproject.toml`

### uv: locking and syncing

- **Title:** uv documentation, "Locking and syncing" and the command reference for `uv lock` and `uv sync`
- **Publisher:** Astral
- **Version or date:** living documentation; the tool used was uv 0.13.0
- **Link:** https://docs.astral.sh/uv/concepts/projects/sync/; https://docs.astral.sh/uv/reference/cli/#uv-lock
- **Access date:** 2026-12-02
- **Sections relied on:** "Locking and syncing", the `--locked` option of `uv sync`, and "Automatic lock and sync"; the command reference, `uv lock --check`
- **Verification:** Summary checked. Found: `--locked` asserts that the lock file is up to date and exits with an error when it is missing or needs updating; `--group` includes a dependency group, and `uv.lock` holds the groups. Reported by a review on 2026-12-02, which read the command reference for `uv lock --check` and cited "Automatic lock and sync": `uv run` syncs the environment before running, and `--locked` protects only the lock file
- **Purpose:** a committed `uv.lock` generated from `pyproject.toml`, and installs with `uv sync --locked` in local setup, CI and container builds (D11); checks use `uv run --no-sync`, because `uv run` alone can install packages
- **Used in:** `docs/project-plan.md` (D11, delivery pipelines, target repository layout, Phase 1); `AGENTS.md`

## User interface and accessibility

### TypeScript strict mode

- **Title:** TypeScript documentation, TSConfig `strict`
- **Publisher:** Microsoft
- **Version or date:** living documentation; no version recorded
- **Link:** https://www.typescriptlang.org/tsconfig/#strict
- **Access date:** 2026-12-19, through web search
- **Verification:** Summary checked. Found: `strict` turns on the whole family of strict checks, each of which can be turned off; a later TypeScript version may add checks to it; it is on by default from TypeScript 6.0. The project sets it explicitly. That is enough for this use, so no further reading is planned
- **Purpose:** the type-checking setting for the front end (D14)
- **Used in:** `frontend/tsconfig.json`; `docs/ui-plan.md` (proposed architecture, tooling, testing); `docs/project-plan.md` (decisions)

### Node.js release schedule

- **Title:** Node.js releases; the release schedule of the Node.js Release Working Group
- **Publisher:** OpenJS Foundation
- **Version or date:** living documentation; Node.js 26.15.1 was the latest LTS release on 2026-12-18
- **Link:** https://nodejs.org/en/about/previous-releases; https://github.com/nodejs/release
- **Access date:** 2026-12-18, through web search
- **Verification:** Summary checked. Found: Node.js 26 has been the active LTS release since 2026-10-28, moves to maintenance in October 2027 and reaches its end of life on 2029-04-30. Node.js 24 has been in maintenance since 2026-10-20 and reaches its end of life on 2028-04-30. The list of releases that `nvm` reads from nodejs.org showed 26.15.1 as the latest LTS release
- **Purpose:** choosing Node.js 26 (D14, D39)
- **Used in:** `frontend/.nvmrc`; `frontend/package.json`; `docs/ui-plan.md` (tooling); `docs/project-plan.md` (decisions)

### Node.js: CVE-2026-143945

- **Title:** "Node.js 26.15.1 fixes a critical vulnerability in JSON.parse"
- **Publisher:** OpenJS Foundation, Node.js project
- **Version or date:** 2026-12-17
- **Link:** https://nodejs.org/en/blog/vulnerability/december-2026-json-parse-vulnerability
- **Access date:** 2026-12-18, through web search
- **Verification:** Summary checked. Found: Node.js 26 releases up to 26.15.0 are affected, 26.15.1 has the fix, and Node.js 24 and 22 are not affected. A review on 2026-12-18 reported the same first fixed release
- **Purpose:** the lowest Node.js release that the front end accepts
- **Used in:** `frontend/package.json`; `frontend/.nvmrc`; `AGENTS.md`; `README.md`; `docs/ui-plan.md` (tooling)

### React documentation

- **Title:** React documentation
- **Publisher:** Meta
- **Version or date:** living documentation; the package used was React 19.3.1
- **Link:** https://react.dev/
- **Access date:** none yet
- **Verification:** To read before Phase 3
- **Purpose:** the component framework (D14, D39)
- **Used in:** `frontend/src/`; `docs/ui-plan.md` (proposed architecture, tooling, testing); `docs/project-plan.md` (decisions)

### Vite documentation

- **Title:** Vite guide; "Announcing Vite 8"
- **Publisher:** Vite project
- **Version or date:** living documentation; the package used was Vite 8.4.4
- **Link:** https://vite.dev/guide/; https://vite.dev/blog/announcing-vite8
- **Access date:** 2026-12-18, the announcement through web search; the guide was not read
- **Verification:** Summary checked. Found: Vite 8 is the current major version, and `@vitejs/plugin-react` 6 works only with Vite 8. The lock file confirms both: Vite 8.4.4 needs Node.js `^20.19.0 || >=22.12.0`, and the plugin's peer range is `vite: ^8.0.0`
- **Purpose:** the build tool (D14, D39)
- **Used in:** `frontend/vite.config.ts`; `frontend/package.json`; `docs/ui-plan.md` (proposed architecture, tooling, testing); `docs/project-plan.md` (decisions)

### npm ci

- **Title:** npm documentation, `npm ci`
- **Publisher:** npm, Inc. (GitHub)
- **Version or date:** living documentation; the tool used was npm 11.21.3
- **Link:** https://docs.npmjs.com/cli/commands/npm-ci
- **Access date:** 2026-12-18
- **Verification:** Read: the description was read for the CI issue: `npm ci` needs a lock file, stops when it does not match `package.json`, and never writes to either file. On 2026-12-18, `npm ci` installed 212 packages from `package-lock.json` with no change to it
- **Purpose:** installs only from the committed lock file (D14)
- **Used in:** `.github/workflows/ci.yml`; `README.md`; `AGENTS.md`; `docs/ui-plan.md` (proposed architecture, tooling, testing); `docs/project-plan.md` (decisions)

### npm: devEngines, engine-strict and ignore-scripts

- **Title:** npm documentation, `package.json` (`engines`, `devEngines`) and `config` (`engine-strict`, `ignore-scripts`)
- **Publisher:** npm, Inc. (GitHub)
- **Version or date:** living documentation; the tool used was npm 11.21.3
- **Link:** https://docs.npmjs.com/cli/configuring-npm/package-json; https://docs.npmjs.com/cli/using-npm/config
- **Access date:** 2026-12-19, through web search
- **Verification:** Summary checked. Found: `engine-strict` and `ignore-scripts` are off by default; `engines` only gives a warning unless `engine-strict` is on; `devEngines` is for people who work on the project, and its `onFail` is `error` by default; with `ignore-scripts`, a command such as `npm test` still runs its own script. The search did not show how `engine-strict` and `devEngines` work together. That is enough for this use, so no further reading is planned. Also checked by use: on 2026-12-18, `npm ci` with Node.js 24.19.0 stopped with `EBADDEVENGINES` before it installed anything. The lock file shows that the only package with an install script is `fsevents`, which is for macOS only. `npm config get ignore-scripts` in `frontend/` returned `true`. `engine-strict` was not tested on its own, because `devEngines` stopped the install first. A review on 2026-12-18 found in the npm 11.21.3 source that npm skips the project's own `engines` check when `devEngines` is present; this was not confirmed separately
- **Purpose:** refusing a Node.js release before 26.15.1 and another major version of Node.js or npm, and running no package install script
- **Used in:** `frontend/package.json`; `frontend/.npmrc`; `AGENTS.md`; `README.md`; `docs/ui-plan.md` (tooling)

### TypeScript 6.0 and TypeScript 7

- **Title:** "Announcing TypeScript 6.0"; the TypeScript 7 release post
- **Publisher:** Microsoft, TypeScript blog
- **Version or date:** 2026-03-23 (6.0); July 2026 (7)
- **Link:** https://devblogs.microsoft.com/typescript/announcing-typescript-6-0/; https://devblogs.microsoft.com/typescript/?p=5246
- **Access date:** 2026-12-18, through web search
- **Verification:** Summary checked. Found: 6.0 is the last version written in JavaScript; TypeScript 7 is the native compiler and does not offer the 6.0 programming interface that tools use. A report from December 2025, not from Microsoft, said that 6.0 would receive only security fixes, serious regressions and fixes for 6.0 and 7 compatibility after its release. No end date for 6.0 was found
- **Purpose:** holding TypeScript on 6.0, and when to review this (D39)
- **Used in:** `frontend/package.json`; `docs/ui-plan.md` (tooling); `docs/project-plan.md` (decisions, risks)

### typescript-eslint: supported versions

- **Title:** the `typescript-eslint` package metadata; the issue "TypeScript 7.0.2 Support"
- **Publisher:** the typescript-eslint project
- **Version or date:** 8.76.0
- **Link:** https://www.npmjs.com/package/typescript-eslint; https://github.com/typescript-eslint/typescript-eslint/issues/12518
- **Access date:** 2026-12-18; the package metadata in `package-lock.json`, the issue through web search
- **Verification:** Summary checked: search results for the issue say that support is planned for TypeScript 7.1 or later. The issue is read before any move to TypeScript 7. Separately, the lock file shows the peer ranges `typescript: >=4.8.4 <6.1.0` and `eslint: ^8.57.0 || ^9.0.0 || ^10.0.0`
- **Purpose:** why TypeScript stays on 6.0, and that ESLint 10 is supported (D39)
- **Used in:** `frontend/package.json`; `frontend/eslint.config.js`; `docs/ui-plan.md` (tooling)

### eslint-plugin-react-hooks: ESLint 10 support

- **Title:** `eslint-plugin-react-hooks` on npm; "Add ESLint v10 support" (pull request 35720)
- **Publisher:** Meta, the React project
- **Version or date:** 7.1.1
- **Link:** https://www.npmjs.com/package/eslint-plugin-react-hooks; https://github.com/react/react/pull/35720
- **Access date:** 2026-12-18, through web search
- **Verification:** Summary checked. Found: ESLint 10 support was added in 7.1.0, and from version 7 the `recommended` set also turns on the React Compiler rules. The lock file shows the peer range includes `eslint: ^10.0.0`. Pull requests of other projects, such as https://github.com/MaterializeInc/materialize/pull/39311, came up in the same search: they report that the separate plugin `eslint-plugin-react` does not support ESLint 10 yet. This was not confirmed at its source
- **Purpose:** the hooks rules, and why only two rules are turned on
- **Used in:** `frontend/eslint.config.js`; `docs/ui-plan.md` (tooling)

### Front-end packages of the project

- **Title:** the packages named in `frontend/package.json`, with the versions locked in `frontend/package-lock.json`
- **Publisher:** see the table; downloaded from the npm registry (https://registry.npmjs.org)
- **Version or date:** as locked on 2026-12-18
- **Link:** https://www.npmjs.com/package/ followed by the package name
- **Access date:** 2026-12-18
- **Verification:** Partly read: the version, license, Node.js range, platform and install-script flag of each package were read from `package-lock.json`, which records the registry metadata. Every package comes from `registry.npmjs.org` with an integrity hash. `npm audit` reported no known vulnerability on 2026-12-18. The license texts were not read. `lightningcss` (MPL-2.0) and `caniuse-lite` (CC-BY-4.0) are used only to build and are not part of the built page
- **Purpose:** see the tables
- **Used in:** `frontend/package.json`; `frontend/package-lock.json`; `frontend/`

Named in `frontend/package.json`:

| Package | Version | License | Type | Reason |
| --- | --- | --- | --- | --- |
| `react` | 19.3.1 | MIT | Runtime | The component framework of the user interface |
| `react-dom` | 19.3.1 | MIT | Runtime | Draws React components in the browser |
| `typescript` | 6.0.3 | Apache-2.0 | Development | Type checks; held on 6.0 because `typescript-eslint` does not support 7 (D39) |
| `vite` | 8.4.4 | MIT | Development | Development server and production build |
| `@vitejs/plugin-react` | 6.3.1 | MIT | Development | Lets Vite compile React components |
| `@types/react` | 19.3.4 | MIT | Development | Types for React |
| `@types/react-dom` | 19.3.0 | MIT | Development | Types for React DOM |
| `eslint` | 10.17.0 | MIT | Development | Lint |
| `@eslint/js` | 10.0.1 | MIT | Development | ESLint's recommended JavaScript rules |
| `typescript-eslint` | 8.76.0 | MIT | Development | Lets ESLint read TypeScript, and its strict rules |
| `eslint-plugin-react-hooks` | 7.1.1 | MIT | Development | The rules of hooks |
| `prettier` | 3.10.3 | MIT | Development | Formatting |
| `vitest` | 5.1.2 | MIT | Development | Unit and component tests |
| `jsdom` | 31.3.0 | MIT | Development | A browser document for the tests, without a browser |
| `@testing-library/react` | 16.3.3 | MIT | Development | Draws a component in a test and finds it as a person would |
| `@testing-library/dom` | 10.4.2 | MIT | Development | Needed beside `@testing-library/react` from version 16 |

Needed by those packages (223 in the lock file; the platform packages are grouped). Where two versions of a package are locked, the last column names the packages that need either:

| Package | Version | License | Type | Needed by |
| --- | --- | --- | --- | --- |
| `scheduler` | 0.28.0 | MIT | Runtime | `react-dom` |
| `@babel/code-frame` | 7.29.20 | MIT | Development | `@babel/core`, `@babel/template`, `@babel/traverse`, `@testing-library/dom` |
| `@babel/compat-data` | 7.29.17 | MIT | Development | `@babel/helper-compilation-targets` |
| `@babel/core` | 7.29.20 | MIT | Development | `@babel/helper-module-transforms`, `eslint-plugin-react-hooks` |
| `@babel/generator` | 7.29.20 | MIT | Development | `@babel/core`, `@babel/traverse` |
| `@babel/helper-compilation-targets` | 7.29.17 | MIT | Development | `@babel/core` |
| `@babel/helper-globals` | 7.29.17 | MIT | Development | `@babel/traverse` |
| `@babel/helper-module-imports` | 7.29.17 | MIT | Development | `@babel/helper-module-transforms` |
| `@babel/helper-module-transforms` | 7.29.20 | MIT | Development | `@babel/core` |
| `@babel/helper-string-parser` | 7.29.20 | MIT | Development | `@babel/types` |
| `@babel/helper-validator-identifier` | 7.29.20 | MIT | Development | `@babel/code-frame`, `@babel/helper-module-transforms`, `@babel/types` |
| `@babel/helper-validator-option` | 7.29.17 | MIT | Development | `@babel/helper-compilation-targets` |
| `@babel/helpers` | 7.29.20 | MIT | Development | `@babel/core` |
| `@babel/parser` | 7.29.20 | MIT | Development | `@babel/core`, `@babel/generator`, `@babel/template`, `@babel/traverse`, `eslint-plugin-react-hooks` |
| `@babel/runtime` | 7.29.20 | MIT | Development | `@testing-library/dom`, `@testing-library/react` |
| `@babel/template` | 7.29.17 | MIT | Development | `@babel/core`, `@babel/helpers`, `@babel/traverse` |
| `@babel/traverse` | 7.29.20 | MIT | Development | `@babel/core`, `@babel/helper-module-imports`, `@babel/helper-module-transforms` |
| `@babel/types` | 7.29.20 | MIT | Development | `@babel/core`, `@babel/generator`, `@babel/helper-module-imports`, `@babel/helpers`, `@babel/parser`, `@babel/template`, `@babel/traverse` |
| `@cacheable/memory` | 2.2.0 | MIT | Development | `cacheable` |
| `@cacheable/utils` | 2.5.0 | MIT | Development | `@cacheable/memory`, `cacheable` |
| `@eslint-community/eslint-utils` | 4.10.1 | MIT | Development | `@typescript-eslint/utils`, `eslint` |
| `@eslint-community/regexpp` | 4.12.4 | MIT | Development | `@typescript-eslint/eslint-plugin`, `eslint` |
| `@eslint/config-array` | 0.23.7 | Apache-2.0 | Development | `eslint` |
| `@eslint/config-helpers` | 0.7.0 | Apache-2.0 | Development | `eslint` |
| `@eslint/core` | 1.2.1 | Apache-2.0 | Development | `@eslint/config-helpers`, `@eslint/plugin-kit`, `eslint` |
| `@eslint/object-schema` | 3.0.5 | Apache-2.0 | Development | `@eslint/config-array` |
| `@eslint/plugin-kit` | 0.7.3 | Apache-2.0 | Development | `eslint` |
| `@exodus/bytes` | 1.16.0 | MIT | Development | `html-encoding-sniffer`, `jsdom`, `whatwg-url` |
| `@humanfs/core` | 0.19.2 | Apache-2.0 | Development | `@humanfs/node` |
| `@humanfs/node` | 0.16.8 | Apache-2.0 | Development | `eslint` |
| `@humanfs/types` | 0.15.0 | Apache-2.0 | Development | `@humanfs/core`, `@humanfs/node` |
| `@humanwhocodes/module-importer` | 1.0.1 | Apache-2.0 | Development | `eslint` |
| `@humanwhocodes/retry` | 0.4.3 | Apache-2.0 | Development | `@humanfs/node`, `eslint` |
| `@isaacs/nonrecursive-glob-match` | 1.1.8 | BlueOak-1.0.0 | Development | `minimatch` |
| `@jridgewell/gen-mapping` | 0.3.13 | MIT | Development | `@babel/generator`, `@jridgewell/remapping` |
| `@jridgewell/remapping` | 2.3.5 | MIT | Development | `@babel/core` |
| `@jridgewell/resolve-uri` | 3.1.3 | MIT | Development | `@jridgewell/trace-mapping` |
| `@jridgewell/sourcemap-codec` | 1.6.0 | MIT | Development | `@jridgewell/gen-mapping`, `@jridgewell/trace-mapping`, `magic-string` |
| `@jridgewell/trace-mapping` | 0.3.31 | MIT | Development | `@babel/generator`, `@jridgewell/gen-mapping`, `@jridgewell/remapping`, `@vitest/mocker` |
| `@keyv/bigmap` | 1.3.1 | MIT | Development | `@cacheable/memory` |
| `@keyv/serialize` | 1.1.1 | MIT | Development | `keyv` |
| `@oxc-project/types` | 0.163.0 | MIT | Development | `@rolldown/binding-wasm32-wasi`, `rolldown` |
| `@rolldown/pluginutils` | 1.1.2 | MIT | Development | `@vitejs/plugin-react`, `rolldown` |
| `@types/aria-query` | 5.0.4 | MIT | Development | `@testing-library/dom` |
| `@types/chai` | 5.2.3 | MIT | Development | `vitest` |
| `@types/deep-eql` | 4.0.2 | MIT | Development | `@types/chai` |
| `@types/estree` | 1.0.11 | MIT | Development | `eslint`, `eslint-scope`, `estree-walker` |
| `@types/json-schema` | 7.0.15 | MIT | Development | `@eslint/core` |
| `@typescript-eslint/eslint-plugin` | 8.76.0 | MIT | Development | `typescript-eslint` |
| `@typescript-eslint/parser` | 8.76.0 | MIT | Development | `@typescript-eslint/eslint-plugin`, `typescript-eslint` |
| `@typescript-eslint/project-service` | 8.76.0 | MIT | Development | `@typescript-eslint/typescript-estree` |
| `@typescript-eslint/scope-manager` | 8.76.0 | MIT | Development | `@typescript-eslint/eslint-plugin`, `@typescript-eslint/parser`, `@typescript-eslint/utils` |
| `@typescript-eslint/tsconfig-utils` | 8.76.0 | MIT | Development | `@typescript-eslint/project-service`, `@typescript-eslint/typescript-estree` |
| `@typescript-eslint/type-utils` | 8.76.0 | MIT | Development | `@typescript-eslint/eslint-plugin` |
| `@typescript-eslint/types` | 8.76.0 | MIT | Development | `@typescript-eslint/parser`, `@typescript-eslint/project-service`, `@typescript-eslint/scope-manager`, `@typescript-eslint/type-utils`, `@typescript-eslint/typescript-estree`, `@typescript-eslint/utils`, `@typescript-eslint/visitor-keys` |
| `@typescript-eslint/typescript-estree` | 8.76.0 | MIT | Development | `@typescript-eslint/parser`, `@typescript-eslint/type-utils`, `@typescript-eslint/utils`, `typescript-eslint` |
| `@typescript-eslint/utils` | 8.76.0 | MIT | Development | `@typescript-eslint/eslint-plugin`, `@typescript-eslint/type-utils`, `typescript-eslint` |
| `@typescript-eslint/visitor-keys` | 8.76.0 | MIT | Development | `@typescript-eslint/eslint-plugin`, `@typescript-eslint/parser`, `@typescript-eslint/scope-manager`, `@typescript-eslint/typescript-estree` |
| `@vitest/mocker` | 5.1.2 | MIT | Development | `vitest` |
| `@vitest/spy` | 5.1.2 | MIT | Development | `@vitest/mocker` |
| `acorn` | 8.19.2 | MIT | Development | `acorn-jsx`, `espree` |
| `acorn-jsx` | 5.3.2 | MIT | Development | `espree` |
| `ajv` | 6.15.0 | MIT | Development | `eslint` |
| `ansi-regex` | 5.0.1 | MIT | Development | `pretty-format` |
| `ansi-styles` | 5.2.0 | MIT | Development | `pretty-format` |
| `aria-query` | 5.3.0 | Apache-2.0 | Development | `@testing-library/dom` |
| `assertion-error` | 2.0.1 | MIT | Development | `@types/chai` |
| `balanced-match` | 4.0.4 | MIT | Development | `brace-expansion` |
| `baseline-browser-mapping` | 2.11.45 | Apache-2.0 | Development | `browserslist` |
| `bcp-47` | 3.0.1 | MIT | Development | `jsdom` |
| `bcp-47-match` | 3.0.0 | MIT | Development | `jsdom` |
| `brace-expansion` | 5.1.6 | MIT | Development | `minimatch` |
| `browserslist` | 4.29.6 | MIT | Development | `@babel/helper-compilation-targets`, `update-browserslist-db` |
| `cacheable` | 2.5.0 | MIT | Development | `flat-cache` |
| `caniuse-lite` | 1.0.30001835 | CC-BY-4.0 | Development | `browserslist` |
| `chai` | 6.3.0 | MIT | Development | `vitest` |
| `character-entities` | 2.0.2 | MIT | Development | `jsdom` |
| `convert-source-map` | 2.0.0 | MIT | Development | `@babel/core` |
| `cross-spawn` | 7.1.2 | MIT | Development | `eslint` |
| `csstype` | 3.2.4 | MIT | Development | `@types/react` |
| `data-urls` | 8.0.0 | MIT | Development | `jsdom` |
| `debug` | 4.4.3 | MIT | Development | `@babel/core`, `@babel/traverse`, `@eslint/config-array`, `@typescript-eslint/parser`, `@typescript-eslint/project-service`, `@typescript-eslint/type-utils`, `@typescript-eslint/typescript-estree`, `eslint` |
| `decimal.js` | 10.6.0 | MIT | Development | `jsdom` |
| `deep-is` | 0.1.4 | MIT | Development | `optionator` |
| `dequal` | 2.0.3 | MIT | Development | `aria-query` |
| `detect-libc` | 2.1.2 | Apache-2.0 | Development | `lightningcss` |
| `dom-accessibility-api` | 0.5.16 | MIT | Development | `@testing-library/dom` |
| `electron-to-chromium` | 1.5.512 | ISC | Development | `browserslist` |
| `entities` | 9.0.0 | BSD-2-Clause | Development | `parse5` |
| `es-module-lexer` | 2.3.2 | MIT | Development | `vitest` |
| `escalade` | 3.2.0 | MIT | Development | `update-browserslist-db` |
| `escape-string-regexp` | 4.0.0 | MIT | Development | `eslint` |
| `eslint-scope` | 9.1.3 | BSD-2-Clause | Development | `eslint` |
| `eslint-visitor-keys` | 3.4.3 | Apache-2.0 | Development | `@eslint-community/eslint-utils`, `@typescript-eslint/visitor-keys`, `eslint`, `espree` |
| `eslint-visitor-keys` | 5.0.1 | Apache-2.0 | Development | `@eslint-community/eslint-utils`, `@typescript-eslint/visitor-keys`, `eslint`, `espree` |
| `espree` | 11.2.0 | BSD-2-Clause | Development | `eslint` |
| `esquery` | 1.7.0 | BSD-3-Clause | Development | `eslint` |
| `estraverse` | 5.3.0 | BSD-2-Clause | Development | `eslint-scope`, `esquery` |
| `estree-walker` | 3.0.3 | MIT | Development | `@vitest/mocker` |
| `esutils` | 2.0.3 | BSD-2-Clause | Development | `eslint` |
| `expect-type` | 1.4.0 | Apache-2.0 | Development | `vitest` |
| `fast-deep-equal` | 3.1.3 | MIT | Development | `ajv`, `eslint` |
| `fast-json-stable-stringify` | 2.1.0 | MIT | Development | `ajv` |
| `fast-levenshtein` | 2.0.6 | MIT | Development | `optionator` |
| `fdir` | 6.5.0 | MIT | Development | `tinyglobby` |
| `file-entry-cache` | 11.1.5 | MIT | Development | `eslint` |
| `find-up` | 5.0.0 | MIT | Development | `eslint` |
| `flat-cache` | 6.1.23 | MIT | Development | `file-entry-cache` |
| `flatted` | 3.6.1 | ISC | Development | `flat-cache` |
| `gensync` | 1.0.0-beta.2 | MIT | Development | `@babel/core` |
| `glob-parent` | 6.0.2 | ISC | Development | `eslint` |
| `hashery` | 1.5.1 | MIT | Development | `@cacheable/utils`, `@keyv/bigmap` |
| `hermes-estree` | 0.25.1 | MIT | Development | `hermes-parser` |
| `hermes-parser` | 0.25.1 | MIT | Development | `eslint-plugin-react-hooks` |
| `hookified` | 1.15.1 | MIT | Development | `@cacheable/memory`, `@keyv/bigmap`, `cacheable`, `flat-cache`, `hashery`, `qified` |
| `hookified` | 2.2.0 | MIT | Development | `@cacheable/memory`, `@keyv/bigmap`, `cacheable`, `flat-cache`, `hashery`, `qified` |
| `html-encoding-sniffer` | 7.0.0 | MIT | Development | `jsdom` |
| `ignore` | 5.3.2 | MIT | Development | `@typescript-eslint/eslint-plugin`, `eslint` |
| `ignore` | 7.0.18 | MIT | Development | `@typescript-eslint/eslint-plugin`, `eslint` |
| `imurmurhash` | 0.1.4 | MIT | Development | `eslint` |
| `is-alphabetical` | 2.0.1 | MIT | Development | `bcp-47`, `is-alphanumerical` |
| `is-alphanumerical` | 2.0.1 | MIT | Development | `bcp-47` |
| `is-decimal` | 2.0.1 | MIT | Development | `bcp-47`, `is-alphanumerical` |
| `is-extglob` | 2.1.1 | MIT | Development | `is-glob` |
| `is-glob` | 4.0.3 | MIT | Development | `eslint`, `glob-parent` |
| `is-potential-custom-element-name` | 1.0.1 | MIT | Development | `jsdom` |
| `isexe` | 2.0.0 | ISC | Development | `which` |
| `js-tokens` | 4.0.0 | MIT | Development | `@babel/code-frame` |
| `jsesc` | 3.1.0 | MIT | Development | `@babel/generator` |
| `json-schema-traverse` | 0.4.1 | MIT | Development | `ajv` |
| `json-stable-stringify-without-jsonify` | 1.0.1 | MIT | Development | `eslint` |
| `json5` | 2.2.3 | MIT | Development | `@babel/core` |
| `keyv` | 5.6.0 | MIT | Development | `@cacheable/memory`, `@cacheable/utils`, `@keyv/bigmap`, `cacheable` |
| `levn` | 0.4.1 | MIT | Development | `@eslint/plugin-kit`, `optionator` |
| `lightningcss` | 1.33.0 | MPL-2.0 | Development | `vite` |
| `locate-path` | 6.0.0 | MIT | Development | `find-up` |
| `lru-cache` | 11.6.0 | BlueOak-1.0.0 | Development | `@babel/helper-compilation-targets`, `jsdom` |
| `lru-cache` | 5.1.1 | ISC | Development | `@babel/helper-compilation-targets`, `jsdom` |
| `lz-string` | 1.5.0 | MIT | Development | `@testing-library/dom` |
| `magic-string` | 1.5.1 | MIT | Development | `@vitest/mocker`, `vitest` |
| `minimatch` | 11.0.17 | BlueOak-1.0.0 | Development | `@eslint/config-array`, `@typescript-eslint/typescript-estree`, `eslint` |
| `ms` | 2.1.3 | MIT | Development | `debug` |
| `nanoid` | 3.3.20 | MIT | Development | `postcss` |
| `natural-compare` | 1.4.0 | MIT | Development | `@typescript-eslint/eslint-plugin`, `eslint` |
| `node-releases` | 2.0.69 | MIT | Development | `browserslist` |
| `obug` | 3.0.0 | MIT | Development | `vitest` |
| `optionator` | 0.9.4 | MIT | Development | `eslint` |
| `p-limit` | 3.1.0 | MIT | Development | `p-locate` |
| `p-locate` | 5.0.0 | MIT | Development | `locate-path` |
| `parse5` | 8.1.1 | MIT | Development | `jsdom`, `parse5-parser-stream` |
| `parse5-parser-stream` | 8.1.1 | MIT | Development | `jsdom` |
| `path-exists` | 4.0.0 | MIT | Development | `find-up` |
| `path-key` | 3.1.1 | MIT | Development | `cross-spawn` |
| `picocolors` | 1.1.1 | ISC | Development | `@babel/code-frame`, `@testing-library/dom`, `postcss`, `update-browserslist-db` |
| `picomatch` | 4.0.7 | MIT | Development | `tinyglobby`, `vite`, `vitest`; optional for `fdir` |
| `postcss` | 8.5.35 | MIT | Development | `vite` |
| `prelude-ls` | 1.2.1 | MIT | Development | `levn`, `optionator`, `type-check` |
| `pretty-format` | 27.5.1 | MIT | Development | `@testing-library/dom` |
| `punycode` | 2.3.1 | MIT | Development | `tr46`, `uri-js` |
| `qified` | 0.10.1 | MIT | Development | `cacheable` |
| `react-is` | 17.0.2 | MIT | Development | `pretty-format` |
| `rolldown` | 1.5.1 | MIT | Development | `vite` |
| `saxes` | 6.0.0 | ISC | Development | `jsdom` |
| `semver` | 6.3.2 | ISC | Development | `@babel/core`, `@babel/helper-compilation-targets`, `@typescript-eslint/typescript-estree` |
| `semver` | 7.8.6 | ISC | Development | `@babel/core`, `@babel/helper-compilation-targets`, `@typescript-eslint/typescript-estree` |
| `shebang-command` | 2.0.0 | MIT | Development | `cross-spawn` |
| `shebang-regex` | 3.0.0 | MIT | Development | `shebang-command` |
| `source-map-js` | 1.3.0 | BSD-3-Clause | Development | `postcss` |
| `std-env` | 4.3.0 | MIT | Development | `vitest` |
| `tinybench` | 6.2.5 | MIT | Development | `vitest` |
| `tinyexec` | 1.5.1 | MIT | Development | `vitest` |
| `tinyglobby` | 0.2.17 | MIT | Development | `@typescript-eslint/typescript-estree`, `vite`, `vitest` |
| `tldts` | 7.6.9 | MIT | Development | `tough-cookie` |
| `tldts-core` | 7.6.9 | MIT | Development | `tldts` |
| `tough-cookie` | 6.1.1 | BSD-3-Clause | Development | `jsdom` |
| `tr46` | 7.0.0 | MIT | Development | `whatwg-url` |
| `ts-api-utils` | 2.5.0 | MIT | Development | `@typescript-eslint/eslint-plugin`, `@typescript-eslint/type-utils`, `@typescript-eslint/typescript-estree` |
| `type-check` | 0.4.0 | MIT | Development | `levn`, `optionator` |
| `undici` | 8.14.1 | MIT | Development | `jsdom` |
| `update-browserslist-db` | 1.4.0 | MIT | Development | `browserslist` |
| `uri-js` | 4.4.1 | BSD-2-Clause | Development | `ajv` |
| `w3c-xmlserializer` | 6.0.0 | MIT | Development | `jsdom` |
| `webidl-conversions` | 8.0.1 | BSD-2-Clause | Development | `jsdom`, `whatwg-url` |
| `whatwg-mimetype` | 5.0.0 | MIT | Development | `data-urls`, `jsdom` |
| `whatwg-url` | 17.3.2 | MIT | Development | `data-urls`, `jsdom` |
| `which` | 2.0.2 | ISC | Development | `cross-spawn` |
| `why-is-node-running` | 3.2.1 | MIT | Development | `vitest` |
| `word-wrap` | 1.2.5 | MIT | Development | `optionator` |
| `xml-name-validator` | 5.0.0 | Apache-2.0 | Development | `jsdom`, `w3c-xmlserializer` |
| `xmlchars` | 2.2.0 | MIT | Development | `saxes` |
| `yallist` | 3.1.1 | ISC | Development | `lru-cache` |
| `yocto-queue` | 0.1.0 | MIT | Development | `p-limit` |
| `zod` | 4.6.7 | MIT | Development | `eslint-plugin-react-hooks`, `zod-validation-error` |
| `zod-validation-error` | 4.0.2 | MIT | Development | `eslint-plugin-react-hooks` |
| `@rolldown/binding-*`, 16 packages, one for each system | 1.5.1 | MIT | Development; only `@rolldown/binding-linux-x64-gnu` is installed here | `rolldown` |
| `lightningcss-*`, 11 packages, one for each system | 1.33.0 | MPL-2.0 | Development; only `lightningcss-linux-x64-gnu` is installed here | `lightningcss` |
| `fsevents` | 2.3.3 | MIT | Development, macOS only; not installed here. The only package with an install script | `vite` |
| `napi-windows-process-start-time` | 0.1.0 | MIT | Development, Windows only; not installed here | `vite` |

### Playwright documentation

- **Title:** Playwright documentation, getting started
- **Publisher:** Microsoft
- **Version or date:** living documentation; no version recorded
- **Link:** https://playwright.dev/docs/intro
- **Access date:** none yet
- **Verification:** To read before Phase 3
- **Purpose:** end-to-end tests (D14)
- **Used in:** `docs/ui-plan.md` (proposed architecture, tooling, testing); `docs/project-plan.md` (decisions)

### GOV.UK: accessibility requirements for public sector bodies

- **Title:** Understanding accessibility requirements for public sector bodies
- **Publisher:** Government Digital Service (GOV.UK)
- **Version or date:** living guidance
- **Link:** https://www.gov.uk/guidance/accessibility-requirements-for-public-sector-websites-and-apps
- **Access date:** 2026-11-30
- **Verification:** Summary checked. Found: scope including most higher education institutions, WCAG 2.2 AA named, accessibility statement required. Legislation text not read. The full text is read before Phase 3
- **Purpose:** accessibility target and statement for UK universities
- **Used in:** `docs/standards-baseline.md`; `docs/project-plan.md` (BR20); `docs/ui-plan.md` (accessibility)

### Jisc: practical steps to meeting accessibility regulations

- **Title:** Practical steps to meeting accessibility regulations
- **Publisher:** Jisc
- **Version or date:** living guidance
- **Link:** https://jisc.ac.uk/guides/practical-steps-to-meeting-accessibility-regulations
- **Access date:** 2026-11-30
- **Verification:** Summary checked. Found: names WCAG 2.2 AA and advises listing unmet criteria in the statement. Sector guidance, not law. The full text is read before Phase 3
- **Purpose:** what UK universities expect in an accessibility statement
- **Used in:** `docs/standards-baseline.md`; `docs/project-plan.md` (BR20)

### UK accessibility regulations 2018: legislation

- **Title:** The Public Sector Bodies (Websites and Mobile Applications) (No. 2) Accessibility Regulations 2018, SI 2018/852
- **Publisher:** UK legislation (legislation.gov.uk)
- **Version or date:** 2018
- **Link:** https://www.legislation.gov.uk/uksi/2018/852/pdfs/uksi_20180852_en.pdf
- **Access date:** none yet
- **Verification:** To read before the Phase 4 accessibility check
- **Purpose:** scope and obligations for UK public-sector institutions
- **Used in:** `docs/project-plan.md` (BR20); `docs/standards-baseline.md`

### EU Web Accessibility Directive

- **Title:** Directive (EU) 2016/2102 on the accessibility of the websites and mobile applications of public sector bodies
- **Publisher:** European Union, Official Journal
- **Version or date:** 26 October 2016
- **Link:** https://eur-lex.europa.eu/eli/dir/2016/2102/oj
- **Access date:** none yet
- **Verification:** To read before the Phase 4 accessibility check
- **Purpose:** accessibility obligations of EU public-sector institutions
- **Used in:** `docs/project-plan.md` (BR20); `docs/ui-plan.md`; `docs/standards-baseline.md`

### EN 301 549 harmonisation decision

- **Title:** Commission Implementing Decision (EU) 2021/1339, harmonised standard EN 301 549 V3.2.1
- **Publisher:** European Commission, Official Journal
- **Version or date:** 2021
- **Link:** https://eur-lex.europa.eu/eli/dec_impl/2021/1339/oj
- **Access date:** none yet
- **Verification:** To read before the Phase 4 accessibility check
- **Purpose:** the EU route to a presumption of conformity for accessibility evidence
- **Used in:** `docs/project-plan.md` (BR20); `docs/ui-plan.md`; `docs/standards-baseline.md`

### WCAG 2.2

- **Title:** Web Content Accessibility Guidelines (WCAG) 2.2, conformance requirements
- **Publisher:** W3C
- **Version or date:** W3C Recommendation
- **Link:** https://www.w3.org/TR/WCAG22/
- **Access date:** none yet
- **Verification:** To read before Phase 3
- **Purpose:** the accessibility target and what conformance covers
- **Used in:** `docs/project-plan.md` (BR20); `docs/ui-plan.md`; `docs/standards-baseline.md`

### WCAG 2.2: contrast

- **Title:** Understanding Success Criterion 1.4.3, Contrast (Minimum); Understanding Success Criterion 1.4.11, Non-text Contrast
- **Publisher:** W3C Web Accessibility Initiative
- **Version or date:** the WCAG 2.2 page for 1.4.3; the WCAG 2.1 page for 1.4.11
- **Link:** https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html; https://www.w3.org/WAI/WCAG21/Understanding/non-text-contrast.html
- **Access date:** 2026-12-17, through web search
- **Verification:** Summary checked. Found: 4.5:1 for text other than large text, 3:1 for what identifies a control, ratios treated as thresholds, and an exception for text in a logo that does not extend to other brand colours. The 2.2 page for 1.4.11 is read before the first screen
- **Purpose:** the contrast limits for the theme. The ratios were calculated from the colour values with the WCAG relative luminance formula
- **Used in:** `docs/ui-plan.md` (theme and logo)

### Inter typeface

- **Title:** Inter
- **Publisher:** The Inter Project Authors (Rasmus Andersson)
- **Version or date:** the release is chosen and recorded when the font is added
- **Link:** https://github.com/rsms/inter; https://rsms.me/inter/
- **Access date:** 2026-12-17, through web search
- **Verification:** Summary checked. Found: SIL Open Font License 1.1, bundling with a product allowed, and hosting the files yourself supported. The license text was not read. The full text is read before the typeface is added
- **Purpose:** the typeface of the interface and the right to serve it
- **Used in:** `docs/ui-plan.md` (theme and logo)

### Vora office intelligence automation: front end

- **Title:** vora-office-intelligence-automation, `frontend/src/styles.css` and `frontend/src/theme.ts`
- **Publisher:** Chathuranga Sudusinghe
- **Version or date:** branch `dev` at `a3f3e9436d1c3d6d255d34abd9501378603794cc`
- **Link:** https://github.com/chathuranga-sudusinghe/vora-office-intelligence-automation/tree/a3f3e9436d1c3d6d255d34abd9501378603794cc/frontend/src
- **Access date:** 2026-12-17
- **Verification:** Read: the colour values and the theme choice were read in the files named
- **Purpose:** the shared Vora colours, typeface and themes (D38)
- **Used in:** `docs/ui-plan.md` (theme and logo)

### DfE: accessibility regulations

- **Title:** Accessibility regulations (Public Sector Bodies Accessibility Regulations 2018)
- **Publisher:** Department for Education (UK)
- **Version or date:** living guidance
- **Link:** https://accessibility.education.gov.uk/standards/accessibility-regulations
- **Access date:** 2026-11-30
- **Verification:** Summary checked (application dates for websites and mobile applications). Guidance, not law. The full text is read before Phase 3
- **Purpose:** when the regulations applied to websites and mobile applications
- **Used in:** `docs/standards-baseline.md`

## Assistant, retrieval and evaluation

### LangGraph documentation: interrupts and persistence

- **Title:** LangGraph documentation, "Interrupts" and "Persistence"
- **Publisher:** LangChain
- **Version or date:** living documentation; no version recorded
- **Link:** https://docs.langchain.com/oss/python/langgraph/interrupts; https://docs.langchain.com/oss/python/langgraph/persistence
- **Access date:** none yet
- **Verification:** To read before Phase 5, including the statement that a resumed node may re-run code that came before the pause, which a review on 2026-11-30 reported from the "Interrupts" page
- **Purpose:** pause and resume for human approval, PostgreSQL checkpoints, idempotency of side effects
- **Used in:** `docs/project-plan.md` (decisions, assistant workflow and approvals, Phases 5 and 7)

### Anthropic documentation: tool use, pricing and data retention

- **Title:** Claude documentation ("Define tools", "Pricing") and Anthropic privacy guidance on data retention
- **Publisher:** Anthropic
- **Version or date:** living documentation; no version recorded
- **Link:** https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools; https://platform.claude.com/docs/en/about-claude/pricing; https://platform.claude.com/docs/en/about-claude/models/overview; https://privacy.claude.com/en/articles/7996866-how-long-do-you-store-my-organization-s-data
- **Access date:** none yet
- **Verification:** To read before Phase 5
- **Purpose:** tool definitions for the assistant, cost limits, what the provider keeps, and the current model list for confirming the model ID in D21
- **Used in:** `docs/project-plan.md` (decisions, non-functional requirements, risks, Phase 5)

### Retrieval evaluation measures

- **Title:** *Introduction to Information Retrieval*, Chapter 8, "Evaluation in information retrieval" (precision, recall, and ranked retrieval results)
- **Publisher:** Cambridge University Press (Manning, Raghavan and Schütze)
- **Version or date:** 2008; online edition
- **Link:** https://nlp.stanford.edu/IR-book/html/htmledition/evaluation-in-information-retrieval-1.html
- **Access date:** none yet
- **Verification:** To read before Phase 6
- **Purpose:** definitions of precision and recall over the top K ranked results, used for Hit@K, Recall@K and Precision@K (decision D12). Not used for MRR@K, which has its own entry
- **Used in:** `docs/project-plan.md` (decisions, non-functional requirements, retrieval evaluation, Phase 6); `docs/rag-plan.md`

### LangSmith documentation

- **Title:** LangSmith documentation: observability (tracing), evaluation, data retention and hiding inputs and outputs of traces
- **Publisher:** LangChain, Inc.
- **Version or date:** living documentation; no version recorded
- **Link:** https://docs.smith.langchain.com/
- **Access date:** none yet
- **Verification:** To read before Phase 5
- **Purpose:** tracing and evaluation of the LangGraph assistant in a private account, access control, data region and retention settings (decision D16)
- **Used in:** `docs/project-plan.md` (decisions); `docs/rag-plan.md` (security and privacy)

### Mean reciprocal rank

- **Title:** "The TREC-8 Question Answering Track Report" (Ellen M. Voorhees), in *The Eighth Text REtrieval Conference (TREC-8)*, NIST Special Publication 500-246
- **Publisher:** National Institute of Standards and Technology (NIST)
- **Version or date:** 2000
- **Link:** https://trec.nist.gov/pubs/trec8/papers/qa_report.pdf
- **Access date:** none yet
- **Verification:** To read before Phase 6
- **Purpose:** the definition of mean reciprocal rank, used for MRR@K (decision D12)
- **Used in:** `docs/project-plan.md` (decisions); `docs/rag-plan.md` (retrieval evaluation)

### OWASP Top 10 for LLM Applications 2026

- **Title:** OWASP GenAI LLM Top 10, 2026 edition
- **Publisher:** OWASP GenAI Security Project
- **Version or date:** 2026 edition, released August 2026
- **Link:** https://genai.owasp.org/resource/owasp-genai-llm-top-10-2026/
- **Access date:** 2026-11-30
- **Verification:** Summary checked: the project pages; release date reported as 3 or 4 August 2026. The full text is read before the first assistant release
- **Purpose:** LLM security checklist
- **Used in:** `docs/standards-baseline.md`; `docs/project-plan.md` (non-functional requirements, risks, Phase 9); `docs/rag-plan.md`; `docs/ui-plan.md` (security)

### NCSC guidelines for secure AI system development

- **Title:** Guidelines for secure AI system development
- **Publisher:** National Cyber Security Centre (UK), with CISA and international partners
- **Version or date:** 27 November 2023
- **Link:** https://www.ncsc.gov.uk/collection/guidelines-secure-ai-system-development
- **Access date:** 2026-11-30
- **Verification:** Summary checked: the NCSC pages. Found: four stages (secure design, development, deployment, operation and maintenance). The full text is read before the first assistant release
- **Purpose:** secure AI development and operation
- **Used in:** `docs/standards-baseline.md`; `docs/project-plan.md` (BR19, non-functional requirements, Phase 9)

### OWASP agentic AI guidance

- **Title:** OWASP GenAI Security Project initiatives, including guidance for agentic applications
- **Publisher:** OWASP GenAI Security Project
- **Version or date:** living page
- **Link:** https://genai.owasp.org/initiatives/
- **Access date:** none yet
- **Verification:** To read before Phase 7
- **Purpose:** the Phase 7 threat model
- **Used in:** `docs/project-plan.md` (Phase 7); `docs/standards-baseline.md`

### LangSmith: hiding inputs and outputs

- **Title:** Prevent logging of sensitive data in traces
- **Publisher:** LangChain, Inc.
- **Version or date:** living documentation
- **Link:** https://docs.langchain.com/langsmith/mask-inputs-outputs
- **Access date:** none yet
- **Verification:** To read before Phase 5
- **Purpose:** the trace policy
- **Used in:** `docs/project-plan.md` (D16, outbound data)

### Anthropic: Claude Opus 5.5

- **Title:** What's new in Claude Opus 5.5
- **Publisher:** Anthropic
- **Version or date:** living documentation
- **Link:** https://platform.claude.com/docs/en/models/opus-5-5/whats-new-opus-5-5
- **Access date:** none yet
- **Verification:** To read before Phase 5. A review on 2026-11-30 reported that the model ID appears in Anthropic's model documentation
- **Purpose:** the model ID in D21
- **Used in:** `docs/project-plan.md` (D21)

### Anthropic: API errors

- **Title:** Claude API documentation, "Errors" (HTTP errors, including 529 `overloaded_error`)
- **Publisher:** Anthropic
- **Version or date:** living documentation
- **Link:** https://platform.claude.com/docs/en/api/errors
- **Access date:** none yet
- **Verification:** To read before Phase 5. A review on 2026-12-02 reported that the API documents 529 `overloaded_error` among its HTTP errors
- **Purpose:** the provider-specific list of retryable responses
- **Used in:** `docs/project-plan.md` (model-call resilience and work queue)

## Resilience

### AWS Prescriptive Guidance: retry with backoff

- **Title:** Retry with backoff pattern (Cloud design patterns, architectures and implementations)
- **Publisher:** Amazon Web Services
- **Version or date:** living documentation
- **Link:** https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/retry-backoff.html
- **Access date:** 2026-12-02
- **Verification:** Summary checked. Found: retries for transient errors, backoff to avoid degrading the service, and that retried operations should be idempotent. A review on 2026-12-02 reported checking the official text directly: "Applicability" and "Issues and considerations". The full text is read before Phase 5
- **Purpose:** retry rules and the idempotency of retried work
- **Used in:** `docs/project-plan.md` (decision D33, BR25, model-call resilience and work queue)

### AWS Well-Architected: control and limit retry calls

- **Title:** REL05-BP03 Control and limit retry calls (AWS Well-Architected Framework, Reliability pillar)
- **Publisher:** Amazon Web Services
- **Version or date:** living documentation
- **Link:** https://docs.aws.amazon.com/wellarchitected/latest/framework/rel_mitigate_interaction_failure_limit_retries.html
- **Access date:** 2026-12-02
- **Verification:** Summary checked. Found: exponential backoff with jitter, a maximum number of attempts, and that all three are needed together. A review on 2026-12-02 reported checking the official text directly: "Common anti-patterns" and "Implementation guidance", including avoiding retries at several layers. The full text is read before Phase 5
- **Purpose:** the retry limit, backoff and jitter
- **Used in:** `docs/project-plan.md` (decision D33, BR25, model-call resilience and work queue)

### Amazon Builders' Library: timeouts, retries and backoff with jitter

- **Title:** Timeouts, retries, and backoff with jitter
- **Publisher:** Amazon Web Services (Amazon Builders' Library)
- **Version or date:** published 2019-12-05
- **Link:** https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/
- **Access date:** 2026-12-02
- **Verification:** Summary checked. A review on 2026-12-02 reported checking the official text directly: the sections "Failures Happen" and "Retries and backoff" support bounded retries, backoff with jitter, and caution when retrying calls with side effects, for which idempotency tokens are one remedy. They do not say that only idempotent operations may be retried. The full text is read before Phase 5
- **Purpose:** background for timeouts and jittered backoff
- **Used in:** `docs/project-plan.md` (decision D33, BR25, model-call resilience and work queue)

### Azure Architecture Center: Circuit Breaker pattern

- **Title:** Circuit Breaker pattern
- **Publisher:** Microsoft (Azure Architecture Center)
- **Version or date:** living documentation
- **Link:** https://learn.microsoft.com/azure/architecture/patterns/circuit-breaker
- **Access date:** 2026-12-02
- **Verification:** Summary checked. Found: the closed, open and half-open states, a time-based failure counter, and combining the pattern with retries. A review on 2026-12-02 reported checking the official text directly: "Solution" and "Problems and considerations" (page updated 2025-03-21), including consulting the breaker during retries; sharing its state across tasks is this project's choice. The full text is read before Phase 5
- **Purpose:** the circuit breaker in the model gateway
- **Used in:** `docs/project-plan.md` (decision D33, BR25, model-call resilience and work queue)

### RFC 9110: Retry-After

- **Title:** RFC 9110, HTTP Semantics, section 10.2.3 (Retry-After)
- **Publisher:** IETF (RFC Editor)
- **Version or date:** June 2022
- **Link:** https://www.rfc-editor.org/rfc/rfc9110#section-10.2.3
- **Access date:** 2026-12-02
- **Verification:** Summary checked. Found: the section location and that the field holds a delay in seconds or an HTTP date. A review on 2026-12-02 reported checking the official text directly: section 10.2.3 allows an HTTP date or a number of seconds; it also cites section 15.6.2 on 501 (Not Implemented). The full text is read before Phase 5
- **Purpose:** the format of `Retry-After` and the meaning of status codes such as 501; which responses are retried is this project's policy
- **Used in:** `docs/project-plan.md` (decision D33, BR25, model-call resilience and work queue)

### Anthropic: Python SDK retries

- **Title:** Claude documentation, Python SDK, "Retries"
- **Publisher:** Anthropic
- **Version or date:** living documentation
- **Link:** https://platform.claude.com/docs/en/cli-sdks-libraries/sdks/python#retries
- **Access date:** none yet
- **Verification:** To read before Phase 5. A review on 2026-12-02 reported that the SDK retries some errors, including 5xx, by default
- **Purpose:** turning off the SDK's own retries so that the model gateway controls every attempt
- **Used in:** `docs/project-plan.md` (model-call resilience and work queue)

## Delivery and cloud

### AWS: OIDC identity providers for GitHub Actions

- **Title:** Create an OpenID Connect (OIDC) identity provider in IAM
- **Publisher:** Amazon Web Services
- **Version or date:** living documentation; no version recorded
- **Link:** https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_providers_create_oidc.html
- **Access date:** none yet
- **Verification:** To read before Phase 4
- **Purpose:** short-lived credentials for the workflows
- **Used in:** `docs/project-plan.md` (delivery pipelines)

### AWS: Amazon ECS on AWS Fargate

- **Title:** Amazon ECS on AWS Fargate
- **Publisher:** Amazon Web Services
- **Version or date:** living documentation; no version recorded
- **Link:** https://docs.aws.amazon.com/AmazonECS/latest/developerguide/AWS_Fargate.html
- **Access date:** none yet
- **Verification:** To read before Phase 4
- **Purpose:** the container services
- **Used in:** `docs/project-plan.md` (AWS deployment)

### AWS: RDS for PostgreSQL extensions

- **Title:** Amazon RDS for PostgreSQL supported extensions (including pgvector)
- **Publisher:** Amazon Web Services
- **Version or date:** living documentation; no version recorded
- **Link:** https://docs.aws.amazon.com/AmazonRDS/latest/PostgreSQLReleaseNotes/postgresql-extensions.html
- **Access date:** none yet
- **Verification:** To read before Phase 4
- **Purpose:** whether the chosen RDS for PostgreSQL version offers pgvector
- **Used in:** `docs/project-plan.md` (AWS deployment, Phase 4)

### AWS Secrets Manager

- **Title:** What is AWS Secrets Manager?
- **Publisher:** Amazon Web Services
- **Version or date:** living documentation; no version recorded
- **Link:** https://docs.aws.amazon.com/secretsmanager/latest/userguide/intro.html
- **Access date:** none yet
- **Verification:** To read before Phase 4
- **Purpose:** secrets read at run time
- **Used in:** `docs/project-plan.md` (AWS deployment)

### AWS: Application Load Balancer HTTPS listeners

- **Title:** Create an HTTPS listener for your Application Load Balancer
- **Publisher:** Amazon Web Services
- **Version or date:** living documentation; no version recorded
- **Link:** https://docs.aws.amazon.com/elasticloadbalancing/latest/application/create-https-listener.html
- **Access date:** none yet
- **Verification:** To read before Phase 4
- **Purpose:** the HTTPS listener and its certificate
- **Used in:** `docs/project-plan.md` (AWS deployment)

### AWS: Route 53 alias records for load balancers

- **Title:** Routing traffic to an ELB load balancer
- **Publisher:** Amazon Web Services
- **Version or date:** living documentation; no version recorded
- **Link:** https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-to-elb-load-balancer.html
- **Access date:** none yet
- **Verification:** To read before Phase 4
- **Purpose:** name lookup to the load balancer
- **Used in:** `docs/project-plan.md` (AWS deployment)

### AWS: RDS for PostgreSQL release calendar

- **Title:** Release calendars for Amazon RDS for PostgreSQL, and the announcement of major version 18
- **Publisher:** Amazon Web Services
- **Version or date:** living documentation; the announcement is of 14 November 2025
- **Link:** https://docs.aws.amazon.com/AmazonRDS/latest/PostgreSQLReleaseNotes/postgresql-release-calendar.html; https://aws.amazon.com/about-aws/whats-new/2025/11/amazon-rds-postgresql-major-version-18
- **Access date:** 2026-12-19, through web search
- **Verification:** Summary checked. Found: RDS offers PostgreSQL 18 since 14 November 2025, with standard support until 28 February 2031, and included pgvector 0.8.1 in 18.1 and 18.2. The calendar was seen in its copy on the AWS China site, whose list of minor versions may be out of date. The calendar listed no production release of PostgreSQL 19; its preview has its own entry below. The versions are checked again in Phase 4
- **Purpose:** choosing a major version that the planned production service offers
- **Used in:** `docs/project-plan.md` (D24, D40)

### AWS: PostgreSQL 19 in the RDS preview environment

- **Title:** RDS PostgreSQL now supports PostgreSQL 19.0 in the Amazon RDS Database Preview Environment
- **Publisher:** Amazon Web Services
- **Version or date:** November 2026
- **Link:** https://aws.amazon.com/about-aws/whats-new/2026/11/postgresql-19-amazon-rds-database-preview-environment/
- **Access date:** 2026-12-20, through web search
- **Verification:** Summary checked. Found: PostgreSQL 19.0 is offered for evaluation in the preview environment. A preview database is deleted after at most 60 days, and its snapshots cannot be copied to production
- **Purpose:** why PostgreSQL 19 is not chosen yet
- **Used in:** `docs/project-plan.md` (D40)

### Docker port publishing

- **Title:** Docker documentation, "Port publishing and mapping"
- **Publisher:** Docker Inc.
- **Version or date:** living documentation; no version recorded
- **Link:** https://docs.docker.com/engine/network/port-publishing/
- **Access date:** 2026-12-20, through web search
- **Verification:** Summary checked. Found: in releases before 28.0.0, hosts on the same layer 2 network segment can reach ports published to localhost
- **Purpose:** the lowest Docker Engine version for the local database
- **Used in:** `README.md`

### Docker Compose: variable interpolation

- **Title:** Docker documentation, "Set, use, and manage variables in a Compose file with interpolation"
- **Publisher:** Docker Inc.
- **Version or date:** living documentation; no version recorded
- **Link:** https://docs.docker.com/compose/how-tos/environment-variables/variable-interpolation/
- **Access date:** 2026-12-19, through web search
- **Verification:** Summary checked. Found: `${VAR:?error}` stops with an error when the variable is missing or empty; Compose reads `.env` in the project folder, and a shell variable takes precedence over it
- **Purpose:** refusing to start without a password
- **Used in:** `docker-compose.yml`

### Docker Compose startup order

- **Title:** Docker documentation, "Control startup and shutdown order in Compose"
- **Publisher:** Docker Inc.
- **Version or date:** living documentation; no version recorded
- **Link:** https://docs.docker.com/compose/how-tos/startup-order/
- **Access date:** none yet
- **Verification:** To read before Phase 2
- **Purpose:** candidate for Phase 2: starting services only after the local PostgreSQL container is healthy. Not yet a requirement
- **Used in:** `docs/project-plan.md` (decisions, Phase 2)

### GitHub Actions: secure use and workflow lock files

- **Title:** GitHub documentation, "Secure use reference" and "Workflow dependency lockfiles"
- **Publisher:** GitHub
- **Version or date:** living documentation; no version recorded
- **Link:** https://docs.github.com/en/actions/reference/security/secure-use; https://docs.github.com/en/actions/concepts/security/workflow-dependency-lockfiles
- **Access date:** 2026-12-18
- **Verification:** Read: least privilege for the workflow token, pinning to a full commit SHA, the risk of `pull_request_target`, and lock files, which GitHub now prefers to SHA pins and which also cover actions called by other actions
- **Purpose:** permissions, triggers and action pins
- **Used in:** `.github/workflows/ci.yml`; `docs/project-plan.md` (delivery pipelines)

### GitHub Actions: workflow syntax, caching and required checks

- **Title:** GitHub documentation, "Workflow syntax for GitHub Actions", "Dependency caching reference" and "Troubleshooting required status checks"
- **Publisher:** GitHub
- **Version or date:** living documentation; no version recorded
- **Link:** https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax; https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching; https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/collaborating-on-repositories-with-code-quality-features/troubleshooting-required-status-checks
- **Access date:** 2026-12-18
- **Verification:** Read: a permission that is not listed is set to none; concurrency groups; cache scope and cache poisoning; a workflow skipped by a path filter leaves its check pending, while a skipped job counts as passed, so a gate job needs `always()`
- **Purpose:** permissions, concurrency, no cache, no path filters and the gate job
- **Used in:** `.github/workflows/ci.yml`; `docs/project-plan.md` (delivery pipelines)

### GitHub Actions: repository settings

- **Title:** GitHub documentation, "Managing GitHub Actions settings for a repository"
- **Publisher:** GitHub
- **Version or date:** living documentation; no version recorded
- **Link:** https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository
- **Access date:** 2026-12-18
- **Verification:** Read: allowed actions, the full-SHA requirement, approval of fork runs, and default token permissions
- **Purpose:** the Actions settings of this repository
- **Used in:** `docs/planning/framework-adoption.md` (repository settings)

### GitHub Actions: Ubuntu runner images

- **Title:** "Ubuntu 26 generally available and latest migration"; the software lists of the Ubuntu 24.04 and 26.04 images
- **Publisher:** GitHub
- **Version or date:** 2026-09-17; images 20261129.29.1 (24.04) and 20261214.36.1 (26.04)
- **Link:** https://github.blog/changelog/2026-09-17-ubuntu-26-generally-available-and-latest-migration; https://github.com/actions/runner-images
- **Access date:** 2026-12-18
- **Verification:** Read: `ubuntu-latest` moved to 26.04 between October 19 and November 19, 2026. The system Python is 3.12.3 on 24.04 and 3.14.4 on 26.04. How long 24.04 will be supported was not checked
- **Purpose:** the runner image
- **Used in:** `.github/workflows/ci.yml`; `docs/project-plan.md` (delivery pipelines)

### GitHub Actions used by CI

- **Title:** `actions/checkout`, `actions/setup-node` and `astral-sh/setup-uv`
- **Publisher:** GitHub (first two); Astral
- **Version or date:** v7.0.1, commit `3d3c42e5aac5ba805825da76410c181273ba90b1`; v7.2.0, commit `8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce`; v10.4.2, commit `36300bab3f61b84e19f32b6bd26b7897f3c7e951`. Each was the latest release
- **Link:** https://github.com/actions/checkout/releases/tag/v7.0.1; https://github.com/actions/setup-node/releases/tag/v7.2.0; https://github.com/astral-sh/setup-uv/releases/tag/v10.4.2
- **Access date:** 2026-12-18
- **Verification:** Partly read: the release pages show these commits, and `action.yml` was read at each one. All three run on Node.js and call no other action. `setup-node` caches by itself when a `package.json` in the repository root names npm (read in `src/main.ts`); this repository has none there, so turning the cache off is a precaution. `setup-uv` caches by itself on GitHub runners. `setup-uv` v10.4.2 holds checksums for uv up to 0.13.12. The rest of the actions' source code was not reviewed
- **Purpose:** checking out the repository and installing Node.js and uv
- **Used in:** `.github/workflows/ci.yml`

### uv: GHSA-hq85-5cpj-mr62

- **Title:** uv security advisory GHSA-hq85-5cpj-mr62 (CVE-2026-119327)
- **Publisher:** Astral
- **Version or date:** fixed in uv 0.13.4, released 2026-10-20
- **Link:** https://github.com/astral-sh/uv/security/advisories/GHSA-hq85-5cpj-mr62
- **Access date:** 2026-12-18
- **Verification:** Read: uv before 0.13.4 trusts a root certificate authority whose intermediate keys were compromised. The severity is high
- **Purpose:** the lowest uv release to use, and the uv version in CI
- **Used in:** `README.md`; `.github/workflows/ci.yml`

### uv: audit

- **Title:** uv documentation, command reference (`uv audit`), "Settings" (`audit`) and "Preview features"; uv issue 22102
- **Publisher:** Astral
- **Version or date:** living documentation; the tool used was uv 0.13.12
- **Link:** https://docs.astral.sh/uv/reference/cli/; https://docs.astral.sh/uv/reference/settings/; https://docs.astral.sh/uv/concepts/preview/; https://github.com/astral-sh/uv/issues/22102
- **Access date:** 2026-12-19, through web search
- **Verification:** Partly read: the pages were not read in full. The built-in help of uv 0.13.12 was read: `--locked`, the OSV service as the default, `--ignore-until-fixed`, and no severity option. Found through search: the command is a preview feature; `ignore-until-fixed` leaves out a vulnerability only while it has no fix; the issue, open in the results, reports a clean result when the service returns fewer answers than it was asked for. On 2026-12-19 the command ended with exit code 1 for a known vulnerability and 2 when the service could not be reached. Its output also covers adverse project statuses; which service supplies them was not checked
- **Purpose:** scanning `uv.lock` for known vulnerabilities (INT-3)
- **Used in:** `.github/workflows/ci.yml`; `AGENTS.md`; `CONTRIBUTING.md`; `docs/project-plan.md` (delivery pipelines); `docs/planning/framework-adoption.md` (dependency findings)

### npm audit

- **Title:** npm documentation, `npm audit`
- **Publisher:** npm, Inc. (GitHub)
- **Version or date:** living documentation; the tool used is npm 11.21.3
- **Link:** https://docs.npmjs.com/cli/audit/; https://docs.npmjs.com/cli/v11/commands/npm-audit/
- **Access date:** 2026-12-19, through web search
- **Verification:** Summary checked; the search did not show the page for version 11. Found: the command exits with an error code when it finds a vulnerability; `--audit-level` sets the lowest level that fails and does not filter the report; `--package-lock-only` uses the lock file and ignores `node_modules`. On 2026-12-19 the command ended with exit code 1 for a critical vulnerability, and also when the registry could not be reached. Found through search, partly in other projects: npm uses a bulk request with package names and versions first and a second request as a fallback, and `npm ci` sends an audit request by default. A review on 2026-12-19 read the version 11 page and reported that the fallback sends the full lock file tree and details of the environment; this was not confirmed separately
- **Purpose:** scanning `package-lock.json` for known vulnerabilities (INT-3)
- **Used in:** `.github/workflows/ci.yml`; `AGENTS.md`; `CONTRIBUTING.md`; `docs/project-plan.md` (delivery pipelines); `docs/ui-plan.md` (tooling)

### Dependabot: version updates

- **Title:** GitHub documentation, "Dependabot options reference" and "Dependabot supported ecosystems and repositories"; uv documentation, "Using uv with Dependabot"
- **Publisher:** GitHub; Astral
- **Version or date:** living documentation; no version recorded
- **Link:** https://docs.github.com/en/code-security/reference/supply-chain-security/dependabot-options-reference; https://docs.github.com/en/code-security/reference/supply-chain-security/supported-ecosystems-and-repositories; https://docs.astral.sh/uv/guides/integration/dependabot/; https://github.com/dependabot/dependabot-core/pull/16639; https://github.com/MyCookie/tuner/issues/172
- **Access date:** 2026-12-19, through web search
- **Verification:** Summary checked. Found: `uv` is a supported ecosystem, listed with version 0.11; `monthly` is a valid interval; `default-days` sets the wait after a release, from 1 to 90 days; groups take `minor`, `patch` and `major`; `ignore` takes `version-update:semver-*` values. A change in Dependabot's repository moves its uv to 0.13.4, and a note of another project from November 2026 reports 0.13.7; the log of the first run in this repository, on 2026-12-19, also shows uv 0.13.7. A review on 2026-12-19 reported that the wait is documented for all three ecosystems. Not confirmed: the `commit-message` option
- **Purpose:** monthly version updates
- **Used in:** `.github/dependabot.yml`; `CONTRIBUTING.md`; `docs/project-plan.md` (delivery pipelines); `docs/planning/framework-adoption.md` (verification)

### Dependabot: auto-triage rules

- **Title:** GitHub documentation, "Dependabot auto-triage rules" and "Using GitHub preset rules to prioritize Dependabot alerts"
- **Publisher:** GitHub
- **Version or date:** living documentation; no version recorded
- **Link:** https://docs.github.com/en/code-security/concepts/supply-chain-security/dependabot-auto-triage-rules; https://docs.github.com/en/code-security/dependabot/dependabot-auto-triage-rules/using-github-preset-rules-to-prioritize-dependabot-alerts
- **Access date:** 2026-12-19, through web search
- **Verification:** Summary checked. Found: a GitHub preset dismisses certain low-impact alerts for npm packages used only in development; it is on by default for public repositories; dismissed alerts stay listed and can be reopened. The settings page, read on 2026-12-19, shows that this preset is the rule enabled in this repository
- **Purpose:** what the enabled auto-triage rule may hide
- **Used in:** `docs/planning/framework-adoption.md` (repository settings)

### GitHub Actions: status check functions

- **Title:** GitHub documentation, "Evaluate expressions in workflows and actions"
- **Publisher:** GitHub
- **Version or date:** living documentation; no version recorded
- **Link:** https://docs.github.com/en/actions/reference/workflows-and-actions/expressions
- **Access date:** 2026-12-19, through web search
- **Verification:** Summary checked. Found: a step runs only after the earlier steps succeed unless its condition has a status function, and `!cancelled()` is recommended for a step that runs whether or not they succeed
- **Purpose:** running the second scan when the first one fails
- **Used in:** `.github/workflows/ci.yml`

### OSV-Scanner

- **Title:** OSV-Scanner documentation, "Configuration"
- **Publisher:** Google
- **Version or date:** living documentation; no version recorded
- **Link:** https://google.github.io/osv-scanner/configuration/
- **Access date:** 2026-12-19, through web search
- **Verification:** Summary checked: only search results for an issue proposal, which say that the scanner can ignore an advisory with a reason and an end date. Whether the released scanner does so is not confirmed. Its documentation is read before it is used
- **Purpose:** the fallback scanner, not used
- **Used in:** `docs/project-plan.md` (delivery pipelines)

### GitHub Actions PostgreSQL service containers

- **Title:** GitHub documentation, "Creating PostgreSQL service containers"
- **Publisher:** GitHub
- **Version or date:** living documentation; no version recorded
- **Link:** https://docs.github.com/en/actions/tutorials/use-containerized-services/create-postgresql-service-containers
- **Access date:** none yet
- **Verification:** To read before Phase 2
- **Purpose:** the same database as a service container in CI
- **Used in:** `docs/project-plan.md` (delivery pipelines, Phase 2)

### AWS Well-Architected Generative AI Lens

- **Title:** AWS Well-Architected Framework: Generative AI Lens
- **Publisher:** Amazon Web Services
- **Version or date:** Generative AI Lens published April 2025, updated 19 November 2025
- **Link:** https://docs.aws.amazon.com/wellarchitected/latest/generative-ai-lens/generative-ai-lens.html
- **Access date:** 2026-11-30
- **Verification:** Summary checked: the AWS documentation page. The full text is read before Phase 4
- **Purpose:** architecture reviews before Phases 4 and 5
- **Used in:** `docs/standards-baseline.md`

### AWS: NAT gateways and load balancer target groups

- **Title:** NAT gateway basics; Target groups for Application Load Balancers; Troubleshoot Application Load Balancers
- **Publisher:** Amazon Web Services
- **Version or date:** living documentation
- **Link:** https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-basics.html; https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-target-groups.html; https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-troubleshooting.html
- **Access date:** none yet
- **Verification:** To read before Phase 4
- **Purpose:** egress control, TLS to the tasks and the hostname check before cutover
- **Used in:** `docs/project-plan.md` (AWS deployment)

### AWS Responsible AI Lens

- **Title:** AWS Well-Architected Framework: Responsible AI Lens
- **Publisher:** Amazon Web Services
- **Version or date:** November 2025
- **Link:** https://docs.aws.amazon.com/wellarchitected/latest/responsible-ai-lens/responsible-ai-lens.html
- **Access date:** none yet
- **Verification:** To read before Phase 4
- **Purpose:** architecture review before Phases 4 and 5
- **Used in:** `docs/standards-baseline.md`

### GitHub Actions deployment protection rules

- **Title:** Control deployments (deployment protection rules)
- **Publisher:** GitHub
- **Version or date:** living documentation
- **Link:** https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/control-deployments
- **Access date:** none yet
- **Verification:** To read before Phase 4
- **Purpose:** making the release evidence a deployment prerequisite
- **Used in:** `docs/project-plan.md` (delivery pipelines)

### Creating rulesets for a repository

- **Title:** Creating rulesets for a repository
- **Publisher:** GitHub
- **Version or date:** undated online documentation
- **Link:** https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/creating-rulesets-for-a-repository
- **Access date:** 2026-12-17
- **Verification:** Summary checked. Search results from GitHub's documentation say that rulesets work on public repositories with GitHub Free, and on private ones only with a paid plan
- **Purpose:** when the branch rules can be applied
- **Used in:** `docs/planning/framework-adoption.md`

### Opting into or out of the GitHub Archive Program for your public repository

- **Title:** Opting into or out of the GitHub Archive Program for your public repository
- **Publisher:** GitHub
- **Version or date:** undated online documentation
- **Link:** https://docs.github.com/en/get-started/archiving-your-github-personal-account-and-public-repositories/opting-into-or-out-of-the-github-archive-program-for-your-public-repository
- **Access date:** 2026-12-17
- **Verification:** Summary checked. It says that administrators of a public repository change "Preserve this repository" under Features, and that opting out covers future archives
- **Purpose:** the archive setting
- **Used in:** `docs/planning/framework-adoption.md`

### Enabling push protection for your repository

- **Title:** Enabling push protection for your repository
- **Publisher:** GitHub
- **Version or date:** undated online documentation
- **Link:** https://docs.github.com/en/code-security/secret-scanning/enabling-secret-scanning-features/enabling-push-protection-for-your-repository
- **Access date:** 2026-12-17
- **Verification:** Summary checked. Search results from GitHub's documentation say that secret scanning runs on public repositories without charge and that push protection must be enabled for a repository
- **Purpose:** repository security settings
- **Used in:** `docs/planning/framework-adoption.md`

## AI governance and risk

### EU AI Act: Article 50, Annex III, Article 6

- **Title:** Regulation (EU) 2024/1689 (Artificial Intelligence Act): Article 50 (transparency), Article 6 (classification of high-risk systems) and Annex III point 3 (education), with Commission guidance
- **Publisher:** European Commission (AI Act Service Desk; Commission FAQ on Article 50)
- **Version or date:** Regulation of 13 June 2024, as amended by the Digital Omnibus on AI (2026)
- **Link:** https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-50; https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-6; https://ai-act-service-desk.ec.europa.eu/en/ai-act/annex-3; https://ai-act-service-desk.ec.europa.eu/en/education-and-vocational-training; https://digital-strategy.ec.europa.eu/en/faqs/transparency-obligations-under-article-50-ai-act
- **Access date:** 2026-11-30
- **Verification:** Summary checked: the official pages. Found: Article 50(1) disclosure duty and its application from 2 August 2026; Annex III point 3(b) wording; Article 6(3) exception unavailable for profiling. Article 50(1) and 50(5) are read in full before Phase 5, and the rest before the first EU assistant release
- **Purpose:** AI disclosure requirement; classification question for the at-risk model
- **Used in:** `docs/standards-baseline.md`; `docs/project-plan.md` (BR14, D27, risks); `docs/ui-plan.md` (security)

### EU AI Act: Digital Omnibus on AI

- **Title:** Regulation (EU) 2026/1744 (Digital Omnibus on AI), amending Regulation (EU) 2024/1689: amended Article 113 (application dates) and Article 4 (AI literacy)
- **Publisher:** European Union, Official Journal (EUR-Lex)
- **Version or date:** published 24 July 2026; in force 27 July 2026
- **Link:** https://eur-lex.europa.eu/eli/reg/2026/1744/oj; https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=OJ%3AL_202601744
- **Access date:** 2026-11-30
- **Verification:** Summary checked: the EUR-Lex entry and its in-force status were checked through web search. The dates in amended Article 113 (2 December 2027 for Annex III systems, 2 August 2028 for Annex I systems) and the amended Article 4 wording are reported by several law firms and by a review that cited the Official Journal; the operative text was not read. The full text is read before the first EU assistant release
- **Purpose:** timing of the high-risk obligations; the AI-literacy duty
- **Used in:** `docs/standards-baseline.md`; `docs/project-plan.md` (BR21)

### ISO/IEC 42001:2023

- **Title:** ISO/IEC 42001:2023 Information technology — Artificial intelligence — Management system
- **Publisher:** ISO and IEC (JTC 1/SC 42)
- **Version or date:** Edition 1, 2023-12-18
- **Link:** https://www.iso.org/standard/42001
- **Access date:** 2026-11-30
- **Verification:** Summary checked: the official listing (scope, edition, date). The clauses were not read. The project aligns with it from freely available information, with no purchase. Certification or an audit is a separate decision
- **Purpose:** AI management system alignment
- **Used in:** `docs/standards-baseline.md`; `docs/project-plan.md` (BR17, D30)

### ISO/IEC 23894:2023

- **Title:** ISO/IEC 23894:2023 Information technology — Artificial intelligence — Guidance on risk management
- **Publisher:** ISO and IEC (JTC 1/SC 42)
- **Version or date:** 2023 edition
- **Link:** https://www.iso.org/committee/6794475/x/catalogue/ (the ISO/IEC JTC 1/SC 42 catalogue, as reported by review)
- **Access date:** 2026-11-30 (secondary listings only)
- **Verification:** Summary checked: secondary listings only; the ISO catalogue entry is not confirmed yet. The clauses were not read. The project aligns with it from freely available information, with no purchase. Certification or an audit is a separate decision
- **Purpose:** the method for the AI risk register
- **Used in:** `docs/standards-baseline.md`; `docs/project-plan.md` (BR17, D30)

### ISO/IEC 5338:2023

- **Title:** ISO/IEC 5338:2023 Information technology — Artificial intelligence — AI system life cycle processes
- **Publisher:** ISO and IEC (JTC 1/SC 42)
- **Version or date:** 2023 edition
- **Link:** https://www.iso.org/committee/6794475/x/catalogue/ (the ISO/IEC JTC 1/SC 42 catalogue, as reported by review)
- **Access date:** 2026-11-30 (secondary listings only)
- **Verification:** Summary checked: secondary listings only; the ISO catalogue entry is not confirmed yet. The clauses were not read. The project aligns with it from freely available information, with no purchase. Certification or an audit is a separate decision
- **Purpose:** the life-cycle stages the roadmap gates follow
- **Used in:** `docs/standards-baseline.md`; `docs/project-plan.md` (BR18, BR19)

### ISO/IEC 25059:2023

- **Title:** ISO/IEC 25059:2023 Software engineering — Systems and software Quality Requirements and Evaluation (SQuaRE) — Quality model for AI systems
- **Publisher:** ISO and IEC (JTC 1/SC 42)
- **Version or date:** 2023 edition
- **Link:** https://www.iso.org/committee/6794475/x/catalogue/ (the ISO/IEC JTC 1/SC 42 catalogue, as reported by review)
- **Access date:** 2026-11-30 (secondary listings only)
- **Verification:** Summary checked: secondary listings only; the ISO catalogue entry is not confirmed yet. The clauses were not read. The project aligns with it from freely available information, with no purchase. Certification or an audit is a separate decision
- **Purpose:** quality characteristics for the requirements and the evaluation
- **Used in:** `docs/standards-baseline.md`; `docs/project-plan.md` (non-functional requirements)

### NIST AI RMF 1.0

- **Title:** Artificial Intelligence Risk Management Framework (AI RMF 1.0), NIST AI 100-1
- **Publisher:** National Institute of Standards and Technology (US)
- **Version or date:** January 2023
- **Link:** https://www.nist.gov/itl/ai-risk-management-framework
- **Access date:** 2026-11-30
- **Verification:** To read before Phase 5. The NIST AI 600-1 publication page names it as the parent framework
- **Purpose:** the Govern, Map, Measure and Manage functions that structure the AI risk register
- **Used in:** `docs/standards-baseline.md`; `docs/project-plan.md` (BR17, D30, governance)

### NIST AI 600-1

- **Title:** Artificial Intelligence Risk Management Framework: Generative Artificial Intelligence Profile, NIST AI 600-1
- **Publisher:** National Institute of Standards and Technology (US)
- **Version or date:** 26 July 2024
- **Link:** https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf
- **Access date:** 2026-11-30
- **Verification:** Summary checked: the NIST publication page. Found: date, purpose and its 12 risks. The full text is read before Phase 5
- **Purpose:** generative AI risks checked against the assistant; re-evaluation on model changes
- **Used in:** `docs/standards-baseline.md`; `docs/project-plan.md` (BR17, BR18, governance)

### ISO/IEC 27001:2022

- **Title:** ISO/IEC 27001:2022 Information security, cybersecurity and privacy protection — Information security management systems — Requirements
- **Publisher:** ISO and IEC
- **Version or date:** 2022 edition
- **Link:** https://www.iso.org/standard/27001
- **Access date:** none yet
- **Verification:** To read before the supplier assurance decision (D28), from freely available information, with no purchase. Certification or an audit is a separate decision
- **Purpose:** supplier assurance (D28)
- **Used in:** `docs/standards-baseline.md`; `docs/project-plan.md` (D28)

### ISO/IEC 27002:2022

- **Title:** ISO/IEC 27002:2022 Information security, cybersecurity and privacy protection — Information security controls
- **Publisher:** ISO and IEC
- **Version or date:** 2022 edition
- **Link:** https://www.iso.org/standard/75652.html
- **Access date:** 2026-11-30, the catalogue entry through web search
- **Verification:** Summary checked: the catalogue entry (edition 3, February 2022), through web search on 2026-11-30. The clauses were not read. The project aligns with it from freely available information, with no purchase. Certification or an audit is a separate decision
- **Purpose:** security controls behind supplier assurance (D28)
- **Used in:** `docs/standards-baseline.md`

### Cyber Essentials

- **Title:** Cyber Essentials scheme
- **Publisher:** National Cyber Security Centre (UK)
- **Version or date:** living page
- **Link:** https://www.ncsc.gov.uk/cyberessentials/overview
- **Access date:** none yet
- **Verification:** To read before the supplier assurance decision (D28)
- **Purpose:** supplier assurance for UK public-sector institutions (D28)
- **Used in:** `docs/standards-baseline.md`; `docs/project-plan.md` (D28)

### EU AI Act: full text

- **Title:** Regulation (EU) 2024/1689 (Artificial Intelligence Act): Articles 5, 22, 25 to 27, 49, 72 and 73
- **Publisher:** European Union, Official Journal
- **Version or date:** 13 June 2024
- **Link:** https://eur-lex.europa.eu/eli/reg/2024/1689/oj/eng
- **Access date:** none yet
- **Verification:** To read before the first EU assistant release (Article 5, for the D27 screen) and before Phase 8 (Articles 22, 25 to 27, 49, 72 and 73, for the legal assessment). Annex III has its own entry
- **Purpose:** prohibited uses, provider and deployer duties, registration, post-market monitoring and incident reporting if the at-risk model is high-risk
- **Used in:** `docs/project-plan.md` (D27); `docs/standards-baseline.md`

### Commission guidelines on Article 50 transparency obligations

- **Title:** Guidelines on the transparency obligations of providers and deployers of certain AI systems (Article 50)
- **Publisher:** European Commission
- **Version or date:** publication dated 20 July 2026; policy page updated 25 November 2026, as reported
- **Link:** https://digital-strategy.ec.europa.eu/en/library/guidelines-transparency-obligations-providers-and-deployers-ai-systems; https://digital-strategy.ec.europa.eu/en/policies/guidelines-ai-transparency-obligations
- **Access date:** none yet
- **Verification:** To read before Phase 5 (the parts on Article 50(1) and 50(5)) and before the first EU assistant release (Article 50(2))
- **Purpose:** the Article 50(1) disclosure and the Article 50(2) marking assessment
- **Used in:** `docs/project-plan.md` (BR14); `docs/standards-baseline.md`

### Commission draft guidelines on high-risk classification

- **Title:** Draft Commission guidelines on the classification of high-risk AI systems
- **Publisher:** European Commission
- **Version or date:** draft, 2026
- **Link:** https://digital-strategy.ec.europa.eu/en/library/draft-commission-guidelines-classification-high-risk-ai-systems
- **Access date:** none yet
- **Verification:** To read before the D27 screen, before the first EU assistant release, and again in their final version before the Phase 8 legal assessment
- **Purpose:** the D27 screen and the Phase 8 legal assessment; a final version is checked before use
- **Used in:** `docs/project-plan.md` (D27); `docs/standards-baseline.md`

### Commission AI literacy questions and answers

- **Title:** AI literacy: questions and answers
- **Publisher:** European Commission
- **Version or date:** living page; version not recorded
- **Link:** https://digital-strategy.ec.europa.eu/en/faqs/ai-literacy-questions-answers
- **Access date:** none yet
- **Verification:** To read before the first assistant release
- **Purpose:** proportionate AI-literacy measures
- **Used in:** `docs/project-plan.md` (BR21); `docs/standards-baseline.md`

### Equality Act 2010, Part 6

- **Title:** Equality Act 2010, Part 6 (Education), Chapter 2 (further and higher education)
- **Publisher:** UK legislation (legislation.gov.uk)
- **Version or date:** 2010
- **Link:** https://www.legislation.gov.uk/ukpga/2010/15/part/6
- **Access date:** none yet
- **Verification:** To read before Phase 8
- **Purpose:** equality review for the Phase 8 intervention protocol
- **Used in:** `docs/project-plan.md` (Phase 8); `docs/standards-baseline.md`

### Jisc Code of Practice for Learning Analytics

- **Title:** Code of Practice for Learning Analytics
- **Publisher:** Jisc
- **Version or date:** current edition, as reported
- **Link:** https://www.jisc.ac.uk/guides/code-of-practice-for-learning-analytics
- **Access date:** none yet
- **Verification:** To read before Phase 8
- **Purpose:** the Phase 8 intervention protocol
- **Used in:** `docs/project-plan.md` (Phase 8); `docs/standards-baseline.md`

### ISO 31000:2018

- **Title:** ISO 31000:2018 Risk management — Guidelines
- **Publisher:** ISO
- **Version or date:** 2018 edition
- **Link:** https://www.iso.org/standard/31000
- **Access date:** none yet
- **Verification:** To read before Phase 5, from freely available information, with no purchase
- **Purpose:** the risk-management basis that ISO/IEC 23894 builds on
- **Used in:** `docs/standards-baseline.md`

## Data protection law and guidance

### Privacy rules for a pilot institution

- **Title:** the student-record and data protection rules that apply to a pilot institution
- **Publisher:** to be identified with the institution
- **Version or date:** not applicable until a pilot institution and its jurisdiction are known
- **Link:** none yet
- **Access date:** none yet
- **Verification:** To read before the pilot gate. No institution or jurisdiction exists yet (decision D4)
- **Purpose:** the privacy obligations, data protection impact assessment and provider agreement checked at the first institutional pilot gate
- **Used in:** `docs/project-plan.md` (pilot-ready assumptions, non-functional requirements, Phase 9)

### ICO guidance on AI and data protection

- **Title:** Guidance on AI and data protection, including Annex A (fairness in the AI life cycle)
- **Publisher:** Information Commissioner's Office (UK)
- **Version or date:** Living guidance; under review after the Data (Use and Access) Act 2025
- **Link:** https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/artificial-intelligence/guidance-on-ai-and-data-protection/
- **Access date:** 2026-11-30
- **Verification:** Summary checked: the official pages. Found: scope, fairness, DPIA and review status. The full text is read before Phase 8
- **Purpose:** fairness and DPIA support
- **Used in:** `docs/standards-baseline.md`

### GOV.UK: Data (Use and Access) Act 2025 changes

- **Title:** Data (Use and Access) Act 2025: data protection and privacy changes
- **Publisher:** Department for Science, Innovation and Technology (GOV.UK)
- **Version or date:** living guidance; Royal Assent 19 June 2025
- **Link:** https://www.gov.uk/guidance/data-use-and-access-act-2025-data-protection-and-privacy-changes
- **Access date:** 2026-11-30
- **Verification:** Summary checked: the official page. The text of the Act was not read. The full text is read before Phase 5
- **Purpose:** the data protection changes, including automated decision-making
- **Used in:** `docs/standards-baseline.md`

### ICO: what the Data (Use and Access) Act 2025 means for organisations

- **Title:** The Data Use and Access Act 2025 (DUAA): what does it mean for organisations?
- **Publisher:** Information Commissioner's Office (UK)
- **Version or date:** living page; all data protection provisions in force by June 2026, as reported by the ICO
- **Link:** https://ico.org.uk/about-the-ico/what-we-do/legislation-we-cover/data-use-and-access-act-2025/the-data-use-and-access-act-2025-what-does-it-mean-for-organisations
- **Access date:** 2026-11-30
- **Verification:** Summary checked: the official page. Final ICO guidance on automated decision-making not read. The full text is read before Phase 5
- **Purpose:** commencement status and the significant-decision rules behind BR24
- **Used in:** `docs/standards-baseline.md`; `docs/project-plan.md` (BR24)

### UK international transfers: IDTA and Addendum

- **Title:** What are standard data protection clauses (the UK IDTA and the Addendum)?
- **Publisher:** Information Commissioner's Office (UK)
- **Version or date:** Living guidance
- **Link:** https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/international-transfers/appropriate-safeguards/what-are-standard-data-protection-clauses-the-uk-idta-and-the-addendum
- **Access date:** 2026-11-30
- **Verification:** Summary checked: the official page. Provider certifications under the UK-US data bridge not checked. The full text is read before the pilot gate
- **Purpose:** transfer mechanism for US sub-processors
- **Used in:** `docs/standards-baseline.md`; `docs/project-plan.md` (BR15, Phase 9)

### UK GDPR

- **Title:** UK General Data Protection Regulation (retained Regulation (EU) 2016/679, as amended), Articles 5, 22A to 22D, 28, 35 and 44 to 49
- **Publisher:** UK legislation (legislation.gov.uk)
- **Version or date:** current revised text
- **Link:** https://www.legislation.gov.uk/eur/2016/679
- **Access date:** none yet
- **Verification:** To read before Phase 5 (the principles, including minimisation and retention, and automated decisions, for DATA-3 and BR24) and before the v1.0.0 demo gates (the rest)
- **Purpose:** UK processor terms, DPIA, automated decisions and transfers
- **Used in:** `docs/standards-baseline.md`; `docs/project-plan.md` (BR8, BR15, BR23, BR24)

### EU GDPR

- **Title:** Regulation (EU) 2016/679 (General Data Protection Regulation): Articles 4 to 6, 9, 12 to 22, 28, 32 to 35 and 44 to 49
- **Publisher:** European Union, Official Journal
- **Version or date:** 27 April 2016
- **Link:** https://eur-lex.europa.eu/legal-content/EN/ALL/?uri=CELEX%3A32016R0679
- **Access date:** none yet
- **Verification:** To read before Phase 5 (the principles, including minimisation and retention, and automated decisions, for DATA-3 and BR24) and before the v1.0.0 demo gates (the rest)
- **Purpose:** roles, lawful basis, rights, processor terms, security, DPIA and transfers
- **Used in:** `docs/project-plan.md` (BR8, BR15, BR23, BR24); `docs/standards-baseline.md`

### ICO: Article 28 contract terms

- **Title:** What needs to be included in the contract?
- **Publisher:** Information Commissioner's Office (UK)
- **Version or date:** living guidance
- **Link:** https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/accountability-and-governance/contracts-and-liabilities-between-controllers-and-processors-multi/what-needs-to-be-included-in-the-contract/
- **Access date:** none yet
- **Verification:** To read before the pilot gate
- **Purpose:** processor terms
- **Used in:** `docs/project-plan.md` (BR15); `docs/standards-baseline.md`

### ICO: international transfers

- **Title:** A guide to international transfers; What are the rules on appropriate safeguards?
- **Publisher:** Information Commissioner's Office (UK)
- **Version or date:** living guidance
- **Link:** https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/international-transfers/a-guide-to-international-transfers; https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/international-transfers/appropriate-safeguards/what-are-the-rules-on-appropriate-safeguards/
- **Access date:** none yet
- **Verification:** To read before the pilot gate
- **Purpose:** restricted transfers and their safeguards
- **Used in:** `docs/project-plan.md` (BR15); `docs/standards-baseline.md`

### UK-US data bridge factsheet

- **Title:** UK-US data bridge: factsheet for UK organisations
- **Publisher:** Department for Science, Innovation and Technology (UK)
- **Version or date:** not recorded
- **Link:** https://www.gov.uk/government/publications/uk-us-data-bridge-supporting-documents/uk-us-data-bridge-factsheet-for-uk-organisations
- **Access date:** none yet
- **Verification:** To read before the pilot gate
- **Purpose:** transfers to certified US organisations
- **Used in:** `docs/standards-baseline.md`

### European Commission adequacy decisions

- **Title:** Adequacy decisions
- **Publisher:** European Commission
- **Version or date:** living page
- **Link:** https://commission.europa.eu/law/law-topic/data-protection/international-dimension-data-protection/adequacy-decisions_en
- **Access date:** none yet
- **Verification:** To read before the pilot gate
- **Purpose:** EU transfers, including the EU-US Data Privacy Framework
- **Used in:** `docs/standards-baseline.md`

### ICO: plans for new and updated guidance

- **Title:** Our plans for new and updated guidance: technology
- **Publisher:** Information Commissioner's Office (UK)
- **Version or date:** living page
- **Link:** https://ico.org.uk/about-the-ico/what-we-do/our-plans-for-new-and-updated-guidance/technology/
- **Access date:** none yet
- **Verification:** To read before Phase 5
- **Purpose:** status of the guidance on automated decision-making
- **Used in:** `docs/standards-baseline.md`

### Data (Use and Access) Act 2025, section 80

- **Title:** Data (Use and Access) Act 2025, section 80 (automated decision-making: UK GDPR Articles 22A to 22D)
- **Publisher:** UK legislation (legislation.gov.uk)
- **Version or date:** Act of 19 June 2025
- **Link:** https://www.legislation.gov.uk/ukpga/2025/18/section/80
- **Access date:** none yet
- **Verification:** To read before Phase 5
- **Purpose:** the rules for significant decisions based solely on automated processing
- **Used in:** `docs/project-plan.md` (BR24); `docs/standards-baseline.md`

### Data (Use and Access) Act 2025 commencement regulations

- **Title:** The Data (Use and Access) Act 2025 (Commencement No. 6) Regulations 2026, SI 2026/82
- **Publisher:** UK legislation (legislation.gov.uk)
- **Version or date:** 2026
- **Link:** https://www.legislation.gov.uk/uksi/2026/82/made
- **Access date:** none yet
- **Verification:** To read before Phase 5
- **Purpose:** when section 80 took effect
- **Used in:** `docs/standards-baseline.md`

### ICO: data-protection complaints duty

- **Title:** New data protection complaints law now in force
- **Publisher:** Information Commissioner's Office (UK)
- **Version or date:** June 2026
- **Link:** https://ico.org.uk/about-the-ico/media-centre/news-and-blogs/2026/06/new-data-protection-complaints-law-now-in-force/
- **Access date:** none yet
- **Verification:** To read before the v1.0.0 demo gates
- **Purpose:** complaints handling in the privacy acceptance record
- **Used in:** `docs/project-plan.md` (BR23); `docs/standards-baseline.md`

### ICO: cookies and similar technologies

- **Title:** Cookies and similar technologies (Guide to PECR)
- **Publisher:** Information Commissioner's Office (UK)
- **Version or date:** living guidance
- **Link:** https://ico.org.uk/for-organisations/direct-marketing-and-privacy-and-electronic-communications/guide-to-pecr/cookies-and-similar-technologies/
- **Access date:** none yet
- **Verification:** To read before the v1.0.0 demo gates
- **Purpose:** the demo's cookie and bot-check behaviour
- **Used in:** `docs/project-plan.md` (public demo)

### EU Data Act, Chapter VI

- **Title:** Regulation (EU) 2023/2854 (Data Act), Chapter VI (switching between data processing services)
- **Publisher:** European Union, Official Journal
- **Version or date:** 13 December 2023
- **Link:** https://eur-lex.europa.eu/eli/reg/2023/2854/oj/eng
- **Access date:** none yet
- **Verification:** To read before the Phase 9 procurement evidence pack
- **Purpose:** whether the switching rules apply to the hosted offering
- **Used in:** `docs/project-plan.md` (Phase 9); `docs/standards-baseline.md`

### ICO: Explaining decisions made with AI

- **Title:** Explaining decisions made with AI
- **Publisher:** Information Commissioner's Office (UK), with The Alan Turing Institute
- **Version or date:** living guidance
- **Link:** https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/artificial-intelligence/explaining-decisions-made-with-ai/
- **Access date:** none yet
- **Verification:** To read before Phase 8
- **Purpose:** explaining at-risk reasons and assistant outputs to staff and students
- **Used in:** `docs/standards-baseline.md`; `docs/project-plan.md` (BR24, Phase 8)

### UK PECR, regulation 6

- **Title:** The Privacy and Electronic Communications (EC Directive) Regulations 2003, SI 2003/2426, regulation 6 (confidentiality of communications: storing or accessing information on a device)
- **Publisher:** UK legislation (legislation.gov.uk)
- **Version or date:** 2003, as amended
- **Link:** https://www.legislation.gov.uk/uksi/2003/2426/regulation/6/made
- **Access date:** none yet
- **Verification:** To read before the v1.0.0 demo gates
- **Purpose:** the demo's cookie and bot-check behaviour
- **Used in:** `docs/project-plan.md` (public demo)
