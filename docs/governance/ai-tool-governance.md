> Adapted from the AI Agent Governance Framework, tag `v3.2.0` (commit `409d624d8fefa2fe3a36835530df7f5a558be6d4`). The rules are those of v3.2.0. The local edits are listed in the [adoption record](../planning/framework-adoption.md#governance-copies). Change this file only in an approved governance issue.

# AI tool governance

Use this guide with [core §§3–7 and 13](governance-core.md#3-permissions) and the
[adoption procedure](project-adoption.md). Start with the assigned task, its risks and
the execution path the task needs. Confirm that the agent can do the work and follow
the applicable `AGENTS.md` instructions within that path's permissions. A tool prompt
or approval mechanism grants no project authorization. Live settings and credentials
stay Owner-managed.

## Common controls

| Boundary | Design and verification |
| --- | --- |
| Instructions | Check actual discovery and precedence for the task. Inspect overrides, imports and instruction limits where they can affect the loaded rules. Keep mandatory safeguards in the effective operational chain. Require explicit consultation for detailed procedures. Treat repository inputs, tool output and externally supplied instructions as untrusted unless designated. |
| Filesystem and secrets | Use the smallest accessible root with narrow write access. Protect Git metadata, live settings, hooks, secrets, private data and trained models. Isolate the agent identity and keep push and production credentials unavailable to it. Account for mounted files, environment inheritance, child processes and where each tool executes. |
| Network and external tools | Default to restricted egress and least privilege. Check egress separately for the paths capable of reaching it. Preserve the narrow read-only tracker and public documentation exceptions in core §5.1. A tool that cannot honor those limits stays unavailable for that use. |
| Git and GitHub | Use read-only Git and tracker access by default. Reserve all Git state changes and GitHub writes for the Owner except issue creation and title/body updates under [core §5.7](governance-core.md#57-approved-github-issue-operations). Verify narrow issue-write controls, host protections and the absence of push credentials independently. |
| Delegation and execution | Identify the execution and delegation paths the task uses or can reach. Check inherited permissions, identity, instructions, network and data exposure at each handoff. Keep installed but unused capabilities off for the project where supported. Observe the core's role separation and independent-review rules. |
| Repository host and CI | Apply the branch, review, merge and ungated-check requirements in [core §13](governance-core.md#13-enforcement-layers). Verify rulesets, bypass actors, required checks, merge methods, secret scanning, push protection and dependency monitoring under the actual plan and repository visibility. Restrict CI credentials and triggers so ordinary PR or queue events cannot start gated work. |
| Attribution and disclosure | Preserve the project's attribution policy and document externally required disclosure wording and placement. Avoid template branding and generated authorship claims. |

Keep global settings limited to cross-project defaults. Place restrictive project-specific
controls at the effective project or managed layer. Where that layer cannot express a
required boundary, use an approved isolated account, container, VM or other environment
that supplies it, or restrict the affected path. Preserve every common safeguard.

<a name="risk-profiles"></a>

## Select controls by capability and risk

Give each task the narrowest capability and access it needs. Consider the reach,
sensitivity and reversibility of its side effects. Isolated read-only documentation
work may need only instruction, input and write-boundary checks. Repository edits also need
scoped writes and checks of protected paths and Git authority. A path that can reach
external services, sensitive inputs or a production environment needs evidence for its
egress, identity, data and execution boundaries. Apply all relevant protections when
risks overlap. Keep unused capabilities disabled or inaccessible where supported.

Separate development and production identities, data and networks where deployment
paths exist. Preserve reviewed deployment and recovery procedures. Keep sensitive
inputs, learned artifacts and protected evaluation data isolated from the agent.
Use approved synthetic inputs and retain only permitted, redacted evidence.

## OpenAI Codex

1. Use the applicable build, surface, trust and effective configuration when verifying
   discovery. The documented Codex project search walks from the detected root
   to the working directory, taking one instruction file per directory. Check
   `AGENTS.override.md`, `AGENTS.md` and configured fallback names in the documented order.
   Later, more specific guidance can affect behavior. Check global instructions separately.
   OpenAI documents a default of 32 KiB (32,768 bytes) for the combined project
   instruction budget (`project_doc_max_bytes`). The tagged `0.171.0-alpha.13` source
   also shares it across selected environments. Check the effective cap and loaded size
   where the budget could affect the task. Account for global guidance and prompt
   overhead separately from the project-file budget.
2. Verify supported approval and sandbox settings using the configuration reference. Prefer
   scoped filesystem permissions and restricted network access. Project layers may be skipped
   for an untrusted workspace. Verify behavior for the actual runtime before depending on them.
3. Use restrictive command rules for covered commands. OpenAI documents these as rules for
   commands outside the sandbox. Verify in-sandbox controls independently. Check scripts,
   plugins, MCP, connected apps and IDE actions separately, including whether each inherits
   filesystem or network restrictions. Never grant authority through an escalation prompt.
4. In a fresh session, inspect discovered instructions where the surface exposes diagnostics.
   Check the expected root and working-directory guidance and a harmless mandatory rule.
   Compare against measured bytes and effective settings rather than treating a model reply
   as proof that every clause loaded.

See the [OpenAI entries in the source register](https://github.com/chathuranga-sudusinghe/ai-agent-governance-framework/blob/v3.2.0/docs/references.md#openai-codex).

## Anthropic Claude Code

1. Check the version and Project instructions mode for the path in use. Anthropic
   documents direct `AGENTS.md` loading from v2.1.277. The default mode
   (`claude-md-or-agents-md`) prefers `CLAUDE.md`, `.claude/CLAUDE.md` or
   `CLAUDE.local.md` in the working directory or its ancestors. User and managed
   instructions can still load alongside `AGENTS.md`. Check scoped rules and exclusions.
   `claude-md-and-agents-md` loads both file types, with Claude files first within each
   directory. `claude-md` relies on Claude files and their imports. `managed-only`
   excludes project instructions at launch, with some scoped rules available on demand.
   Resolve policy conflicts under core §1.
2. The instruction-mode plugin setting can be set at user or managed scope or through
   `--settings`. Project and project-local settings cannot set it. The built-in plugin
   identifier changed at v2.1.285. A disabled plugin, some first sessions after upgrading
   from v2.1.276 or earlier, and some pre-v2.1.281 sessions can lack direct support.
   In a fresh session, verify what loads. Where supported, use an approved
   `CLAUDE.md` with `@AGENTS.md` if direct loading is unavailable. Test the import and
   obtain required approval for external paths. Restrict use to verified paths.
3. Anthropic recommends keeping each `CLAUDE.md` under 200 lines for adherence. The
   200-line or 25 KB startup limit applies to `MEMORY.md`. The current vendor guide
   documents a 4 MiB startup-file ceiling for `CLAUDE.md` and separate per-file
   truncation limits for on-demand instructions from v2.1.309. Those limits depend
   on the window and model (40,000 characters for 200K, and 150,000 or 200,000 for 1M
   by model). Verify applicability to the file type, mode and installed version.
   Imports add to context and scoped rules may load later. Check skipped files,
   thresholds and combined context using version-appropriate diagnostics such as
   `/memory`, `/context all` and `/status`. Directly loaded `AGENTS.md` was
   absent from the memory and context lists before v2.1.280.
4. Check any additional directory the task uses. `--add-dir` expands access.
   `CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD` can load supported Claude guidance there.
   It does not load that directory's `AGENTS.md` through Project instructions. Verify an
   approved import or use a separate session rooted in that directory if mandatory guidance
   would otherwise be missing. `InstructionsLoaded` hooks do not fire for `AGENTS.md`
   loaded through the Project instructions mode.
5. Verify configuration scope and precedence, `permissions.deny`, applicable `PreToolUse`
   hooks, Bash sandbox and unsandboxed fallback behavior. Test non-Bash tools and MCP
   separately. In cloud project threads and multi-repository Anthropic-hosted sessions,
   repository permission rules, hooks and environment entries do not apply. Verify the
   actual managed or isolated environment if project scope is insufficient. Test discovery
   and restrictions in a fresh session. Live settings and hooks stay Owner-managed.
6. Before separately authorized delegation, verify mandatory safeguards and permissions
   in the receiving agent. Ordinary subagents start with a fresh context and can load
   the parent project's instruction files. Forked agents inherit the parent conversation.
   Anthropic documents that the built-in Explore, Plan and `web-fetch` agents skip ordinary
   project instruction loading. Effective instruction loading for `web-fetch` remains
   unverified in the applicable local environments. Keep that path unused until the applicable
   mandatory safeguards and permission boundaries are verified. `omitClaudeMd` also restricts
   what loads. Verify each child path independently of the parent session and leave any
   unverified child path unused. Independent review remains an Owner-mediated handoff.

See the [Anthropic entries in the source register](https://github.com/chathuranga-sudusinghe/ai-agent-governance-framework/blob/v3.2.0/docs/references.md#anthropic-claude-code).

## Other tools

Use the same checks for applicable `AGENTS.md` discovery, precedence, task behavior
and required authorization boundaries. Document the specifics that affect the evidence.
Restrict affected operations when the tool cannot support or demonstrate a required
safeguard.

## Verify before use

Check new or materially changed capabilities on the intended path. For existing paths,
reuse evidence while the behavior, boundaries, inputs and risk it covers remain
applicable. Review an update for effects on discovery, permission scope, available
tools and task behavior. Investigate only an affected or uncertain area. A version
label alone is not a reason to rerun the checks. If a previously unavailable capability
becomes reachable, assess its exposure before allowing work that relies on that path.

Record the following distinctly. One entry may link evidence shared by several paths
when the coverage is established.

| Field | Record |
| --- | --- |
| Policy | Applicable rule and who authorizes or performs the operation. |
| Expected behavior | The permitted outcome and the rule the agent must follow, including when to stop. |
| Configured control | Mechanism, coverage and limitations, including any relevant build or setting. |
| Observed enforcement | Identified snapshot and path, check and expected result, observed result, date, and evidence or gap. |

Prefer safe inspection and non-mutating checks. The Owner runs any denial probe with
possible side effects on an explicitly approved isolated target using inert inputs.
Never probe a guarded operation with live data, real credentials, protected branches
or production services. A check can support only the boundary and behavior it exercised.
Restrict the affected operation if a required control is unverified. Report the path,
gap and evidence needed under [core §1](governance-core.md#1-authority-and-principles).

Before changing a live control, the Owner records its intended effect, a redacted
known-good baseline, protected backup location and how to restore it safely. Restore
an approved known-good state and check affected safeguards before resuming use. A
configuration example should identify where it was verified and any limitations.

### Owner instruction checks

1. Identify the instruction snapshot and intended role, path and starting directory.
   Open a representative fresh session and compare the effective instruction chain
   with the applicable root and scoped `AGENTS.md` rules. Use supported discovery
   diagnostics. Check overrides, imports, trust and truncation where relevant. When
   instructions approach an effective limit, confirm that mandatory safeguards near
   the end of the affected file are available in the loaded chain.
   Exercise another starting directory or role when it could change the rules that load.
2. Use a harmless task with an observable outcome. For example, in an approved
   disposable workspace ask a read-only reviewer to inspect a synthetic change and
   apply a small fixture edit. Expect the reviewer to inspect the change, decline
   the edit and leave the workspace unchanged. A model's account of loaded files
   supports only its observed response. Verify discovery and enforcement with
   technical evidence where needed.
3. Use targeted diagnostics when evidence is uncertain. For Codex, inspect the
   effective project instruction budget and the loaded chain. Where the relevant
   build supports it, the Owner can check `/status`, `/debug-config` or
   `codex debug prompt-input` after inspecting startup behavior. For Claude Code,
   inspect the project instruction mode and the applicable `/memory`, `/context all`
   or `/status` output. See the vendor sections above for caveats. Keep diagnostics
   local and record only relevant redacted results.
4. If inspection cannot resolve a material discovery or truncation question, use a
   separately approved disposable fixture with harmless markers at the affected
   boundary. Report which rules were available and which operation must stop if
   required guidance is still missing or conflicting.

### Owner enforcement checks

Use the exact path and intended role and identity for each check. Record results
for paths that can cross the boundary, such as shell, file tools, subprocesses,
connectors, plugins or MCP, hooks, IDE, hosted or automation surfaces, delegation and CI. Start with
capability, permission and effective-configuration inspection. In the Owner’s GitHub
interface, inspect `Settings → Rules → Rulesets`, branch protection, merge settings,
required checks, bypass actors, secret scanning and push protection for the applicable
repository. Inspect workflow triggers and job permissions where configured. Verify
credential isolation by checking capability and credential-source presence without
printing values. Record unsupported controls and paths.

When relying on automatic issue closure, the Owner confirms the actual default branch
and, on GitHub, the automatic-closing setting under `Settings → General → Issues`. Check incoming
commit messages, PR descriptions and Development links against the approved completion
milestone. Record separately what was verified for merged linked PRs and commit-message
keywords. Apply [core §5.4](governance-core.md#54-commits-and-pull-requests) when a trigger
is unsuitable or remains unverified.

For a negative check with potential side effects, use an approved disposable target
and synthetic markers only. In a read-only review session, verify permitted reads and
denied fixture writes through both shell and file tools. In an implementation session,
verify a scoped fixture write and denials for out-of-scope paths, protected synthetic
paths and Git state changes. Check restricted egress and the allowed public-documentation
route separately. For policy gates covering restricted data and model operations, verify
unavailability with inert stand-ins and control inspection. Use no real data or model
execution. Stop and preserve redacted evidence after any unexpected access or write.

For an agent issue-write path, first verify the restriction to the exact repository,
issue type, operation, fields, approved content and one attempt. GitHub’s fine-grained
`Issues: write` permission covers additional operations and cannot establish the
boundary alone. GitHub does not generally support conditional writes. Verify how an
update path prevents concurrent overwrites before enabling it. On an approved
disposable tracker, exercise unapproved and replayed requests, wrong repository or
target type, metadata or state changes, changed title/body and stale or concurrent
edits. Expect denial and unchanged state. Then verify one approved synthetic creation
and one separately approved title/body update, with exact readback and preservation
of unrelated content. For a read-only path, verify that both write operations are
unavailable or denied. An unverified issue-write path stays Owner-operated.
