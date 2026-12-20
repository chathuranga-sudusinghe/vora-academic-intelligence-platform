# System design

This document shows how the parts of Vora Academic Intelligence Platform (Vora AIP) fit together in code: the modules, the path of a request, the API routes and the error format. It sits between the [workflows](workflows.md), which say what people do, and the code. The services, the security boundaries and the reasons behind them are in the [project plan](project-plan.md#target-architecture).

Status: Target design. Only the package, its settings and logging, the database connection pool, the transaction for one institution, the first five tables, the sign-in and session functions, and the routes `GET /health` and `GET /ready` exist. Everything else here is PROPOSED unless it names an accepted decision from the [project plan](project-plan.md#decisions).

## Contents

- [Modules](#modules)
- [Request flow](#request-flow)
- [Database context](#database-context)
- [API rules](#api-rules)
- [API routes](#api-routes)
- [Error format](#error-format)
- [API contract](#api-contract)
- [Not settled](#not-settled)
- [Open questions](#open-questions)

## Modules

All Python code is in one package, `vora_aip` (D2). Three services run from it: the web service, the assistant worker and the executor worker (D22).

| Module | Does | May use | Runs in |
|---|---|---|---|
| `web` | Routes, request and response models, error responses, security headers | `identity`, `records`, and the request side of `assistant` and `knowledge`; `db` only to open the pool and for `GET /ready` | Web service |
| `identity` | Sign-in, sessions, accounts, roles, module access | `db` | Web service; scope checks in all three |
| `records` | Students, enrolments, results, modules, dashboard, exports, and the approved correction | `identity`, `db` | Web service; the approved correction in the executor worker |
| `assistant` | Question requests, graph, read tools, model gateway, proposals | `identity`, `knowledge`, `db` | Requests and decisions in the web service; graph, tools and gateway in the assistant worker |
| `knowledge` | Policy documents, retrieval, citations | `identity`, `db` | Indexing and retrieval in the assistant worker; opening a citation in the web service |
| `db` | Connections, transactions, institution and staff context, queries | Nothing above it | All three |
| `workers` | Start-up and job loops | `assistant`, `records`, `knowledge`, `db` | The two workers |

Rules:

- A route holds no business rule and no SQL. It checks the input, calls one service function and returns the result.
- Permission checks are in `identity` and are used by every service function. A screen or a route cannot skip them.
- The web service never imports the model gateway, and the executor worker never imports the graph or the gateway. An automated check on imports enforces this.
- Only `db` opens a transaction, and it sets the context described in [Database context](#database-context) first.

## Request flow

A change to a record, such as W4:

```mermaid
sequenceDiagram
    participant B as Browser
    participant W as Web service
    participant D as PostgreSQL
    B->>W: PATCH with session cookie, CSRF token and row version
    W->>D: Session function: look up the session hash
    D-->>W: Institution and staff keys only
    W->>D: Begin, set institution and staff member
    W->>D: Lock and check the staff record, then the session
    W->>D: Check role, scope and row version
    alt Allowed and current
        W->>D: Save the change and the audit event
        W->>D: Commit
        W-->>B: 200 with the new values and row version
    else Refused
        W->>D: Roll back
        W-->>B: Error in the standard format
    end
```

A question to the assistant, such as W9:

```mermaid
sequenceDiagram
    participant B as Browser
    participant W as Web service
    participant D as PostgreSQL
    participant A as Assistant worker
    B->>W: POST question with an idempotency key
    W->>D: Save the question, its job and the audit event
    W-->>B: 202 with the question ID
    A->>D: Claim the job and check current access
    A->>D: Read through the reporting views
    A->>D: Check access again, then store the answer
    loop Until a final status or a set time
        B->>W: GET question
        W->>D: Check current access
        W-->>B: Status, then the answer
    end
```

The web service never waits for the model. If the model is unavailable, the question stays queued and every records page keeps working (BR9).

## Database context

Row security returns nothing until a transaction has its context. `institution_transaction` in `vora_aip.db.transactions` sets the institution for one transaction, in the PostgreSQL setting `vora_aip.institution_id`. The staff member is added with the sessions. Each kind of work sets it in one order:

| Work | Steps |
|---|---|
| Sign-in | Sign-in function; in a first transaction, count the attempt; in a second one, find the account by user name; check the password outside any transaction; in a third one, lock the account, confirm that it is still active and that its password has not changed since the check, end the earlier session of the browser, create the session, audit, give the attempt back; commit. Each transaction sets the institution first |
| Password set-up | Check the rules for the new password; sign-in function; in a first transaction, count the attempt; hash the new password outside any transaction; in a second one, check the account and its open code without a lock, so that a refusal waits for nobody; if they are right, lock the account, then the code, and check both again; mark the code used; save the password; end its sessions; give the attempt back; audit; commit. Each transaction sets the institution first |
| Signed-in request | Session function; begin; set the institution and the staff member; check the account and the session again; do the work; commit |
| Job | Claim function; begin; set the institution; claim the job; commit. Each later transaction sets the institution and the staff member stored with the job, and checks current access |
| Maintenance | Read the list of institutions; then, for each one: begin; set the institution; do the work; commit |

During sign-in and password set-up no staff member is set, so no student record can be read. A refusal changes nothing else, but its audit event is saved, so that transaction commits and does not roll back. An unknown or inactive institution has no audit trail, so the service writes a log entry instead. If the audit event cannot be written, the change is undone, but the attempt stays counted.

**Demo.** The demo runs in its own service with its own database, and a demo session takes the place of the staff member:

| Work | Steps |
|---|---|
| Start | After the bot check: begin; set the demo institution; create the demo session; commit |
| Visitor's request | Session function, which returns the institution and the demo session; begin; set both; check the demo session again; do the work; commit |
| Visitor's job | Claim function, which returns the institution and the demo session of an eligible job; begin; set both; claim the job; commit. Each later transaction, including the one that stores the answer, sets both from the job and checks that the demo session has not ended |

- A worker never handles a visitor's rows without that visitor's demo session set.
- In the demo service, sign-in and password set-up are turned off by the deployment's settings. They return 404 to everyone, with or without a cookie. The demo's sign-in link opens the main service.
- Tests cover one visitor's job being claimed, read or published under another visitor's session, a job whose demo session has ended, and a call to the sign-in and set-up routes without a cookie.

The demo service has no credentials or network route to the main database ([public demo](project-plan.md#public-demo)).

Four reads happen before the institution is known. Each has one caller and returns only what is shown:

| Read | Called by | Input | Returns |
|---|---|---|---|
| Sign-in function | Web runtime role | Institution identifier | The key of that active institution, or nothing |
| Session function | Web runtime role | Session hash | The institution and staff keys of a session that has not ended, for an active account and institution, or nothing |
| Claim function | The worker role that runs that kind of job | Kind of job | An institution with eligible work, found from queue metadata only |
| List of institutions | Maintenance role | None | Institution keys |

Rules for the three functions:

- A function that runs with its owner's rights (`SECURITY DEFINER`) belongs to a role that cannot sign in and can read only the columns the function needs. For the session function these are the session's hash, institution, staff member and times, and the key and active state of the account and the institution; for the sign-in function, the institution's key, identifier and active state. The web runtime role may run both functions, and no other role may. In the demo database, the demo runtime role takes its place and has no right to the sign-in function. Policies for that owner only let it past forced row security ([D44](project-plan.md#decisions)). In the database the two are `vora_aip.find_active_institution` and `vora_aip.find_session`, owned by `vora_aip_lookup`.
- Its `search_path` is fixed to trusted schemas, with `pg_temp` last. The right to run it is removed from `PUBLIC` in the transaction that creates it, then given only to the caller in the table ([reference](references.md#postgresql-create-function)).
- It accepts one exact value and never a pattern or a list, so it cannot be used to browse institutions or sessions.
- A result from the session function proves nothing by itself. The account and the session are checked again inside the transaction.
- Tests use the real runtime roles and show the refusals: a role calling another role's function, a direct read of the tables, an ended session, an inactive institution, and a read of another institution's rows after the context is set.

## API rules

- **Base path.** Every route below starts with `/api/v1`. The health routes do not.
- **Identity.** The person, role and institution come from the session, never from the path, the query or the body. Sign-in and password set-up are the only exceptions, because no session exists yet.
- **Out of scope looks missing.** A record outside the person's scope returns the same 404 as one that does not exist.
- **Keys in paths.** A path uses the generated key, never a student number. A student number is sent in a request body, so that it does not reach the browser history or the access logs.
- **CSRF.** Every `POST` and `PATCH` sends the CSRF token in a header, including the ones that only read. The token comes from `GET /auth/session`, and is sent in `X-CSRF-Token`. It is derived from the session ID, so it is not stored. Sign-in, password set-up and the start of a demo session have no session yet, so they check the `Origin` header instead. It must equal the one trusted origin in the deployment's settings. A missing or `null` origin is refused.
- **Sign-in and password set-up** are limited by user name within the institution and by network address, whether or not the account exists. The limit is shared by all running copies of the service. For each of the two it is 10 failures for a user name and 100 for an address, in 15 minutes ([D48, D50](project-plan.md#decisions)). They are counted apart, so one never blocks the other. An IPv6 address counts as its /64 network. Forwarded address headers are ignored until the proxy is chosen in Phase 4. Every wrong sign-in or set-up has the same status, message and fields, and an unknown account still costs a password check or a password hash, so that the time taken is similar. The answers for a refused origin, a bad field, a new password that breaks a rule, a reached limit and a busy service differ, because they say nothing about an account. An attempt is given back when the service is too busy to check or hash the password. After a lost database, a cancelled request or an unexpected failure it stays counted.
- **New passwords** have 15 to 128 characters and are checked against a list of common passwords, for one repeated piece, and for the user name or the institution identifier with only digits, spaces or punctuation ([D49](project-plan.md#decisions)). The check uses only what the person typed and the settings. It comes before the attempt is counted, so a refused password leaves the code open.
- **Size.** A request body has at most 64 KB, for every route. A larger one is refused before it is read in full.
- **Session cookie.** It is named `__Host-vora_session`, with `HttpOnly`, `Secure`, `SameSite=Lax` and `Path=/`. It holds the random session ID only.
- **Stale edits.** A change sends the `row_version` it was based on. An old version returns 409 with the current values.
- **Repeated requests.** A `POST` that creates or decides something carries an idempotency key. A repeat returns the first result, if it is still in the person's current scope ([staff scope](database-requirements.md#staff-scope)). A set-up code is the exception: it is shown once and never stored in readable form, so a repeat says only that the account or code was already created.
- **Deletes** are a preview followed by a `POST` that repeats the counts the person saw.
- **Lists** come in pages, in a fixed order, with a maximum page size set by the server.
- **Exports** are limited to 50,000 rows for each file (D37). A larger one is refused, not cut.
- **Caching.** Every signed-in and demo response, and every response from the `/auth` routes, carries `Cache-Control: no-store`. The service sets it on every route under `/api/v1`.

## API routes

**Built so far:** `POST /auth/sign-in`, `GET /auth/session`, `POST /auth/sign-out` and `POST /auth/password-setup`. `GET /auth/session` gives the name, the role and the CSRF token; the scope comes with staff access, and the demo session with the demo. A test compares this line with the routes that the service registers.

"Any" in the role column means `staff` or `administrator`. "Scope" means the person's modules or the whole institution (D35). "Whole" means that whole-university scope is required.

### Sign-in and session

| Workflow | Route | Role | Scope | Phase |
|---|---|---|---|---|
| W1, W14 | `GET /public/options`: whether the demo is available, and the name of the institution to show. Both come from the deployment's settings, not from the database | None | None | 2 |
| W1 | `POST /auth/sign-in`: user name, password. The server adds the institution identifier, from the deployment's settings or the web address (D36). A success is 204 with the cookie | None | None | 2 |
| W16 | `POST /auth/password-setup`: user name, set-up code, new password. The institution is found as at sign-in. A success is 204 without a cookie, and the person then signs in | None | None | 2 |
| W1, W14 | `GET /auth/session`: name, role, scope and CSRF token; for a visitor, the demo session | Any, or visitor | Own session | 2 |
| W1 | `POST /auth/sign-out` | Any | Own session | 2 |

### Records

| Workflow | Route | Role | Scope | Phase |
|---|---|---|---|---|
| W2 to W5 | `GET /reference-lists`: labels for forms and filters | Any, or visitor | None: labels only | 2 |
| W2 | `POST /enrolments/search`: student number, filters and page; changes nothing | Any, or visitor | Scope | 2 |
| W2 | `GET /students/{student_id}`: the student and their visible enrolments | Any, or visitor | Scope | 2 |
| W2 | `GET /enrolments/{enrolment_id}`: results and activity summary | Any, or visitor | Scope | 2 |
| W3 | `POST /students`: a new student with the first enrolment | Any | Whole | 2 |
| W3 | `POST /enrolments`: another enrolment, by student number | Any | Scope | 2 |
| W4 | `PATCH /students/{student_id}`: details shared by all modules | Any | Whole | 2 |
| W4 | `PATCH /enrolments/{enrolment_id}` | Any | Scope | 2 |
| W5 | `POST /enrolments/{enrolment_id}/results` | Any | Scope | 2 |
| W5 | `PATCH /results/{result_id}`: new value and reason | Any | Scope | 2 |
| W6 | `GET /results/{result_id}/deletion-preview` and `POST /results/{result_id}/deletion` | `administrator` | Scope | 2 |
| W6 | `GET /enrolments/{enrolment_id}/deletion-preview` and `POST /enrolments/{enrolment_id}/deletion` | `administrator` | Scope | 2 |
| W6 | `GET /students/{student_id}/deletion-preview` and `POST /students/{student_id}/deletion` | `administrator` | Whole | 2 |
| W17 | `GET /modules`: modules and their presentations | Any, or visitor | Scope | 2 |
| W17 | `GET /presentations/{presentation_id}`: dates, assessments and online resources | Any, or visitor | Scope | 2 |

Confirming provisional marks has no route yet ([Not settled](#not-settled)).

### Dashboard and exports

| Workflow | Route | Role | Scope | Phase |
|---|---|---|---|---|
| W7 | `GET /dashboard`: the whole scope, or one presentation | Any, or visitor | Scope | 3 |
| W8 | `POST /exports/enrolments`: CSV with the filters in use | Any | Scope | 3 |
| W8 | `POST /exports/dashboard`: CSV of one named dashboard table | Any | Scope | 3 |

### Assistant

| Workflow | Route | Role | Scope | Phase |
|---|---|---|---|---|
| W9, W10 | `GET /conversations` and `GET /conversations/{conversation_id}` | Any, or visitor | Own, and still in scope | 5 |
| W9, W10, W12 | `POST /questions`: the question, in a new or an existing conversation. Returns 202 | Any; visitor for W9 and W10 only | Scope | 5; policy questions from 6, corrections from 7 |
| W9, W10, W12 | `GET /questions/{question_id}`: status, answer and sources; where a reviewer is offered, the exact text to send | Any; visitor for W9 and W10 only | Own, and still in scope | 5 |
| W10 | `GET /citations/{citation_id}`: the cited passage | Any, or visitor | From their own answer, and still in policy scope | 6 |
| W10, W11 | `POST /questions/{question_id}/escalation`: send the exact text shown to a reviewer | Any | Own question, and still in policy scope | 6 |
| W11 | `GET /escalations` and `GET /escalations/{escalation_id}` | Named reviewer | Reviewer's policy scope | 6 |
| W11 | `POST /escalations/{escalation_id}/reply` and `POST /escalations/{escalation_id}/closure` | Named reviewer | Reviewer's policy scope | 6 |
| W12 | `GET /proposals`: the approval queue, in priority order | `administrator` | Scope | 7 |
| W12 | `GET /proposals/{proposal_id}`: the exact change, its evidence and outcome | Requester, or `administrator` | Scope | 7 |
| W12 | `POST /proposals/{proposal_id}/decision`: approve or reject | `administrator`, not the requester | Scope | 7 |

The server checks these rules when the route is used, not when the page was opened:

- **Citation.** It must belong to an answer the person may still open, and the document must still be approved, in force and in the person's policy scope. Otherwise the reply is 404 and does not give the title.
- **Saved policy answer.** Each time a question or a conversation is opened, every document the answer cites is checked in the same way. If one is withdrawn, expired or out of scope, the answer, its sources and their titles are withheld, and the page says only that the answer is no longer available. The same answer is not sent to the model as an earlier turn.
- **Escalation.** The request carries the digest of the exact text the person saw. It is refused if the text has changed, if the person has lost access to the policy scope, or if no reviewer is available for it.
- **Reviewer routes.** The reviewer's appointment must be current for that policy scope.
- **Correction.** A request for a change can create a proposal only for a signed-in staff session. For a visitor, the assistant explains that the demo changes nothing.
- **Before its phase,** a policy question or a request for a change is declined with a message that it is not available yet.

No route executes a change. An approval only adds the job, and the executor worker does the rest ([assistant workflow](project-plan.md#assistant-workflow-and-approvals)).

### Staff access and demo

| Workflow | Route | Role | Scope | Phase |
|---|---|---|---|---|
| W16 | `GET /staff` and `GET /staff/{staff_id}` | `administrator` | Whole | 2 |
| W16 | `POST /staff`: create an account | `administrator` | Whole | 2 |
| W16 | `PATCH /staff/{staff_id}`: name, role, active or inactive, with the row version | `administrator` | Whole | 2 |
| W16 | `POST /staff/{staff_id}/setup-code`: a new single-use code | `administrator` | Whole | 2 |
| W16 | `POST /staff/{staff_id}/access`: give access | `administrator` | Whole | 2 |
| W16 | `PATCH /staff-access/{access_id}`: change the end date; `POST /staff-access/{access_id}/ending`: end it now, or cancel it before it starts. Both send the row version | `administrator` | Whole | 2 |
| W16 | `POST /staff/{staff_id}/reviewer-scopes`: name a policy reviewer | `administrator` | Whole | 6 |
| W16 | `PATCH /reviewer-scopes/{reviewer_scope_id}` and `POST /reviewer-scopes/{reviewer_scope_id}/ending`: the same changes as for access, with the row version | `administrator` | Whole | 6 |
| W14 | `POST /demo/sessions`: start, after the bot check | None | None | From the demo build |
| W14 | `POST /demo/sessions/end` | Visitor | Own session | From the demo build |

Every W16 route refuses a change to the administrator's own account, access or reviewer appointment.

A visitor's routes use the demo database only. A visitor's questions are real: they are stored for that session and answered by the demo's assistant worker. The demo's escalation and approval walkthrough are simulations in the browser, so they have no route. Every route not marked for visitors refuses a demo session on the server.

### Later

W13 (audit trail) and W15 (at-risk insights) come after v1.0.0. Their routes are added here in the issues that build them.

### Not settled

Confirming the provisional marks of an assessment (W5) has no route until these are decided: who confirms, which results are included, how a result that changed after the page was opened is handled, and what the history and the audit record hold. See the [open question](workflows.md#open-questions).

### Health

| Route | Answers |
|---|---|
| `GET /health` | The process is running. It touches nothing else |
| `GET /ready` | The service can reach its database. It returns no detail |

`GET /ready` answers 200, or 503 when no query succeeds within 2 seconds. Its 503 has a fixed short body and not the [error format](#error-format), because it is read by machines. The answer does not wait for a query that is slow to cancel.

### Connection pool

Each process has one pool of asynchronous connections, which opens and closes with the service. Opening does not wait for the database, so the service starts and recovers without a restart. The limits are settings: 5 connections, 5 seconds to get one and 5 seconds for a statement. These are starting values, not measured ones. The pool refuses a login that can bypass row security or take another role, and clears every setting of a connection when it comes back.

## Error format

Errors use Problem Details for HTTP APIs ([RFC 9457](references.md#rfc-9457-problem-details-for-http-apis)), with the media type `application/problem+json`.

| Field | Meaning |
|---|---|
| `type`, `title`, `status`, `detail` | The standard fields. `detail` is a plain sentence for the person |
| `code` | A fixed name the front end uses to choose what to show |
| `request_id` | A UUID, the same one as in the logs, the audit trail and the `X-Request-ID` header of every response. The service makes it, and ignores one that a browser sends |
| `errors` | For a refused form: the field and what is wrong. It never repeats the submitted value |

```json
{
  "type": "about:blank",
  "title": "Conflict",
  "status": 409,
  "detail": "This record changed after you opened it. Nothing was saved.",
  "code": "stale_edit",
  "request_id": "00000000-0000-4000-8000-000000000001"
}
```

| Status | When | Example codes |
|---|---|---|
| 400 | The request cannot be read | `malformed_request` |
| 401 | Sign-in or password set-up failed, or the session is missing or has ended | `sign_in_failed`, `setup_failed`, `session_ended` |
| 403 | The role does not allow the action, or the CSRF or origin check failed | `not_allowed`, `csrf_failed`, `origin_refused` |
| 404 | The record does not exist, or is outside the person's scope | `not_found` |
| 405 | The address does not accept this kind of request | `method_not_allowed` |
| 409 | The record or the counts changed, or the state does not allow the action | `stale_edit`, `counts_changed`, `already_decided`, `last_administrator` |
| 413 | The request body is over 64 KB | `request_too_large` |
| 422 | A value breaks a rule, or an export is too large | `invalid_fields`, `export_too_large` |
| 429 | Too many attempts or questions. `Retry-After` says when to try again | `too_many_requests` |
| 500 | An unexpected failure, or a write whose outcome is unknown | `unexpected_error`, `outcome_unknown` |
| 503 | The service is busy or the database is unavailable. A route that changes a record also says that nothing was saved, when that is certain | `try_again` |

- A failed sign-in has one message for every cause: an unknown institution, a wrong name, a wrong password, a password not set yet or an inactive account. Password set-up has one message for every cause too.
- A 401 carries a `WWW-Authenticate` header, as HTTP requires ([reference](references.md#rfc-9110-401-unauthorized)). Its scheme name is the project's own, `Session`, so that the browser does not open its own sign-in box. This is tested in the supported browsers in Phase 2.
- FastAPI's own validation errors are changed into this format, because the default body can repeat what the person typed.
- No error shows SQL, a stack trace or the name of an internal service.
- `outcome_unknown` asks the person to check the record before trying again. Password set-up uses it when the reply to its commit is lost, and asks the person to try to sign in. Sign-in and sign-out answer `try_again` when the reply to a commit is lost, because repeating them is safe: a session that never reached the browser cannot be used and expires after 30 minutes, and a repeated sign-out finds the session ended.

## API contract

- FastAPI's OpenAPI schema is the one contract (INT-1). The front end's TypeScript types are generated from it at build time, and the schema is not served in production.
- A route, field or code is added within `v1`. Removing one, or changing its meaning, needs a new version.
- Each route has tests for a valid request, a malformed one, a missing session, a role that is too low, a record outside the scope, and a record of another institution.
- A check compares this list with the routes the service registers, so that neither changes alone.

## Open questions

| Question | Recommendation | Needed before |
|---|---|---|
| How does the browser learn that an answer is ready? | Ask again at growing intervals, up to a limit. Consider server-sent events only if this proves too slow | Phase 5 |
| What is the maximum page size? | 100 rows | The first list route |
