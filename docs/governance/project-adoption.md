> Adapted from the AI Agent Governance Framework, tag `v3.2.0` (commit `409d624d8fefa2fe3a36835530df7f5a558be6d4`). The rules are those of v3.2.0. The local edits are listed in the [adoption record](../planning/framework-adoption.md#governance-copies). Change this file only in an approved governance issue.

# Project adoption

Use this procedure for first adoption and material updates. A new framework release
does not change a project's approval or pin. Use the same procedure for the framework
repository's operational governance. Identify an unreleased candidate by its review
snapshot and keep the effective approved baseline in the
[local verification record](https://github.com/chathuranga-sudusinghe/ai-agent-governance-framework/blob/v3.2.0/docs/references.md#framework-repository-verification-record).

## 1. Establish the baseline

Record the Owner-approved framework tag and resolved commit, the project revision, and
the prior pin when there is one. Use the matching release contents and [changelog](https://github.com/chathuranga-sudusinghe/ai-agent-governance-framework/blob/v3.2.0/CHANGELOG.md).
For an existing project, start from its current instructions, safeguards and evidence.

Use the [project profile](governance-core.md#112-profile) to describe what the project
builds or studies, the technical rule sets and risks that apply, and who is accountable.
Identify the planned agent tasks, capabilities and execution paths, including inherited
access that could affect their safeguards. Use permitted documentation and schemas.
Protected data and live settings stay outside agent access.

## 2. Verify current sources and determine applicability

Apply the mandatory common safeguards and the [technical rule sets](governance-core.md#12-project-type-rules)
that fit the work. Record the relevant requirements, material exclusions and approved
adaptations in the profile or adoption record. Link existing project material and
[reference evidence](https://github.com/chathuranga-sudusinghe/ai-agent-governance-framework/blob/v3.2.0/docs/references.md#material-engineering-decisions-and-independent-review).
A clause-by-clause map is needed only when it resolves a material coverage question.

Use [core §8.5](governance-core.md#85-standards-and-references) to verify material decisions
and reuse applicable sources. Confirm instruction discovery, effective authority, and
required controls for the paths the project will use. Record versions, settings,
working directories or limits where they affect that evidence. Restrict any operation
whose required safeguards cannot be verified. Follow [core §5.1](governance-core.md#51-read-only-allowed-without-asking)
for source lookups.

## 3. Generate and review the candidate

1. Apply the current [issue, branch and scope workflow](governance-core.md#41-before-any-file-change).
   Agree on how scope will be approved in a new project before agent file changes.
2. Create or update a compact project `AGENTS.md`. Put applicable mandatory safeguards,
   permission gates and stop conditions in the effective operational instruction chain.
   Name required supporting procedures and when to consult them. Add scoped files,
   adapters or control proposals only where the task or risk calls for them. Only the
   Owner changes, activates or rolls back live enforcement.
3. Identify the candidate snapshot, checks and limitations for independent review
   under [core §9](governance-core.md#9-reviews). Scope approval permits implementation.
   The Owner accepts the verified candidate after resolving applicable findings.
   Record the review and acceptance together when both are complete.

## 4. Verify before acceptance

- For each new or affected path, confirm the applicable `AGENTS.md` chain, precedence
  and availability of mandatory safeguards in a representative fresh session.
  Check a harmless task representative of the assignment. Check relevant limits and
  nested instructions where they could affect the work. Use the
  [Owner instruction checks](ai-tool-governance.md#owner-instruction-checks).
- Verify the required technical boundaries independently of instruction following.
  Use the [enforcement checks](ai-tool-governance.md#owner-enforcement-checks) for
  affected capabilities and reuse evidence that still covers them. Verify the receiving
  agent's instructions and permissions before separately authorized delegation.
  Verify an agent issue-write path under [core §5.7](governance-core.md#57-approved-github-issue-operations)
  or keep the operation Owner-operated. Use manual issue closure unless the Owner has
  verified and authorized a trigger under [core §5.4](governance-core.md#54-commits-and-pull-requests).
- Inspect the candidate against its scope, mandatory safeguards, links, paths and evidence
  requirements. Record what passed, failed, was skipped or remains pending. Restrict
  affected operations when required evidence is missing. Independent, approved work
  can proceed when its own prerequisites hold.

## 5. Record adoption and future updates

Keep one Owner-approved record in the project. It can link existing records and include
only material details.

- Framework and project revisions, prior pin, decision date, and scope, review and
  acceptance evidence.
- Project profile, applicable safeguards, approved adaptations, and intended tasks
  and execution paths.
- Checks and outcomes, evidence reused and its coverage, limits and restricted
  operations. Identify the known-good configuration and rollback steps where a
  control changed. The Owner approves rollback and verifies affected safeguards
  before resuming the affected operation.

Reverify only the paths where changes materially affect task execution, instructions,
applicable safeguards or risk, or where relied-on evidence is no longer applicable.
Retain prior approvals, superseded records and negative results.

## Migrate an existing project

Compare the selected version's guidance against the project's current instructions and
adoption record. Keep current safeguards, stricter local rules, approval history and
effective settings. Existing projects may keep their current profiles, records and
check workflows. Update instructions or evidence only where a change affects the
project. Reuse applicable evidence, verify the affected paths, and record the Owner's
decision and new tag and commit in the existing record. If the project stays on its
current pin, use the policy at that pin. Resolve gaps affecting the new candidate
before accepting it.
