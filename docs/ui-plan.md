# UI plan

This is the working plan for the Vora AIP user interface: a web front end written in TypeScript and built with Node.js tooling. TypeScript is used from the first screen, and FastAPI provides only the JSON API. Only the project setup is built; everything else is Target design / Future work, in the terms of [core §8.1](governance/governance-core.md#81-status-terms).

New ideas go into the [ideas log](#ideas-log) as PROPOSED and become ACCEPTED only when approved. The product-level decisions are D14, D15 and D39 in the [project plan](project-plan.md#decisions).

## Contents

- [Goal and scope](#goal-and-scope)
- [Today](#today)
- [Proposed architecture](#proposed-architecture)
- [Tooling](#tooling)
- [Theme and logo](#theme-and-logo)
- [Demo mode](#demo-mode)
- [Security](#security)
- [Accessibility](#accessibility)
- [Testing](#testing)
- [Build order](#build-order)
- [Open questions](#open-questions)
- [Ideas log](#ideas-log)

## Goal and scope

A front end that staff use for records work, the assistant and the approval queue: TypeScript for type safety, a maintained component framework, a committed lock file, automated tests and accessibility checks.

In scope: sign-in, the records pages, module and presentation pages, staff accounts and access, dashboard, exports, the assistant conversation, the approval queue and the escalation review queue ([RAG plan](rag-plan.md#evidence-check-and-escalation)).

The steps behind each screen are in the [workflows](workflows.md), and the API routes and error codes it uses are in the [system design](system-design.md#api-routes).

Out of scope: the business rules, authorization and data access. They stay in the Python back end, so the browser never decides what a person may see or change.

## Today

The TypeScript project in `frontend/` shows one plain page with the product name. It calls no API, loads nothing from another site and has one component test. Its checks pass locally and in the [CI workflow](../.github/workflows/ci.yml). No screen of the product exists. The set-up steps are in the [README](../README.md#set-up-the-front-end).

## Proposed architecture

ACCEPTED (D39): a single-page application in TypeScript, using React, built with Vite, with Node.js used only to build and test it. PROPOSED: the rest of this section, including how the built files are served. Production would serve them as static files, so there is no second server runtime to patch and scale.

```mermaid
flowchart LR
    B["Staff browser"] -->|"HTTPS, same origin"| W["Web service"]
    W --> S["Built front end<br/>static files"]
    W --> A["FastAPI JSON API<br/>/api/v1/..."]
    A --> D[("PostgreSQL")]
    N["Node.js<br/>build and test only"] -.->|"vite build"| S
```

- **Same origin.** The front end and the API are served from one origin, so one server-side session cookie covers both: `HttpOnly`, `Secure` and `SameSite`, with no token held in browser storage.
- **API first.** FastAPI exposes a JSON API for every screen and renders no pages. The one exception to JSON is an export, which returns a CSV file. Its OpenAPI schema generates the TypeScript types the front end uses, so a change to the API that breaks the front end fails the type check.
- **Server keeps control.** Every API call checks the session, role and scope again. Hiding a button in the browser is a convenience, never a control.
- **Charts** are drawn in the browser from API data with an accessible chart library or plain SVG components.

Alternative considered: Next.js with its own Node.js server, which can render pages on the server. It would add a second runtime in production and a second place where sessions are handled, and it gives little benefit to a signed-in staff tool that does not need search-engine indexing. It stays in the [ideas log](#ideas-log).

## Tooling

The first six rows are set up (D39, ACCEPTED 2026-12-18), and so is the last one. The others are PROPOSED and added later, and each new package needs approval under the Tier 2 rule in `AGENTS.md`. The exact versions are in `frontend/package-lock.json`, and each package's version, license and reason is in the [references](references.md#front-end-packages-of-the-project).

| Purpose | Tool |
|---|---|
| Language | TypeScript 6.0 with `strict` mode and further strict options on |
| Runtime for build and tests | Node.js 26 LTS, from 26.15.1, in `.nvmrc`; `devEngines` makes npm refuse an older release or another major version. `engines` states the same range, and `engine-strict` makes npm refuse a dependency that does not support the Node.js release in use. Earlier 26 releases have a critical vulnerability ([reference](references.md#nodejs-cve-2026-143945)) |
| Package manager and lock file | npm 11 with a committed `package-lock.json`; installs use `npm ci`, the same rule as `uv.lock` (D11, Vora's internal rule M-11). `ignore-scripts=true` in `.npmrc` stops package install scripts |
| Framework and build | React 19 and Vite 8 |
| Lint and format | ESLint 10 with `typescript-eslint` (strict rules) and the React hooks rules; Prettier with its default style |
| Unit and component tests | Vitest 5, Testing Library and jsdom |
| API types | Generated from the FastAPI OpenAPI schema |
| End-to-end tests | Playwright, against a local stack with invented data only. Vora's internal standard recommends a separate `e2e/` folder for them (R-15) |
| Accessibility checks | axe, run in the component and end-to-end tests |
| Dependency scan and updates | `npm audit` in CI, which fails on a high or critical vulnerability. Dependabot alerts are on, and Dependabot is set to propose version updates once a month, with patch updates only for TypeScript |

Options not taken:

- **pnpm** instead of npm: faster and stricter about undeclared packages, but it is one more tool to install and pin. npm comes with Node.js and its lock file is enough for one project.
- **TypeScript 7**, the new native compiler: `typescript-eslint` 8.76 accepts only TypeScript below 6.1, and support is planned only for TypeScript 7.1 or later. TypeScript 6.0 is reported to receive only security and serious fixes, so this is reviewed when `typescript-eslint` supports TypeScript 7, and before `v1.0.0`.
- **Node.js 24**: also a long-term support release, but in maintenance since October 2026, with support ending in April 2028. Node.js 26 is the active release, supported until April 2029.
- **Jest** instead of Vitest: it would need its own TypeScript and module set-up. Vitest uses the Vite configuration.
- **`eslint-plugin-react`**: reported not to support ESLint 10 yet, and TypeScript and the hooks rules already cover the main problems.
- **The `recommended` set of the React hooks plugin**: from version 7 it also turns on the React Compiler rules. Only the two hooks rules are on until the compiler is considered.
- **`@types/node`, `globals` and `@testing-library/jest-dom`**: not needed yet, so they are left out.

The only runtime dependencies are `react`, `react-dom` and `scheduler`. Every other package is used to build, check and test. Vite also adds a small piece of its own code to the built page, to load modules.

## Theme and logo

Vora AIP uses the shared Vora look (decision D38): the Vora V logo, a teal accent, the Inter typeface, rounded cards, and light, dark and system themes. The colours come from the front end of another Vora product ([reference](references.md#vora-office-intelligence-automation-front-end)). The details below are PROPOSED.

| Use | Light | Dark |
|---|---|---|
| Page background | `#fbfbf9` | `#0c0d0f` |
| Second background | `#f3f3f0` | `#101214` |
| Card | `#ffffff` | `#141619` |
| Raised card | `#f3f3f0` | `#1c1f23` |
| Main text | `#0b0c0e` | `#f4f5f7` |
| Second text | `#2b2e33` | `#c2c6cd` |
| Quiet text | `#5a6069` | `#9ba1aa` |
| Accent: buttons, links and focus ring | `#0b7a96` | `#4ccbea` |
| Accent on hover, and links on the second background and raised cards | `#09667d` | `#79dbf1` |
| Text on the accent | `#ffffff` | `#0c0d0f` |
| Field and control border | `#858b93` | `#6b727c` |
| Decorative line | `#dededb` | `#2c3036` |
| Success text | `#16794e` | `#5ee1a2` |
| Caution text on its background | `#72550a` on `#fff7dd` | `#f5d680` on `#292315` |
| Error text on its background | `#8d2639` on `#fff0f2` | `#ffbdc8` on `#2a171d` |

**Contrast.** WCAG 2.2 AA asks for at least 4.5:1 for normal text and 3:1 for the parts of a control ([reference](references.md#wcag-22-contrast)). The lowest calculated ratio of each colour, on every background where it is allowed, rounded down:

| Colour | Light | Dark | Needed |
|---|---|---|---|
| Main text | 17.60 | 15.16 | 4.5 |
| Second text | 12.25 | 9.65 | 4.5 |
| Quiet text | 5.70 | 6.35 | 4.5 |
| Accent as text | 4.78, on the page and plain cards only | 8.69 | 4.5 |
| Accent on hover, as text | 5.88 | 10.40 | 4.5 |
| Text on the accent | 4.95 | 10.21 | 4.5 |
| Text on the hover accent | 6.54 | 12.23 | 4.5 |
| Success text | 4.86 | 10.05 | 4.5 |
| Caution text | 6.49 | 11.00 | 4.5 |
| Error text | 7.69 | 10.78 | 4.5 |
| Field and control border | 3.09 | 3.40 | 3 |

- In the light theme, the accent on `#f3f3f0` reaches only 4.45:1. Links and other accent text on the second background and on raised cards use the hover colour.
- The focus ring has the accent colour, so a gap in the background colour separates it from a button of the same colour.
- The decorative line is below 3:1, so it never marks the edge of a field or a control.
- Colour is never the only sign of a state. A word or an icon goes with it.
- These are calculations from the colour values. The finished screens are checked as well ([Accessibility](#accessibility)).

**Logo.** The logo is used as supplied: it is not redrawn, recoloured or stretched. Its bright cyan is for the logo only, never for text or controls. In the dark theme the navy part needs a light outline or a light plate, checked by eye on the finished screen. The name "Vora AIP" is written beside it as text, so the image itself has an empty text alternative there.

**Theme choice.** The first visit follows the device setting. A choice of Light, Dark or System is kept in the browser's local storage, which holds nothing else. The theme is set before the first screen is drawn. For the demo, this storage is part of the cookie and storage check in the [public demo](project-plan.md#public-demo) design.

**Typeface.** Inter is served from the platform itself, with its licence file, so no page loads a font from another site ([reference](references.md#inter-typeface)). If it is missing, the device's own sans-serif font is used.

## Demo mode

The public demo (decision D15, [project plan](project-plan.md#public-demo)) shapes the front end:

- The sign-in page shows the institution's name and has two fields: user name and password (D36). It has no institution field, no list of institutions and no choice of department.
- It also has a **Demo** button next to the sign-in form. It starts an anonymous demo session after the bot check.
- Every demo screen shows a banner: "Demo: Vora University is simulated and its data is invented", with a link to sign in.
- The demo uses the same screens as the full system, in demo mode, so a visitor sees the real product rather than a mock-up. Screens that need a real account, such as staff management, are hidden, and their API routes refuse demo sessions.
- A short guided tour with example questions helps a visitor see the assistant, citations and a refusal within a few minutes, and, after Phase 7, an approval.
- When the demo's limits or budget are reached, the assistant says so and shows stored example answers.

## Security

- Sessions stay server-side; the browser never stores a session token or API key in `localStorage` or `sessionStorage`.
- Every `POST` and `PATCH` sends the CSRF token in a header, and the API rejects requests without it. The three routes used before a session exists check the request's origin instead ([API rules](system-design.md#api-rules)).
- A strict Content Security Policy with no inline scripts, which the static build makes possible.
- Text from records, documents and the model is rendered as text. Assistant answers are shown through a restricted, sanitized renderer and never inserted as raw HTML (OWASP Top 10 for LLM Applications, improper output handling).
- The assistant says it is an AI system before the first question, and every answer is labelled as AI-generated; a reply from a human reviewer is labelled as coming from that person (BR14, EU AI Act Article 50(1) and 50(5)).
- The approval screen shows the exact before-and-after change from the server's frozen proposal, not a copy rebuilt in the browser.
- The front end is held to the same OWASP ASVS Level 2 target as the rest of the web application.

### Design checks before the first screen

Each of these is decided and checked before the first signed-in screen is built:

- **CSRF token.** Issued with the session, rotated at sign-in, read by the front end from `GET /auth/session` and sent in a header on every `POST` and `PATCH`.
- **Cookies.** The `Secure` flag is on in every deployed environment.
- **API schema.** The OpenAPI schema is generated at build time to produce the TypeScript types. It is not served in production.
- **Caching.** Responses for signed-in and demo sessions, and from the sign-in and password set-up routes, carry `Cache-Control: no-store`, so no shared cache keeps them.
- **Citation links.** The server turns a citation anchor into a link and allows only approved destinations; the browser never follows a link taken from model output.

## Accessibility

Target: WCAG 2.2 Level AA for full pages and complete processes, checked before every release of any interface, including the demo and the bot check. An accessibility statement states the conformance level, any exceptions and the plan to fix them (BR20). For EU public-sector institutions, conformance evidence follows EN 301 549. Keyboard use for every action, visible focus, labelled form fields, enough colour contrast, and charts with a text or table alternative. After a page change inside the single-page application, focus moves to the main heading and the new page title is announced. Changes in the assistant's state (working, answer ready, escalated, declined) are announced through a live region. Automated checks find only part of the problems, so key flows are also checked by hand with a keyboard and a screen reader.

## Testing

Vora's internal Engineering and Cloud Standard has no rule for Node.js, npm or TypeScript. Its front-end defaults cover static hosting on AWS (R-01), component tests next to the code they test (R-14), which this project follows, and a separate folder for end-to-end tests (R-15).

The front-end checks run on pull requests to `dev` and `main`, and on pushes to them, with no database: type check, lint, format check, unit and component tests, and the production build. They need no network; only the package install before them does. The dependency scan is a separate CI job that contacts public vulnerability services. The planned end-to-end tests need the full local stack with a loaded database, so they will follow the same rule as the database checks: started by hand (D9).

## Build order

PROPOSED.

1. Set up the TypeScript project, its tooling and its CI checks (Phase 1, done).
2. Build the JSON API for sign-in and records, with tests (Phase 2).
3. Build the theme, then the sign-in, records, module, staff access, dashboard and export screens (Phase 3).
4. Build the assistant screens (Phase 5), the escalation queue (Phase 6) and the approval queue (Phase 7), each with the API it uses.

## Open questions

| Question | Needed before |
|---|---|
| Whether AWS hosting keeps the front end and the API on one origin; how the generated types are backed by runtime contract checks | Phase 4 design (see the [first assistant release checklist](project-plan.md#first-assistant-release-checklist)) |
| Light outline or light plate behind the logo in the dark theme | The first screen |
| Which chart library, if any | Building the dashboard |
| Whether the guided tour is built in or a separate page | Building the demo |
| Where the static files are served from in AWS: the web service, or a CDN such as CloudFront | Phase 4 design |

## Ideas log

| Idea | Why it might help | Status |
|---|---|---|
| React single-page application built with Vite, Node.js at build time only | One production runtime; sessions stay in FastAPI | Set up in Phase 1; decision D39 |
| Next.js with a Node.js server | Server rendering and a back end for the front end | PROPOSED (not recommended for now) |
| A shared component library with a design system | Consistent screens and accessible components | PROPOSED |
| One-click demo user: the Demo button signs the visitor in automatically as a temporary demo user with a chosen role (for example tutor or administrator), so the visitor sees what that role can do; no username or password is published, and the user exists only in the visitor's demo sandbox | Gives the feel of a demo login while keeping the separate demo (D15), and shows how roles differ | PROPOSED |
| Stream assistant answers to the browser | The answer feels faster | PROPOSED; grounding validation needs the full draft, so no answer text can be shown before it passes; only progress messages could stream |
