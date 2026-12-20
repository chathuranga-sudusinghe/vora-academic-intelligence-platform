<h1 align="center">V O R A</h1>

<p align="center">
  <strong>Academic Intelligence Platform</strong><br>
  Academic Records · Student Success · Human Oversight
</p>

Vora Academic Intelligence Platform (Vora AIP) is a staff-facing academic records platform for student success by Chathuranga Sudusinghe. It will run on FastAPI and PostgreSQL with a TypeScript user interface. The project is at an early stage: the Python and TypeScript projects, a FastAPI service that connects to a local PostgreSQL container, and CI are set up. The first feature, staff sign-in, has its API routes but no page yet. The planned first release, `v1.0.0`, includes an assistant that answers from governed data and approved policy documents, shows its sources, and changes a record only after an authorized member of staff approves the exact change.

## Contents

- [Overview](#overview) and [planned capabilities](#planned-capabilities)
- [Architecture](#architecture) and [assistant and human approval](#assistant-and-human-approval)
- [Security, data, and human oversight](#security-data-and-human-oversight)
- [AWS deployment and CI/CD](#aws-deployment-and-cicd)
- [Testing and evaluation](#testing-and-evaluation)
- [Technology stack and repository layout](#technology-stack-and-repository-layout)
- [Current limitations](#current-limitations), [roadmap](#roadmap), and [documentation](#documentation)
- [About Vora](#about-vora), [contributing](#contributing), and [license](#license)

## Overview

Vora AIP is maintained by [Chathuranga Sudusinghe](https://github.com/chathuranga-sudusinghe) as an independent project. It will serve [Vora University](docs/university-profile.md), a simulated institution created for the project. It is not a real university.

It addresses a working hypothesis: early signs that a student needs help often sit in data a university already holds, but that data is hard to reach, policy knowledge is scattered, and follow-up is poorly recorded. No institution has confirmed this yet. The [production plan](docs/project-plan.md#the-problem) sets out the problem and how it would be tested.

| State | Scope |
| --- | --- |
| In this repository | Python project setup, a settings module, structured logging, a minimal FastAPI service with a health check and a database readiness check, database migrations with the tables for institutions, faculties, staff accounts and sessions, kept apart by row-level security, a TypeScript front-end project with one plain page, their tests, a Docker Compose file for a local PostgreSQL database, a script that creates its roles, a CI workflow that runs the checks and scans the dependencies, and a Dependabot configuration. Requirements, decisions, university profile, workflows, database requirements, system design, roadmap, engineering requirements, standards baseline, governance procedures and license. |
| Next | Phase 2: the other tables, sign-in and the records API. |
| Planned for `v1.0.0` | PostgreSQL database, FastAPI service, TypeScript user interface, read-only assistant, policy answers with citations, one approved write with human review, public demo, and the first AWS deployment. |
| After `v1.0.0` | At-risk insights and readiness for an institutional pilot. |

Status terms follow the [governance core](docs/governance/governance-core.md#81-status-terms). The [current status table](docs/project-plan.md#current-status) gives the status and evidence limits of each component.

## Planned capabilities

Nothing in this list is built yet.

- **Academic records.** Staff search students, browse courses, and create and edit students, enrolments and assessment results. Deletions are limited to administrators.
- **Dashboard and exports.** Charts with a table alternative, and CSV downloads.
- **Access control.** Staff sign in as `staff` or `administrator`. Sessions are stored on the server with absolute and idle time limits.
- **Audit trail.** Every change to a record is logged with the person, the time and the outcome.
- **Assistant.** Answers come from governed data and approved policy documents, with sources shown.

## Architecture

### Planned v1.0.0 system

```mermaid
flowchart LR
    S["Staff browser<br/>TypeScript interface"] -->|"JSON API"| W["FastAPI service"]
    W --> P[("PostgreSQL + pgvector")]
    W --> A["Assistant worker<br/>LangGraph, read tools, policy retrieval"]
    A --> P
    A --> G["Model gateway<br/>outbound data rules and budget"]
    G --> M["Claude API"]
    A --> Q["Approval queue<br/>human review"]
    Q --> E["Executor worker<br/>approved writes only"]
    E --> P
```

The assistant worker can reach the model but has no database role that can write records. The executor worker can write approved changes but has no model access. See the [target architecture](docs/project-plan.md#target-architecture).

## Assistant and human approval

This section describes the planned design. It is not implemented.

- **Grounded answers.** Answers come from allow-listed read tools and approved policy documents, with sources shown. When the evidence is insufficient, the assistant says so or escalates to a person.
- **Approved writes.** A change is shown in full to an authorized member of staff. Nothing is written until that person approves the exact change, and authorization is checked again before it runs.
- **No automatic decisions.** The platform never makes a decision about a student on its own.

See the [assistant workflow](docs/project-plan.md#assistant-workflow-and-approvals) and the [RAG plan](docs/rag-plan.md).

## Security, data, and human oversight

The planned application uses server-side sessions, role checks, CSRF protection, parameterized queries and security headers. Secrets are read from the environment and never committed.

The academic records come from the Open University Learning Analytics Dataset (OULAD), a public, anonymised extract of historical Open University records. Its files are not included in this repository. Staff users and demo records will be invented. No live or private institutional records are used; those require the pilot gate in Phase 9.

The [standards baseline](docs/standards-baseline.md) maps the UK and EU requirements and standards considered, together with open questions. It is not a claim of compliance.

## AWS deployment and CI/CD

Nothing is deployed. The [CI workflow](.github/workflows/ci.yml) runs the Python and front-end checks on pull requests to `dev` and `main` and on the commits that reach them, and scans both lock files for known vulnerabilities. It installs only from the lock files and uses no secrets or cloud credentials. The planned deployment uses GitHub Actions, Terraform, ECS Fargate and RDS for PostgreSQL. See [AWS deployment](docs/project-plan.md#aws-deployment) and [delivery pipelines](docs/project-plan.md#delivery-pipelines).

## Testing and evaluation

The unit tests cover the settings module, the logging, password hashing, the rules for a new password, the sign-in and password set-up routes and their errors with the database work replaced, the health and readiness checks, the limits of the connection pool and the SQL of the migrations, and one component test checks that the front-end page shows the product name. They need no network, database or project data. The [integration tests](#run-the-database-tests) run on a separate local PostgreSQL database with invented data.

The planned assistant will be evaluated for retrieval and answer quality on a question set with a sealed held-out part. No assistant evaluation results exist yet. See [retrieval evaluation](docs/rag-plan.md#retrieval-evaluation) and [answer evaluation](docs/rag-plan.md#answer-evaluation).

## Technology stack and repository layout

**In use:** Python 3.12, FastAPI, Pydantic, psycopg, Alembic, structlog, argon2-cffi, uv, TypeScript, React, Vite, npm and GitHub Actions. PostgreSQL 18 with pgvector runs in Docker for local development.

**Planned:** LangGraph, the Claude API, Terraform and AWS.

| Path | Purpose |
| --- | --- |
| `docs/` | Plans, standards, references and governance procedures |
| `docs/planning/` | Framework adoption record and engineering requirements |
| `src/vora_aip/` | The Python package |
| `migrations/`, `alembic.ini` | The database migrations, written in SQL, and where Alembic finds them |
| `scripts/` | Scripts that are run by hand, such as the one that creates the database roles |
| `tests/unit/` | Tests that need no network, database or project data |
| `tests/postgres/` | Tests that need the local test database |
| `pyproject.toml`, `uv.lock` | Python dependencies, tool settings and the exact locked versions |
| `frontend/` | The TypeScript user interface, with its own `package.json` and `package-lock.json` |
| `docker-compose.yml`, `.env.example` | The local PostgreSQL service, and the settings for it and for the application |
| `data/raw/` | Local folder for the OULAD ZIP, which is not included |

All Python code lives in one package, `vora_aip`, under `src/`, and the user interface in `frontend/`. See the [target layout](docs/project-plan.md#target-repository-layout).

### Set up the Python project

These steps need Linux or WSL, Python 3.12 and [uv](https://docs.astral.sh/uv/) 0.13, from 0.13.4. Earlier releases trust a compromised certificate authority ([reference](docs/references.md#uv-ghsa-hq85-5cpj-mr62)). Local development and CI use Python 3.12.3 and uv 0.13.12. The [license](LICENSE) still applies: it does not grant permission to run or modify the project.

```bash
uv sync --locked
```

This creates `.venv` from the lock file. Then run the checks:

```bash
uv run --no-sync ruff check .
uv run --no-sync ruff format --check .
uv run --no-sync mypy
uv run --no-sync pytest
```

Settings come from environment variables:

| Variable | Values | Default |
| --- | --- | --- |
| `VORA_AIP_ENVIRONMENT` | `local`, `test` or `production` | None: it must be set |
| `VORA_AIP_LOG_LEVEL` | `DEBUG`, `INFO`, `WARNING` or `ERROR` | `INFO` |
| `VORA_AIP_DATABASE_HOST` | Host name or address of PostgreSQL | None: it must be set |
| `VORA_AIP_DATABASE_PORT` | 1 to 65535 | `5432` |
| `VORA_AIP_DATABASE_NAME` | Name of the database | None: it must be set |
| `VORA_AIP_DATABASE_USER` | Login of the service | None: it must be set |
| `VORA_AIP_DATABASE_PASSWORD` | Password of that login | None: it must be set |
| `VORA_AIP_INSTITUTION_IDENTIFIER` | Identifier of the institution that this deployment serves, such as `vora-university` | None: it must be set |
| `VORA_AIP_TRUSTED_ORIGIN` | The address of the pages, with scheme, host and port. It needs `https` in `production` | None: it must be set |
| `VORA_AIP_MIGRATION_USER` | Login of the migrations. The service does not read it | None: the migrations need it |
| `VORA_AIP_MIGRATION_PASSWORD` | Password of that login. The service does not read it | None: the migrations need it |
| `VORA_AIP_DATABASE_POOL_MAX_SIZE` | Most connections that one process opens, 1 to 50 | `5` |
| `VORA_AIP_DATABASE_CONNECT_TIMEOUT_SECONDS` | Longest wait for a connection, 2 to 60 | `5` |
| `VORA_AIP_DATABASE_STATEMENT_TIMEOUT_MS` | Longest time for one statement of the service, 100 to 60000 | `5000` |

`VORA_AIP_LOG_LEVEL` sets the lowest level that is logged. `DEBUG` applies to this project's own code only; other libraries never log below `INFO`.

### Logs

Once its settings are read, the service writes one line for each log record to standard output. In the `local` environment the line is readable text. At level `INFO` or `DEBUG` it starts with:

```text
16:00:00Z  INFO      service_starting  environment=local  log_level=INFO  [vora_aip.web.app]
```

In `test` and `production` the same record is one line of JSON, for log systems to read:

```json
{"environment": "production", "log_level": "INFO", "event": "service_starting", "level": "info", "logger": "vora_aip.web.app", "timestamp": "2026-12-17T16:00:00.000000Z"}
```

- The time is in UTC.
- Ordinary requests are not logged yet. A line written during a request has its `request_id`, which is also in the `X-Request-ID` header of the response. The server's access log is off, because it holds client addresses and query strings.
- Both formats leave out the same private details.
- An exception is logged with its type and code locations, without its message or local variables. The readable format shows the last three locations only. When start-up or shutdown fails, the details are withheld.
- Some messages of `asyncio`, and a record that cannot be turned into a line, are replaced by a fixed text, because the original can hold private values.
- The service cannot recognise a private value that code puts into a message or a field itself. The rules in [AGENTS.md](AGENTS.md#implementation-and-security) forbid it.
- A library that adds its own log handler writes in its own format.
- Messages written before the settings are read, including a start refused for invalid settings, stay in plain text.

### Start the service

The service reads its settings from the environment. On a development machine they are in `.env`; create that file as described in [Start the database](#start-the-database). The service, the migrations and the role script each read the file themselves and take only their own settings, so no password is loaded into the terminal. A variable that is set in the terminal comes before the same one in the file.

The commands from here on need the project's environment to be active, once in each terminal:

```bash
source .venv/bin/activate
```

Then start the service:

```bash
python -m vora_aip
```

It listens on this machine only. In a second terminal, check that it runs:

```bash
curl http://127.0.0.1:8000/health
```

The answer is `{"status":"ok"}`, also without a database. To check the database as well:

```bash
curl --include http://127.0.0.1:8000/ready
```

The answer is 200 with `{"status":"ready"}`, or 503 with `{"status":"unavailable"}` when the database does not answer within 2 seconds. The service starts without a database and connects when there is one. Press Ctrl+C in the first terminal to stop the service. With a missing or invalid setting, it stops at once and names the variable.

The other endpoints are the [sign-in routes](docs/system-design.md#sign-in-and-session) under `/api/v1/auth`. Nothing makes an account or a set-up code yet, so the local database has no account that can sign in; the database tests make their own. Outside production, the API documentation is at `http://127.0.0.1:8000/docs`; that page loads its scripts from a public content delivery network.

### Start the database

PostgreSQL 18 with pgvector runs in Docker, for local development only. These steps need Linux or WSL, OpenSSL, and Docker Engine 28.0.0 or later with Compose. Before 28.0.0, other machines on the same local network segment can reach a port that is published on `127.0.0.1` only ([reference](docs/references.md#docker-port-publishing)). Port 5432 must be free. Run the commands from the repository root.

First create `.env` with random passwords and the local settings. Git ignores this file, and the command does not replace an existing one:

```bash
(set -C; umask 077; grep -E '^[A-Z_]+=' .env.example | while IFS= read -r line; do case "$line" in *PASSWORD=) line="$line$(openssl rand -hex 24)";; esac; printf '%s\n' "$line"; done > .env)
```

A `.env` from before the sign-in routes needs the two lines `VORA_AIP_INSTITUTION_IDENTIFIER` and `VORA_AIP_TRUSTED_ORIGIN` from `.env.example`. Add them by hand. One from before the database roles existed needs an update. Keep its `POSTGRES_PASSWORD` line, because the database already uses that password, and replace the other lines with new ones:

```bash
(set -C; umask 077; { grep '^POSTGRES_PASSWORD=' .env && grep -E '^VORA_AIP_[A-Z_]+=' .env.example | while IFS= read -r line; do case "$line" in *PASSWORD=) line="$line$(openssl rand -hex 24)";; esac; printf '%s\n' "$line"; done; } > .env.new && mv .env.new .env)
```

Then [create the database roles](#create-the-database-roles). The script also gives an existing schema to its new owner, so the data stays.

Start the database and wait until it is healthy. The first start downloads the image. A `POSTGRES_PASSWORD` set in the shell would replace the one in `.env`, so the first command clears it:

```bash
unset POSTGRES_PASSWORD
docker compose up --detach --wait
```

It listens on `127.0.0.1:5432` only, with the database `vora_aip` and the user `postgres`. Without a password, Compose refuses to start. `docker compose config` prints the password, so do not share its output.

Stop it and keep the data:

```bash
docker compose down
```

**Reset: this permanently deletes all data in the local database.** The next start creates an empty one:

```bash
docker compose down --volumes
```

`POSTGRES_PASSWORD` is stored in the database on the first start. Changing it in `.env` later has no effect until a reset.

### Create the database roles

Neither the service nor the migrations use the superuser, because row-level security does not apply to it. Create their roles once, again after a reset, and again when a new version adds a role:

```bash
python scripts/set_up_database_roles.py
```

| Role | Can sign in | Rights |
| --- | --- | --- |
| `vora_aip_owner` | No | Owns the schema and the tables |
| `vora_aip_migrator` | Yes | Runs the migrations, working as the owner |
| `vora_aip_lookup` | No | Owns the two functions that find an institution or a session before the institution is known, and reads only the columns they need |
| `vora_aip_audit_reviewer` | No | Reads the audit events of one institution at a time, and nothing else |
| `vora_aip_web` | Yes | The service. It reads and writes only what the migrations allow, within one institution |

The script signs in as `postgres` with `POSTGRES_PASSWORD`. Running it again is safe, and puts a changed password from `.env` into the database. It accepts only the databases `vora_aip` and `vora_aip_test` on this machine, and never the environment `production`.

At the end it looks for rights that it never gives, such as a login that owns a table or belongs to another role. If it finds one, it changes nothing and logs `database_roles_have_unexpected_rights` with the kind. Such a right comes from a change by hand: take it back, or reset the database. The rights on single tables come from the migrations, and the script does not check them.

The service refuses a login that can bypass row-level security or take another role. `/ready` then stays at 503, and the log says `database_login_not_restricted`.

### Run the migrations

Migrations change the structure of the database, step by step. They are in `migrations/versions/`, written in SQL. To read the SQL first, without a database:

```bash
alembic upgrade head --sql
```

Apply every migration that has not run yet:

```bash
alembic upgrade head
```

The database roles must exist first. The first migration creates the schema `vora_aip`, the second the tables for institutions, faculties and staff, the third the tables for set-up codes and sessions with their two functions, the fourth the table for audit events, the fifth the table that counts sign-in attempts, and the sixth lets that table count password set-ups too. The fourth needs the role `vora_aip_audit_reviewer`, so run the role script again before it. Alembic keeps the current revision in the table `public.alembic_version`. To go one step back, use `downgrade -1` in place of `upgrade head`. **A step back from a migration that created tables deletes them with their rows.** A step back from the sixth empties the counted attempts. Run one migration command at a time: nothing stops two from running together.

### Read the audit events

Sign-in, sign-out and password set-up write audit events. The role that reads them cannot sign in, so open the database as the superuser:

```bash
docker compose exec postgres psql --username=postgres vora_aip
```

Then take the reviewer role, choose an institution by its key, and read:

```sql
SET ROLE vora_aip_audit_reviewer;
SET vora_aip.institution_id = '1';
SELECT * FROM vora_aip.audit_events ORDER BY occurred_at;
```

### Run the database tests

These tests remove and create the project schema, so they need a database of their own. Create it once, with the container running:

```bash
docker compose exec postgres createdb --username=postgres vora_aip_test
```

Give the roles their rights on it, also once:

```bash
VORA_AIP_DATABASE_NAME=vora_aip_test python scripts/set_up_database_roles.py
```

Then run the tests:

```bash
VORA_AIP_ENVIRONMENT=test VORA_AIP_DATABASE_NAME=vora_aip_test pytest tests/postgres
```

They refuse every database except `vora_aip_test` on this machine. They also refuse to run while a variable of the PostgreSQL client library, such as `PGHOSTADDR`, is set, because it can send the connection to another server. The tests of the role script and of the audit events sign in as the superuser, inside a transaction that is undone. The other connections save their invented rows, so `vora_aip_test` keeps the rows and the schema of the last test. Each test that needs the schema builds it again. The normal `pytest` command skips all of these tests.

### Set up the front end

The front end is a React page built with Vite. It shows the product name only, calls no API and loads nothing from another site. These steps need Linux or WSL and [nvm](https://github.com/nvm-sh/nvm). They were run with Node.js 26.15.1 and npm 11.21.3.

```bash
cd frontend
nvm install
nvm use
npm ci
```

`nvm install` reads the Node.js version, 26.15.1, from `.nvmrc`. `npm ci` installs the exact versions in `package-lock.json` and runs no install script, because `.npmrc` turns them off. Another major version of Node.js or npm is refused, and so is a Node.js 26 release before 26.15.1, because those have a critical vulnerability ([reference](docs/references.md#nodejs-cve-2026-143945)). Then run the checks:

```bash
npm run lint
npm run format:check
npm run typecheck
npm test
npm run build
```

The build writes the page to `frontend/dist/`. To open it on this machine:

```bash
npm run preview
```

The page is at `http://127.0.0.1:4173/`. Press Ctrl+C to stop it. It is not served by FastAPI yet.

## Current limitations

- Staff sign-in, with password set-up, is the only application feature, and it has API routes only. The records features, user interface screens, assistant, approval workflow and public demo are planned, not built.
- The database has only the tables for institutions, faculties, staff accounts, set-up codes, sessions, sign-in attempts and audit events, without data. Only the sign-in and password set-up routes use them.
- There is no container image of the application and no cloud deployment.
- The dependency scan finds only published vulnerabilities in the locked packages. It does not cover uv, Node.js or npm themselves, and `uv audit` is still a preview feature.
- Performance, reliability and security targets are proposed and have not been measured.

## Roadmap

1. Set up the project: Python and TypeScript tooling, and CI.
2. Build the PostgreSQL database and the FastAPI service.
3. Build the records screens in TypeScript and make them ready to operate, then prepare the AWS deployment.
4. Add the read-only assistant, then policy answers with citations.
5. Add one approved write with human review, then release `v1.0.0` with the public demo.
6. Add at-risk insights, then prepare for an institutional pilot.

See the [full roadmap](docs/project-plan.md#roadmap).

## Engineering and Governance

| Framework | Selected version | Vora AIP status |
| --- | --- | --- |
| AI/ML Engineering Framework | `v3.0.0` | Adopted. Requirements are mapped to the plan; results come with each phase. |
| AI Agent Governance Framework | `v3.2.0` | Adopted, with two recorded process deviations. Verification of technical enforcement is open. |
| Account repository governance | `v1.2.0` | Adopted, with one recorded exception. Repository settings are applied; a few checks of them are open. |

See the [framework adoption record](docs/planning/framework-adoption.md) for exact commits, exceptions and open checks, and the [engineering requirements](docs/planning/engineering-requirements.md) for the criteria each phase must meet.

## Documentation

- [Production plan](docs/project-plan.md): requirements, decisions, architecture and roadmap
- [Vora University profile](docs/university-profile.md): the simulated institution, and what is real or invented
- [Workflows](docs/workflows.md): how staff use the platform, step by step
- [System design](docs/system-design.md): modules, request flow, API routes and error format
- [Database requirements](docs/database-requirements.md): what the PostgreSQL database must store and protect
- [University data practices](docs/university-data-practices.md): ideas taken from universities and education standards
- [RAG plan](docs/rag-plan.md) and [UI plan](docs/ui-plan.md)
- [Standards baseline](docs/standards-baseline.md) and [engineering references](docs/references.md)
- [Framework adoption record](docs/planning/framework-adoption.md) and [engineering requirements](docs/planning/engineering-requirements.md)

## About Vora

Vora is an independent engineering portfolio brand created by [Chathuranga Sudusinghe](https://github.com/chathuranga-sudusinghe), focusing on applied AI, machine learning, and production-oriented software engineering.

Vora is not a registered company or commercial entity. Business environments and organizational scenarios represented in its projects are simulated for engineering and demonstration purposes.

Vora's software systems are designed as real engineering work with production-oriented architecture, security, testing, scalability, maintainability, and cloud deployment practices.

No Vora AIP feature is built yet. The [current status table](docs/project-plan.md#current-status) separates what is built from what is planned.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) and the [agent instructions](AGENTS.md). External code contributions are not currently accepted. Work integrates into `dev`. The `main` branch is reserved for approved stable releases.

## License

Vora AIP is a [sole-owned project](https://github.com/chathuranga-sudusinghe/.github/blob/dev/GOVERNANCE.md#sole-owned-designation) of Chathuranga Sudusinghe. Eligible original material in revisions carrying the [Proprietary Software License - All Rights Reserved](LICENSE) is governed by that license. Third-party datasets, libraries and separately licensed material remain subject to their own terms.

OULAD and material derived from it are not covered by that license. OULAD attribution: Kuzilek, J., Hlosta, M. and Zdrahal, Z. (2017) "Open University Learning Analytics dataset", *Scientific Data*, 4, 170171. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
