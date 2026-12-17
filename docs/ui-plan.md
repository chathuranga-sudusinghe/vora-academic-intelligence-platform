# UI plan

This is the working plan for the Vora AIP user interface: a web front end written in TypeScript and built with Node.js tooling. TypeScript is used from the first screen, and FastAPI provides only the JSON API. Nothing in it is built yet. Its status is Target design / Future work, in the terms of [core §8.1](governance/governance-core.md#81-status-terms).

New ideas go into the [ideas log](#ideas-log) as PROPOSED and become ACCEPTED only when approved. The product-level decisions are D14 and D15 in the [project plan](project-plan.md#decisions).

## Contents

- [Goal and scope](#goal-and-scope)
- [Today](#today)
- [Proposed architecture](#proposed-architecture)
- [Tooling](#tooling)
- [Demo mode](#demo-mode)
- [Security](#security)
- [Accessibility](#accessibility)
- [Testing](#testing)
- [Build order](#build-order)
- [Open questions](#open-questions)
- [Ideas log](#ideas-log)

## Goal and scope

A front end that staff use for records work, the assistant and the approval queue: TypeScript for type safety, a maintained component framework, a committed lock file, automated tests and accessibility checks.

In scope: the records pages, dashboard, exports, the assistant conversation, the approval queue and the escalation review queue ([RAG plan](rag-plan.md#evidence-check-and-escalation)).

The steps behind each screen are in the [workflows](workflows.md).

Out of scope: the business rules, authorization and data access. They stay in the Python back end, so the browser never decides what a person may see or change.

## Today

No user interface exists yet. There is no Node.js project in this repository.

## Proposed architecture

PROPOSED. A single-page application in TypeScript, using React, built with Vite. Node.js is used only to build and test it; production serves the built static files, so there is no second server runtime to patch and scale.

```mermaid
flowchart LR
    B["Staff browser"] -->|"HTTPS, same origin"| W["Web service"]
    W --> S["Built front end<br/>static files"]
    W --> A["FastAPI JSON API<br/>/api/..."]
    A --> D[("PostgreSQL")]
    N["Node.js<br/>build and test only"] -.->|"vite build"| S
```

- **Same origin.** The front end and the API are served from one origin, so one server-side session cookie covers both: `HttpOnly`, `Secure` and `SameSite`, with no token held in browser storage.
- **API first.** FastAPI exposes a JSON API for every screen and renders no pages. Its OpenAPI schema generates the TypeScript types the front end uses, so a change to the API that breaks the front end fails the type check.
- **Server keeps control.** Every API call checks the session, role and scope again. Hiding a button in the browser is a convenience, never a control.
- **Charts** are drawn in the browser from API data with an accessible chart library or plain SVG components.

Alternative considered: Next.js with its own Node.js server, which can render pages on the server. It would add a second runtime in production and a second place where sessions are handled, and it gives little benefit to a signed-in staff tool that does not need search-engine indexing. It stays in the [ideas log](#ideas-log).

## Tooling

PROPOSED, each item needs approval as a development or runtime dependency under the Tier 2 rule in `AGENTS.md`.

| Purpose | Proposed tool |
|---|---|
| Language | TypeScript with `strict` mode on |
| Runtime for build and tests | Node.js, an active long-term support (LTS) release, pinned in `.nvmrc` and the `engines` field |
| Package manager and lock file | npm with a committed `package-lock.json`; CI installs with `npm ci`, the same rule as `uv.lock` (D11, Vora's internal rule M-11) |
| Framework and build | React and Vite |
| API types | Generated from the FastAPI OpenAPI schema |
| Lint and format | ESLint and Prettier |
| Unit and component tests | Vitest and Testing Library |
| End-to-end tests | Playwright, against a local stack with invented data only |
| Accessibility checks | axe, run in the component and end-to-end tests |
| Dependency updates | Dependabot, with `npm audit` in CI |

## Demo mode

The public demo (decision D15, [project plan](project-plan.md#public-demo)) shapes the front end:

- The sign-in page has a **Demo** button next to the sign-in form. It starts an anonymous demo session after the bot check.
- Every demo screen shows a banner: "Demo: Vora University is simulated and its data is invented", with a link to sign in.
- The demo uses the same screens as the full system, in demo mode, so a visitor sees the real product rather than a mock-up. Screens that need a real account, such as staff management, are hidden, and their API routes refuse demo sessions.
- A short guided tour with example questions helps a visitor see the assistant, citations and a refusal within a few minutes, and, after Phase 7, an approval.
- When the demo's limits or budget are reached, the assistant says so and shows stored example answers.

## Security

- Sessions stay server-side; the browser never stores a session token or API key in `localStorage` or `sessionStorage`.
- Every request that changes state sends the CSRF token in a header, and the API rejects requests without it.
- A strict Content Security Policy with no inline scripts, which the static build makes possible.
- Text from records, documents and the model is rendered as text. Assistant answers are shown through a restricted, sanitized renderer and never inserted as raw HTML (OWASP Top 10 for LLM Applications, improper output handling).
- The assistant says it is an AI system before the first question, and every answer is labelled as AI-generated; a reply from a human reviewer is labelled as coming from that person (BR14, EU AI Act Article 50(1) and 50(5)).
- The approval screen shows the exact before-and-after change from the server's frozen proposal, not a copy rebuilt in the browser.
- The front end is held to the same OWASP ASVS Level 2 target as the rest of the web application.

### Design checks before the first screen

Each of these is decided and checked before the first signed-in screen is built:

- **CSRF token.** Issued with the session, rotated at sign-in, read by the front end from a dedicated endpoint and sent in a header on every state-changing request.
- **Cookies.** The `Secure` flag is on in every deployed environment.
- **API schema.** The OpenAPI schema is generated at build time to produce the TypeScript types. It is not served in production.
- **Caching.** Responses for signed-in and demo sessions carry `Cache-Control: no-store`, so no shared cache keeps them.
- **Citation links.** The server turns a citation anchor into a link and allows only approved destinations; the browser never follows a link taken from model output.

## Accessibility

Target: WCAG 2.2 Level AA for full pages and complete processes, checked before every release of any interface, including the demo and the bot check. An accessibility statement states the conformance level, any exceptions and the plan to fix them (BR20). For EU public-sector institutions, conformance evidence follows EN 301 549. Keyboard use for every action, visible focus, labelled form fields, enough colour contrast, and charts with a text or table alternative. After a page change inside the single-page application, focus moves to the main heading and the new page title is announced. Changes in the assistant's state (working, answer ready, escalated, declined) are announced through a live region. Automated checks find only part of the problems, so key flows are also checked by hand with a keyboard and a screen reader.

## Testing

The front end checks run on every pull request with no database and no network beyond the registry install: type check, lint, format check, unit and component tests, and the production build. End-to-end tests need the full local stack with a loaded database, so they follow the same rule as the database checks: started by hand (D9).

## Build order

PROPOSED.

1. Set up the TypeScript project, its tooling and its CI checks (Phase 1).
2. Build the JSON API for sign-in and records, with tests (Phase 2).
3. Build the sign-in, records, dashboard and export screens (Phase 3).
4. Build the assistant screens (Phase 5), the escalation queue (Phase 6) and the approval queue (Phase 7), each with the API it uses.

## Open questions

| Question | Needed before |
|---|---|
| Whether AWS hosting keeps the front end and the API on one origin; how the generated types are backed by runtime contract checks | Phase 4 design (see the [first assistant release checklist](project-plan.md#first-assistant-release-checklist)) |
| React with Vite, or another framework | Setting up the front end |
| npm or pnpm | Setting up the front end |
| Which chart library, if any | Building the dashboard |
| Whether Vora's internal Engineering and Cloud Standard has front-end or Node.js rules (the parts read so far do not cover this) | Setting up the front end |
| `AGENTS.md` has a rule set for Python projects only; a Node.js and TypeScript rule set is needed | Setting up the front end |
| Whether the guided tour is built in or a separate page | Building the demo |
| Where the static files are served from in AWS: the web service, or a CDN such as CloudFront | Phase 4 design |

## Ideas log

| Idea | Why it might help | Status |
|---|---|---|
| React single-page application built with Vite, Node.js at build time only | One production runtime; sessions stay in FastAPI | PROPOSED (recommended) |
| Next.js with a Node.js server | Server rendering and a back end for the front end | PROPOSED (not recommended for now) |
| A shared component library with a design system | Consistent screens and accessible components | PROPOSED |
| One-click demo user: the Demo button signs the visitor in automatically as a temporary demo user with a chosen role (for example tutor or administrator), so the visitor sees what that role can do; no username or password is published, and the user exists only in the visitor's demo sandbox | Gives the feel of a demo login while keeping the separate demo (D15), and shows how roles differ | PROPOSED |
| Stream assistant answers to the browser | The answer feels faster | PROPOSED; grounding validation needs the full draft, so no answer text can be shown before it passes; only progress messages could stream |
