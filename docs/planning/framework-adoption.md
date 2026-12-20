# Framework adoption

This record covers the adoption of three sources by Vora Academic Intelligence Platform (Vora AIP): the AI/ML Engineering Framework, the AI Agent Governance Framework and the account repository governance. Chathuranga Sudusinghe is the Owner.

**Status:** All three sources are adopted by the Owner's decision of 2026-12-17, with the [exceptions](#exceptions) and [open checks](#open-checks) below.

## Baseline and recovery

This repository starts with the active governance in place, so its first commit is the baseline. To recover from a later governance change, the Owner restores `AGENTS.md` and `docs/governance/` from the last accepted commit in a new issue and checks them in a fresh session of each tool before work resumes.

## Source pins

On 2026-12-17 each version below was the highest published stable release, and each tag resolved to the commit shown.

| Source | Selected version and commit | Status | Applicability |
| --- | --- | --- | --- |
| [AI/ML Engineering Framework](https://github.com/chathuranga-sudusinghe/ai-ml-engineering-framework/releases/tag/v3.0.0) | `v3.0.0`, `88e7282fa96a0220a0846884f336ae12cbb0afe8` | Active | The planned assistant, retrieval, evaluation, delivery and the later at-risk model |
| [AI Agent Governance Framework](https://github.com/chathuranga-sudusinghe/ai-agent-governance-framework/releases/tag/v3.2.0) | `v3.2.0`, `409d624d8fefa2fe3a36835530df7f5a558be6d4` | Active | AI tools used for development and review, and the rules for product agent features |
| [Account repository governance](https://github.com/chathuranga-sudusinghe/.github/releases/tag/v1.2.0) | `v1.2.0`, `41ac62fe7359991391c0762fc62d3fc160713f85` | Active | Repository review, rights, publication and release policy |

## Project profile

| Area | Detail |
| --- | --- |
| Type and maturity | AI and ML engineering product, production-oriented, at an early stage. The Python and TypeScript projects, a FastAPI service with a health check and a database readiness check, a local PostgreSQL container with its roles and first tables, CI and dependency updates are set up; no application feature is built. The [current status](../project-plan.md#current-status) lists each part. Reliability, performance and security targets in the [project plan](../project-plan.md) are proposed, not measured. |
| Rule sets (core §12) | General software engineering, AI agent and LLM features, Production service, Published engineering evidence and Python projects. Data science and analytics applies from Phase 8. |
| Engineering requirements | [Engineering requirements](engineering-requirements.md) lists the applicable families, the criteria and the phase that supplies each result. |
| Repository classification | Public portfolio with reserved rights, sole-owned, one maintainer. The repository is public from its creation, so everything pushed is published at once. |
| Main risks | Security-sensitive records code, untrusted model input and output, and production access once deployment paths exist. |
| Current stack | Python 3.12.3 and uv 0.13.12, with FastAPI, Uvicorn, Pydantic, pydantic-settings, structlog, psycopg 3, Alembic and argon2-cffi; Ruff, mypy, pytest and HTTPX2 for development. Node.js 26.15.1 and npm 11.21.3, with React; TypeScript 6.0, Vite, ESLint, Prettier, Vitest, Testing Library and jsdom for development. The exact package versions are in `uv.lock` and `frontend/package-lock.json`. `frontend/.nvmrc` sets the Node.js version, and the CI workflow sets the uv version for CI. The Python, uv and npm versions here are the ones used locally; the log of the first CI run, on 2026-12-18, shows the same ones. PostgreSQL 18 with pgvector 0.8.7 runs in Docker for local development (D40); `docker-compose.yml` sets the image by tag and digest, which are updated by hand. |
| Target stack | Python 3.12, FastAPI, PostgreSQL with pgvector as the only database, a TypeScript front end, LangGraph, uv, Docker, Terraform and AWS. |
| Layout | `src/vora_aip/` the only Python package; `migrations/`; `scripts/`; `tests/unit/`; `tests/postgres/`; `frontend/` the TypeScript front end; `docs/`; `data/raw/` dataset input, not committed. The [target layout](../project-plan.md#target-repository-layout) is in the project plan. |
| Authoritative documents | [Project plan](../project-plan.md), [RAG plan](../rag-plan.md), [UI plan](../ui-plan.md), [university profile](../university-profile.md), [workflows](../workflows.md), [system design](../system-design.md), [database requirements](../database-requirements.md), [university data practices](../university-data-practices.md), [standards baseline](../standards-baseline.md) and [README](../../README.md). The design rules are in the [project plan](../project-plan.md#application-design-rules). |
| Internal standard | Vora's internal `VORA-ENG-STD-001`, as recorded in the project plan. |
| Branches and merges | Default and integration branch `dev`; stable branch `main`; no epic branches; merge methods per core §5.3. First release `v1.0.0` (D31). |
| Issue closure | The Owner approves each issue's criteria. Closing keywords are not yet verified in this repository; until then the Owner closes the issue after verification. |
| Tools | Claude Code 2.1.325 and Codex CLI 0.151.0, as of 2026-11-30, used through the desktop apps. Codex loads at most 32 KiB of project instructions by default. Claude Code loads `AGENTS.md` unless a `CLAUDE.md`, `.claude/CLAUDE.md` or `CLAUDE.local.md` here or in a parent directory, or its Project instructions setting, changes that. |
| Data provenance | OULAD, CC BY 4.0, not committed; access date and checksum not recorded. Demo data will be synthetic; none exists yet. |
| Test seal | No question set or held-out set exists yet. The held-out part of the planned [question set](../rag-plan.md#retrieval-evaluation) stays sealed until the configuration is frozen. |
| Checks | Document checks, the Python lint, format, type and unit test commands, and the front-end lint, format, type, test and build commands in [`AGENTS.md`](../../AGENTS.md#validation-and-evidence). The [CI workflow](../../.github/workflows/ci.yml) runs the Python and front-end commands and the two dependency scans; the document checks are done by hand. |

### Known gaps and deviations

None of these relaxes a safeguard. Each is resolved through its own issue.

| Core section | Gap |
| --- | --- |
| 4.3 and 13 | CI does not enforce the review date of a finding. There is no local `SECURITY.md`; the account [security policy](https://github.com/chathuranga-sudusinghe/.github/blob/dev/SECURITY.md) applies. |
| 13 | Branch and tag rules, secret scanning and push protection are configured, but no blocked action has been tested on its own. `CI gate` is a required check; the test of it is in [Verification](#verification). |
| 13 | `CODEOWNERS` records ownership only. Code-owner approval is not required, by the Owner's decision of 2026-12-17: the project has one maintainer, and GitHub does not let authors approve their own pull requests. The Owner reviews each pull request before merging it. This is reviewed when a second maintainer joins, and before `v1.0.0`. |

### Process deviations

The Owner approved the first in issue #15 and the second on 2026-12-19. The Dependabot exception took effect on 2026-12-19, when the pull request for issue #15 was merged. The scan decision took effect on 2026-12-19, so it covers the runs on that pull request, including the deliberate failure test. The permission tiers for AI tools and the Git, data and security rules stay the same.

| Rule | Deviation and limits | Reason | Review |
| --- | --- | --- | --- |
| Issue first, and the branch name (core §4.1 and §5.3) | A version update pull request opened by Dependabot is its own record, and its `dependabot/...` branch name is accepted. It must pass CI, and the Owner reviews and squash-merges it. Any extra change needs a normal issue | An issue for each update would repeat the pull request | Before `v1.0.0`, or when automatic security updates are considered |
| External service calls are gated and do not start from pull requests (core §6.1 and §13) | The two commands of the `Dependency scan` job are ordinary, ungated CI checks. Core §13 keeps §6.1 runs out of pull request events. The Owner reads §6.1 as covering runs started by AI tools, because it lists what "AI tools may perform" and ends with "any other agent-initiated outbound network access". These two commands are started by the CI workflow, so they are not §6.1 runs, and §13 lets ungated checks run on every pull request. They stay Tier 2 for AI tools. No other external call is covered. Both are free and use no secret. They send package names and versions; npm's fallback request may also send the contents of the lock file and details of the tools and environment. The lock files are already public, and `npm ci` in the front-end job already contacts the same npm service by default | A scan protects `dev` only if it runs before each merge | Before `v1.0.0`, or when a scanner, service or command changes |

### Internal standard

Vora's internal Engineering and Cloud Standard (`VORA-ENG-STD-001`, version 1.3) was read in full by 2026-12-19. The document is private, so only conclusions are recorded here.

| Area | Result for Phase 1 |
| --- | --- |
| CI (M-07 to M-11) | Met. CI is its own workflow, uses no cloud credentials, gives each job read access or none and a timeout, and installs only from the lock files. M-12 starts with the first Terraform code |
| Workflow structure (M-50 to M-53) | One CI file is allowed. M-50 to M-52 cover an orchestrator and deployment jobs, and there are none. M-53 is met |
| Repository (M-03 to M-06) | Met, within the limits in [Repository settings](#repository-settings): ignore rules cover secrets and Terraform files, and `dev` is protected with `CI gate` as the named required check. No full secret scan of the history is recorded |
| Front end and Node.js | No rule for Node.js, npm or TypeScript. The front-end defaults are in the [UI plan](../ui-plan.md#testing) |
| Naming and tags (Part 7), new project checklist (15.1) | Apply from Phase 4, before the first production deployment |
| Existing project checklist (15.2), shared resource ownership (16.2) | Not applicable now: the repository is new and owns no cloud resource |

No mandatory rule needs an exception. The Owner accepted these departures from recommended defaults on 2026-12-19:

| Default | Departure | Reason | Review |
| --- | --- | --- | --- |
| R-18, R-19, R-53, R-54: an orchestrator with reusable workflows and change detection, once there are more than two checking jobs | One CI file with three checking jobs and a gate. Every job runs every time | The jobs are short, and the one required check always reports | Phase 4, or earlier if runs become slow |
| R-12: numbered `ADR-NNN` decision records | Decisions are numbered D1, D2 and so on in the [project plan](../project-plan.md#decisions) | One list is easier to follow at this size | When a decision needs a document of its own |
| R-13: tests mirror the source folders | Tests are grouped by kind first, and `tests/unit/` is flat | There are only three test modules | Phase 2, when the package grows |

P-05 asks a repository with several parts to name what would split it. Accepted on 2026-12-19: the front end moves to its own repository only if it needs its own release schedule or its own maintainers.

### Dependency findings

The `Dependency scan` job fails on any known vulnerability in `uv.lock`, and on a high or critical one in `frontend/package-lock.json`. Low and moderate front-end findings appear in its log and are recorded here too. The Owner approves every exception and checks the review dates; CI does not. CI blocks a merge when a scanner returns an error, so it cannot catch a scanner that wrongly reports success.

- **A fix exists.** The package is updated in its own pull request before other work merges.
- **No fix, Python.** The package is removed or replaced, or the risk is accepted for a limited time with an `ignore-until-fixed` entry in `pyproject.toml`, which uv documents as ending when a fix is published. The entry has no end date of its own, so the Owner renews or removes it by its review date. A plain `ignore` is not used.
- **No fix, front end, high or critical.** CI stays red until the package is removed, replaced or overridden with a safe version. Any other exception needs its own issue. The level is not raised to make a run pass.

The review date is at most 30 days after the decision. Closed findings stay in the table.

| Advisory | Package and version | Severity | Owner | Decision | Review date |
| --- | --- | --- | --- | --- | --- |
| None: the first scans, locally and in CI on 2026-12-19, found no known vulnerability | | | | | |

### Test fixture classification

Each test file is classified here when it is added: agent-eligible when every value is invented for the test and it needs no network or loaded database, otherwise Owner-only.

| Test file | Classification | Reason |
| --- | --- | --- |
| `tests/unit/test_app.py` | Agent-eligible | Invented setting values only. It calls the application in the same process and opens no network connection, database or project data |
| `tests/unit/test_config.py` | Agent-eligible | Invented setting values only. It reads and changes environment variables for the test process, and uses no network, database, file or project data |
| `tests/unit/test_log_setup.py` | Agent-eligible | Invented values only. It calls Uvicorn's request handling in the same process with a connection kept in memory, and uses no network, database, file or project data |
| `tests/unit/test_db_pool.py` | Agent-eligible | Invented setting values only. The pool stays closed, so nothing connects |
| `tests/unit/test_migrations.py` | Agent-eligible | Alembic prints the SQL of the migrations into memory, and one test replaces the connection. It connects to nothing |
| `tests/unit/test_start.py` | Agent-eligible | Invented values only, with a settings file of its own. It replaces the server, so nothing listens or connects |
| `tests/unit/test_passwords.py` | Agent-eligible | Invented passwords only. It hashes them in the test process, and uses no network, database, file or project data |
| `tests/unit/test_password_rules.py` | Agent-eligible | Invented passwords and names only. One test reads the list of common passwords in the package, which is public and holds no project data |
| `tests/unit/test_attempts.py` | Agent-eligible | Addresses reserved for documentation only. It calls one function |
| `tests/unit/test_auth_routes.py` | Agent-eligible | Invented values only. It calls the application in the same process, with the database work replaced, and reads `docs/system-design.md`. It opens no network connection |
| `tests/unit/test_set_up_database_roles.py` | Agent-eligible | Invented values only. Each test stops the script before it connects, and replaces the connection so that it cannot |
| `tests/postgres/test_refusal.py` | Agent-eligible | Invented setting values only. It tests the check that refuses other databases, without a database |
| `tests/postgres/test_connection.py`, `tests/postgres/test_migrations.py`, `tests/postgres/test_row_security.py`, `tests/postgres/test_role_script.py`, `tests/postgres/test_sign_in_objects.py`, `tests/postgres/test_audit_events.py`, `tests/postgres/test_sign_in.py`, `tests/postgres/test_password_setup.py` | Owner-only since issue #26 | Invented values only, but they connect to the local database `vora_aip_test` and remove and create its schema. `test_audit_events.py` and `test_role_script.py` sign in as the superuser, inside a transaction that is rolled back, and the second one changes live roles in it. Without `VORA_AIP_DATABASE_NAME` they are skipped |
| `tests/postgres/conftest.py`, `tests/postgres/__init__.py` | Agent-eligible | The check on the database settings, and the set-up of the Owner-only tests above with invented rows. Only those tests use the parts that connect |
| `tests/unit/conftest.py` | Agent-eligible | Shared set-up that restores the logging of the test process. It holds no data |
| `frontend/src/App.test.tsx` | Agent-eligible | It draws the page in a jsdom document in the test process and checks the product name. It uses no network, API, file or project data |

## Governance copies

The files in [`docs/governance/`](../governance/governance-core.md) were fetched from the v3.2.0 commit on 2026-12-17 and checked against the Git blob hashes reported by GitHub. They were then adapted for this project. The framework is the Owner's own work.

| Local edit | Effect on the rules |
| --- | --- |
| A note with the source and version at the top of each file | None |
| References to other framework versions, their clause crosswalk and wording table, and the line anchors they used are left out | None; the crosswalk and table mapped clauses and set no rules |
| Pointers to the framework's internal issue and approval records are left out | None |
| The update guidance in `project-adoption.md` applies to any selected version | None; safeguards, stricter local rules and approval history are still kept |
| Links to framework files that are not copied here point to the v3.2.0 tag | None |

| File | SHA-256 of the v3.2.0 source | SHA-256 of the local file |
| --- | --- | --- |
| `governance-core.md` | `90398296860d8337b92254f1b03568621b2f910c3dab027bc63091e1063162f8` | `731b22eaeb3cf49133958732e7c2e3b6e149010958f59e1042e0eca3bb37f87e` |
| `project-adoption.md` | `d13f4873723e53e13c36937ac2a4615b293305cd98d97f1b657535e599d4c6ac` | `10a0c0563a9805baf71583020b24379966ff63aa14c8342ffcc349e1697bccf5` |
| `ai-tool-governance.md` | `78b8d5c59341a7094a0cdd9bb8cabba306d588ad17b5d3f9b831143bbbedd868` | `6266d6aa14e5dd70f393b679d1a24a3b1a0819c7e31df5afacba10f9eb62bd3c` |

## Agent instructions

`AGENTS.md` keeps the mandatory safeguards and a table of the core sections to read before each kind of action. Project facts and known gaps are in this record, and detailed procedures are read from the governance core.

Local rules are stricter than the core where they differ: issue writes stay with the Owner, the runtime agent limits are fixed, and no permission tier is relaxed.

## Account repository governance

| Policy area at v1.2.0 | How this repository meets it |
| --- | --- |
| Ownership and rights | Sole-owned designation and license scope in the [README](../../README.md#license) and [`LICENSE`](../../LICENSE). OULAD keeps its own license and attribution. |
| Issue, branch and pull request workflow | [`CONTRIBUTING.md`](../../CONTRIBUTING.md) and [`AGENTS.md`](../../AGENTS.md#issue-first-workflow-and-approval). `dev` is the integration branch and `main` holds stable releases. |
| Merge, release and publication authority | Held by the Owner only |
| Security reports, support and code of conduct | The account defaults apply |
| Clearance before a push | Secrets, personal data, datasets and unrelated work are checked before every push, because a push publishes. |
| Branch and tag protection | Configured, not tested; see [Repository settings](#repository-settings) |
| Independent human review | Covered by an [exception](#exceptions) |

### Repository settings

The Owner applied these on 2026-12-17, after the first push, and the ones for CI on 2026-12-18. The Dependabot and dependency graph settings were read on 2026-12-19. "Read" means that the configuration was checked on the GitHub settings page or in the GitHub API output. "Reported" means that the Owner confirmed it. No blocked action has been tested on its own.

| Setting | State | Evidence |
| --- | --- | --- |
| `dev` is the default branch | Applied | Read |
| `dev` and `main`: no deletion and no force push, with no bypass | Applied | Read (`protected-branch-integrity`) |
| `dev` and `main`: changes only by pull request, with conversations resolved and no bypass. No approval is required, because the repository has one maintainer | Applied | Read (`protected-branch-integrity`) |
| `dev` and `main`: squash and merge commit are allowed, and rebase is not. GitHub does not choose between the two: the Owner uses squash for issue and hotfix pull requests, and a merge commit for releases and syncs (core §5.3) | Applied | Read (`protected-branch-integrity`) |
| `dev` and `main`: only the repository admin role can update them, through a pull request | Applied | Read (`owner-only-branch-updates`) |
| Tags: only the repository admin role can create them | Applied | Read (`release-tag-protection`) |
| Tags: no move or deletion, with no bypass | Applied | Read (`release-tag-integrity`) |
| Release immutability: the files and the tag of a published release are locked. Its title and notes can still be edited | Applied | Read |
| Secret scanning, push protection and private vulnerability reporting | Applied | Read |
| Dependabot alerts | Applied | Read |
| Dependabot version updates for uv, npm and GitHub Actions, from `.github/dependabot.yml` | Applied | Read |
| Dependency graph | Applied | Read |
| Automatic Dependabot security updates, and grouped security updates | Off | Read |
| Dependabot malware alerts, and automatic dependency submission | Off | Read |
| Dependabot auto-triage rules: the GitHub preset "Dismiss low-impact alerts for development-scoped dependencies" is enabled, and "Dismiss package malware alerts" is disabled | Applied | Read on 2026-12-19. GitHub documents the [enabled preset](../references.md#dependabot-auto-triage-rules) for npm packages only, so it should not affect alerts for Python packages, for which Dependabot is the second check after `uv audit`. `npm audit` in CI still checks the npm development packages. The Owner decided on 2026-12-19 to keep the rule on |
| Merging a linked pull request does not close its issue | Applied | Reported |
| Closing keywords in commit messages | Open | Not verified; commits use non-closing references |
| The repository is opted out of the GitHub Archive Program | Applied | Read |
| Signed-out browser: public page, first commit, README and security policy | Checked | Read |
| Signed-out browser: license, release diagram, copyright and governance pages | Checked | Reported |
| Required check before merge: `CI gate`, from GitHub Actions | Applied | Read (`protected-branch-integrity`) |
| Branch up to date with its target before merge | Applied | Read (`protected-branch-integrity`) |
| Actions: only `actions/checkout`, `actions/setup-node` and `astral-sh/setup-uv` are allowed, pinned to a full commit SHA | Applied | Reported |
| Actions: the workflow token is read-only by default, and workflows cannot create or approve pull requests | Applied | Read |
| Actions: workflow runs from forks need approval for all external contributors | Applied | Reported |

`main` does not exist yet. Its rules already apply to the name, so how to create the branch under them is checked before `v1.0.0`.

## Compatibility checks

| Check | Result | Reason |
| --- | --- | --- |
| Account policy and this repository | Supported, with an exception | Ownership, license, workflow and authority agree. Branch and tag protection are configured but not tested, and code-owner approval is not required. |
| Account policy and agent governance | Supported, with an exception | Both keep merges, releases and acceptance with the Owner. The local rules are stricter: issue writes also stay with the Owner. |
| Engineering framework and agent governance | Supported | The framework sets what must be shown; `AGENTS.md` sets who may run each check. Runs on project data, models and evaluations stay Owner-only. |
| Engineering framework and the project plan | Supported as a design | Every applicable family has a criterion, a design link and a phase. Only the Phase 1 results exist so far. |

## Exceptions

| Requirement | Exception | Compensating controls | Remaining risk | Expiry |
| --- | --- | --- | --- | --- |
| Independent human review of the first publication and of changes to governance and agent instructions (account policy v1.2.0) | Not required, by the Owner's decision of 2026-12-17. This is a solo-maintained portfolio project with no production users and no institutional data. | Owner review of the exact files, a separate read-only AI-assisted review, and a check for secrets and personal data before each push. None of these is an independent human review, and none is claimed. | A problem that all of these miss could become public | The `v1.0.0` release decision, or 2027-03-31 if that is earlier |

The exception does not cover the `v1.0.0` release or any use of institutional data. Each needs its own decision.

## Verification

| Check | Result |
| --- | --- |
| Links between the project's own documents | Passed on 2026-12-17 |
| Pattern search for keys, tokens, passwords, email addresses and local paths | No finding on 2026-12-17. This is not a full secret scan |
| Fresh Claude Code session loads `AGENTS.md` | Open |
| Fresh Codex session loads `AGENTS.md` | Open |
| First CI run on GitHub | Passed on 2026-12-18 for commit `0a471bd` ([run 50296980720](https://github.com/chathuranga-sudusinghe/vora-academic-intelligence-platform/actions/runs/50296980720)). The log shows Python 3.12.3, uv 0.13.12, Node.js 26.15.1 and npm 11.21.3. The token could read contents and metadata in the check jobs, and metadata only in the gate |
| A failing check blocks a merge | Partly confirmed on 2026-12-18. A commit with a deliberate lint error made `Python` and `CI gate` fail ([run 50299375961](https://github.com/chathuranga-sudusinghe/vora-academic-intelligence-platform/actions/runs/50299375961)), GitHub listed `CI gate` as required and failing, and the pull request was blocked. The rule on who may update `dev` also reports a block, so the effect of the required check was not seen on its own |
| Dependency scan: both scans finish locally | Passed on 2026-12-19, run by the Owner with uv 0.13.12 and the lock files of commit `63da630`. `uv audit` found no known vulnerability in 33 packages, and `npm audit` found none |
| Dependency scan: both scans finish in CI | Passed on 2026-12-19 for commit `d3b9942` ([run 50447826130](https://github.com/chathuranga-sudusinghe/vora-academic-intelligence-platform/actions/runs/50447826130)). The log shows uv 0.13.12, Node.js 26.15.1 and npm 11.21.3, no known vulnerability in 33 Python packages, and none in the front-end lock file |
| Dependency scan: each command fails on a known high or critical vulnerability, and when its service cannot be reached | Passed locally on 2026-12-19, run by the Owner. With a throwaway lock file, `uv audit` reported 13 vulnerabilities in `urllib3` 1.24.1, including CVE-2019-11324, and `npm audit` a critical one in `lodash` 4.17.11; both ended with exit code 1. With an address that refuses connections, `uv audit` ended with exit code 2 and `npm audit` with 1. |
| Dependency scan: a vulnerability service that answers incompletely | Open. Not tested; an open uv report says that `uv audit` can then show a clean result |
| A failing dependency scan makes `CI gate` fail | Passed on 2026-12-19. Commit `a9caf8e` pointed `uv audit` at an address that refuses connections: `Dependency scan` and `CI gate` failed, while `Python` and `Front end` passed ([run 50448082412](https://github.com/chathuranga-sudusinghe/vora-academic-intelligence-platform/actions/runs/50448082412)). GitHub listed `CI gate` as required and failing, and the merge button was disabled |
| CI on `dev` after the merge of the dependency scan | Passed on 2026-12-19 for commit `dd58a36` ([run 50450221944](https://github.com/chathuranga-sudusinghe/vora-academic-intelligence-platform/actions/runs/50450221944)) |
| First Dependabot run for uv, npm and GitHub Actions | Passed on 2026-12-19: [uv](https://github.com/chathuranga-sudusinghe/vora-academic-intelligence-platform/actions/runs/50450224817), [npm](https://github.com/chathuranga-sudusinghe/vora-academic-intelligence-platform/actions/runs/50450224883) and [GitHub Actions](https://github.com/chathuranga-sudusinghe/vora-academic-intelligence-platform/actions/runs/50450224856). No pull request was opened. The uv log shows uv 0.13.7, which is inside this project's range. The uv and npm logs show newer versions held back by the 7-day wait, and the npm log shows updates of TypeScript ignored. Only extracts of these two logs were read, and the GitHub Actions log was not. The run covers direct dependencies only, so indirect ones are covered by the scan and the alerts |
| CI for the Phase 1 acceptance | Passed on 2026-12-19 for commit `238d533` on `dev` ([run 50470609384](https://github.com/chathuranga-sudusinghe/vora-academic-intelligence-platform/actions/runs/50470609384)): all four jobs. The scan log shows that commit, uv 0.13.12, Node.js 26.15.1 and npm 11.21.3, no known vulnerability in 33 Python packages, and none in the front-end lock file |
| Local PostgreSQL container: healthy start, refusal without a password, port on `127.0.0.1` only, data kept after a restart, and the PostgreSQL and pgvector versions | Passed on 2026-12-20, run by the Owner with Docker 29.7.2 and Compose 5.4.0 on the uncommitted files of issue #22. The SHA-256 of the tested `docker-compose.yml` is `0f69be77500dfdea0c1cc70465e46aef0d136688ee0f4ff2c966dfa655c98b9f`. The container became healthy, and Compose stopped with an error when the password was empty. `docker compose ps` showed `127.0.0.1:5432` only. A test row was still there after the container was removed and created again. The server reported PostgreSQL 18.7, with pgvector 0.8.7 available. The extension is not created yet |
| Database connection and migrations: the integration tests, the refusal of other databases, the first migration forward, back and forward again, and a database outage | Passed on 2026-12-20, run by the Owner on the uncommitted files of issue #24, with PostgreSQL 18.7 in the local container, psycopg 3.3.10, psycopg-pool 3.3.4, Alembic 1.20.1 and SQLAlchemy 2.1.10. On the files corrected after the review below: all 16 tests in `tests/postgres/` passed on `vora_aip_test`, including the migration forward, back and forward again; with `PGHOSTADDR` set they refused to start; and with the container paused, so that it kept its connections but did not answer, `GET /ready` answered 503 after 2.04 seconds while psycopg needed about 10 seconds more to give up the query. After the container continued, `GET /ready` answered 200 without a restart of the service. On the files before the review only: the refusal with the settings of the normal local database, the migration commands on that database, and the container stopped, with `GET /ready` at 503 after 2.05 seconds, `GET /health` at 200, and 200 again after the container started. A closed port, which looks the same to the service, is covered by the tests on the corrected files. The log named error types only |
| Database roles, first tables and row-level security | Passed on 2026-12-20, run by the Owner on the uncommitted files of issue #26 on top of `3782865`, with PostgreSQL 18.7 in the local container. `scripts/set_up_database_roles.py` ran twice on `vora_aip` and once on `vora_aip_test`, and its output showed no password. All 61 tests in `tests/postgres/` passed, in two runs, with the real logins `vora_aip_web` and `vora_aip_migrator`. Migration `0002` ran forward, back and forward again on `vora_aip`. The service, signed in as `vora_aip_web`, answered `GET /ready` with 200. These runs were made on the files before the review below. On the files corrected after it, also on 2026-12-20: the role script ran once on each database; all 77 tests in `tests/postgres/` passed; migration `0002` ran back and forward on `vora_aip`; the service started with `python -m vora_aip` and answered `GET /ready` with 200; and the log of the database container held no password hash |
| Set-up codes, sessions and the sign-in and session functions | Passed on 2026-12-20, run by the Owner on the uncommitted files of issue #28 on top of `c67e40b`, with PostgreSQL 18.7 in the local container. The role script ran twice on `vora_aip` and once on `vora_aip_test`. All 130 tests in `tests/postgres/` passed. Migration `0003` ran forward, back and forward again on `vora_aip`. The service answered `GET /ready` with 200. These runs were made on the files before the review below. On the files corrected after it, also on 2026-12-20: migration `0003` ran back and forward on `vora_aip`, the role script ran once on each database, all 151 tests in `tests/postgres/` passed, and `GET /ready` answered 200. The SHA-256 of the tested migration `0003` is `74b8df00ef584f405c9073ca22363756d1fe2779d62120190886f710f111668d`, and of the role script `20332ca5ad69679d720bbeb94a1c6afc4bef6d690d42cd4eb48f68acca6908e2` |
| Audit table, its rights and the audit reviewer role | Passed on 2026-12-20, run by the Owner on the uncommitted files of issue #30 on top of `49b6148`, with the local PostgreSQL container. The role script ran once on `vora_aip` and once on `vora_aip_test`. All 209 tests in `tests/postgres/` passed. Migration `0004` ran forward, back and forward again on `vora_aip`. These runs were made on the files before the review below. On the files corrected after it, also on 2026-12-20: the role script ran a second time on `vora_aip`, all 212 tests in `tests/postgres/` passed, and migration `0004` ran back and forward on `vora_aip`. The SHA-256 of the tested migration `0004` is `b2c87765b41b47f782b57f269b993c01ea3fffda4f9ca1500f69a3a1a361255f`, and of the role script `fee1e7d656a63df00d53c6cd1ac99608d399e152d8d294aefd18b8c1adf8df7f` |
| Password hashing, the sign-in, session and sign-out routes, and the limits on failed attempts | Passed on 2026-12-20, run by the Owner on the uncommitted files of issue #32 on top of `4a102ff`, with the local PostgreSQL container. All 245 tests in `tests/postgres/` passed on `vora_aip_test`. Migration `0005` ran forward, back and forward again on `vora_aip`. These runs were made on the files before the review below; the migration did not change after it. Run by the coding agent on the files corrected after the review, also on 2026-12-20: Ruff and mypy passed, and so did all 199 unit tests and other tests that need no database. The Owner then ran the database tests on the corrected files: all 249 tests in `tests/postgres/` passed. The SHA-256 of the tested migration `0005` is `9c8d0bb2b856302b09b2cc4dfc17577f07855151e27ecadfa7175ac826349330`. The cookie was not tested in a real browser |
| Password set-up with a code, the rules for a new password, and its own limits | Passed on 2026-12-20, run by the Owner on the uncommitted files of issue #34 on top of `89cb6f6`, with the local PostgreSQL container. All 276 tests in `tests/postgres/` passed on `vora_aip_test`. Migration `0006` ran forward, back and forward again on `vora_aip`. The list of common passwords was still empty in these runs; the unit tests cover it. With the 89 entries in place, the Owner built the wheel with `uv build`, and it holds the list. These runs were made on the files before the review below; the migration did not change after it. The Owner then ran the database tests on the corrected files, with the list in place: all 280 tests in `tests/postgres/` passed. The SHA-256 of the tested migration `0006` is `64d3c71d22a4e4477fee32624c955122996ae8928ff4b429ce2540a9d9fa85c8` |
| Independent AI-assisted review of issue #28, by Codex | Done on 2026-12-20 on the uncommitted files on top of `c67e40b`. It ran none of the checks. Result: needs changes, with five findings. All were checked against the code and led to a change: the service could make a session valid again after it was over, and the limits used the start of the transaction (R1), the lookup role could read inactive rows when an institution was set (R2), the role script accepted any function of that role (R3), two weak tests (R4), and a 24-hour limit for codes that nothing enforced (R5). The coding agent also found that a used code could be opened again. Two triggers now prevent R1 and that case. The corrected files were not reviewed again |
| Independent AI-assisted review of issue #30, by Codex | Done on 2026-12-20 on the uncommitted files on top of `49b6148`. It ran none of the checks. Result: needs changes, with three defects, two evidence gaps and one optional improvement. One defect was in the code: the check on the names of changed fields accepted one name that held a comma (F1). The other two were wording: the protection of the trigger (F2) and what the tests undo (F3). The gaps were a second run of the role script on one database (E1) and a test that could pass for another reason (E2). More checks of rights were added (O1). All corrections were approved by the Owner. The corrected files were not reviewed again |
| Independent AI-assisted review of issue #34, by Codex | Done on 2026-12-20 on the uncommitted files on top of `89cb6f6`. It ran none of the checks. Result: needs changes, with seven findings. Four were confirmed and corrected: a rule on names that refused some good passwords (34-01), refusals that could wait for a lock and so show that an account exists (34-02), weak tests of overlapping changes (34-05) and two imprecise statements (34-07). Three were accepted in part. For 34-03, a failed audit event, the attempt stays counted, and the issue, documents and test now say so. For 34-04, an uncertain commit, the code stays, and the 503 now says that nothing was saved. For 34-06, several tests were made stricter; the list in the built package had already been checked. The Owner approved all corrections. The corrected files were not reviewed again |
| Independent AI-assisted review of issue #32, by Codex | Done on 2026-12-20 on the uncommitted files on top of `4a102ff`. It ran none of the checks and could not read the issue text. Result: needs changes, with nine findings. Seven were confirmed and corrected: a possible deadlock when two people switch accounts (F1), no limit on the size of a request (F2), the wrong actor for a replaced session (F4), an error for a damaged password hash (F6), a trusted origin with a default port (F7), the media type of errors in the schema (F8) and three outdated statements (F9). Two were accepted in part. For F3, a lost reply to a commit, the code stays and the reason is in the system design. For F5, an attempt is given back only when the service was too busy to check the password. A weak rollback test was made stronger, and a test of sign-out during a replacement was added. The Owner approved all corrections. The corrected files were not reviewed again |
| Independent AI-assisted review of issue #26, by Codex | Done on 2026-12-20 on the uncommitted files on top of `3782865`. It ran none of the checks. Result: needs changes, with eight findings. All were checked against the code and led to a change: superuser and migration passwords in the environment of the service (R1), rights from earlier changes that the role script left in place (R2), a login check that looked at the current role only (R3), a role script that accepted other servers (R4), error text and a password hash that could be logged (R5), settings that could stay on a pooled connection (R6), a weak migration test (R7) and missing steps for an older `.env` (R8). For R1, any program of the same user can still open `.env` itself. For R2, the script does not check rights on single tables. The corrected files were not reviewed again |
| Independent AI-assisted review of issue #24, by Codex | Done on 2026-12-20 on the uncommitted files on top of `7d8f19d`. Result: needs changes, with six findings. All were checked against the code and corrected: client library variables that could redirect the database tests (R1), a readiness answer that could wait for a slow cancellation (R2), the password kept inside the error of a failed migration connection (R3), commands that continued without `.env` (R4), a wrong comment on locks (R5), and two tests that could pass for another reason (R6). For R1, a check of the server's own identity was not added: a tunnel from a local port to a server with a database of the same name is not detected. The corrected files were not reviewed again |
| Technical enforcement of Git and GitHub write restrictions | Unverified on each path |
| Claude Code subagents that skip project instructions | Not used until verified |
| Independent AI-assisted review of the first commit | Open |
| Independent comparison of the [engineering requirements](engineering-requirements.md) with the v3.0.0 framework text, including the `PROTO` and `MODAL` exclusions | Open. A first comparison was made on 2026-12-17; it was not independent |

### Open checks

- The checks marked open above, and the two Actions settings marked reported in [Repository settings](#repository-settings), which have not been read since the Owner saved them.
- Apart from the [Phase 1 results](engineering-requirements.md#phase-1-results), the engineering criteria have no results until their phases run.

## Decisions

| Date | Decision |
| --- | --- |
| 2026-12-17 | Adopt AI Agent Governance Framework v3.2.0, AI/ML Engineering Framework v3.0.0 and account repository governance v1.2.0 |
| 2026-12-17 | Original Vora AIP material is the Owner's own work; third-party material stays outside the license claim |
| 2026-12-17 | Build on PostgreSQL only, with FastAPI and a TypeScript user interface |
| 2026-12-17 | Develop in a public repository from the start, without independent human review of the first publication (see [Exceptions](#exceptions)) |
| 2026-12-17 | Keep OULAD course codes and totals where documents need them, with the CC BY 4.0 attribution |
| 2026-12-17 | Opt out of the GitHub Archive Program |
| 2026-12-17 | Sign in with an institution identifier, limit exports to 50,000 rows at first, and use the shared Vora theme (D36 to D38) |
| 2026-12-18 | Build the front end with React, Vite and npm on Node.js 26, and keep TypeScript on 6.0 for now (D39) |
| 2026-12-19 | Scan both lock files in CI with `uv audit` and `npm audit`, and get monthly version updates from Dependabot (issue #15) |
| 2026-12-19 | Move INT-1 from Phases 1 to 3 to Phases 2 and 3, and count the package build in `uv sync --locked` as the Python build of Phase 1 (issue #20) |
| 2026-12-19 | Accept three departures from recommended defaults of the internal standard, and the condition for moving the front end to its own repository (see [Internal standard](#internal-standard), issue #20) |
| 2026-12-19 | Keep the Dependabot preset that dismisses low-impact alerts for development packages (issue #20) |
| 2026-12-19 | Use PostgreSQL 18, not 19, with the pgvector image pinned by digest (D40, issue #22) |
| 2026-12-20 | Use psycopg 3 with `psycopg_pool`, and Alembic with migrations in SQL (D41, D42, issue #24). `alembic.ini` stays next to `pyproject.toml`, as issue #24 lists it: it holds only the path of the migrations |
| 2026-12-20 | Create the database roles with a set-up script and not with a migration (D43, issue #26) |
| 2026-12-20 | Remove the institution field from the sign-in page. The server takes the institution from the deployment's settings or the web address (change of D36) |
| 2026-12-20 | Let institutions register themselves, with an approval by a person, and let their administrators invite the other staff (D45) |
| 2026-12-20 | Let the owner of the sign-in and session functions past row-level security through policies for that role only, not through `BYPASSRLS` (D44, issue #28) |
| 2026-12-20 | Keep audit events in one table that the service can only add to, with a fixed list of events, no free-form column and a reviewer role that cannot sign in yet (D46, issue #30) |
| 2026-12-20 | Hash passwords with Argon2id through `argon2-cffi` (D47, issue #32) |
| 2026-12-20 | Limit failed sign-ins to 10 for a user name and 100 for a network address in 15 minutes, counted in PostgreSQL (D48, issue #32) |
| 2026-12-20 | Accept the rules for a new password: 15 to 128 characters, and a list of common passwords in the package (D49, issue #34) |
| 2026-12-20 | Limit failed password set-ups as for sign-in, with counts of their own (D50, issue #34) |

Reassess this record when a selected version changes, a new tool or execution path is used, the project's risks change, or `AGENTS.md` approaches its 32 KiB limit.
