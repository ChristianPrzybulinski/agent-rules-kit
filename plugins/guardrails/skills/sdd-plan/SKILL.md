---
name: sdd-plan
description: "SDD step 4 — plan a FEAT and its decisions. Use when the request and observable rules are refined. Not for task rows (skill sdd-tasks)."
argument-hint: "FEAT-nnn | <request, feat-only> [technical constraints]"
triggers:
  - user
disable-model-invocation: true
allowed-tools: [Read, Glob, Grep, Edit, Bash, exec]
---

# SDD 4 — Plan

Write the criteria, the technical decisions and the Plan into the FEAT that already holds the problem, the scope and the approved rules, and move it to `planned`. Resolve the project profile first (`../session/references/project-profile.md`): `spec_root` and `sdd`; dispatch by flow before anything else. Process: `../sdd-constitution/references/sdd-process.md`; what a FEAT holds: `../sdd-constitution/references/single-document.md`. Template: `../../templates/spec-feature.md`. Sections, limits, passes and decision folding: `../sdd-constitution/references/sdd-parameters.md`.

With `sdd.flow: feat-only` (the `tooling` preset) this step starts from the request: under `sdd.record_when: big-change` a change gets a FEAT only when it is big by the project's own threshold (its contributing guide), and any other change exits this recording step with only its changelog line and the PR body's why; implementation proof, review and approvals still apply. `record_when: always` records every change. The FEAT comes from `../../templates/spec-feature-lite.md` with the next `<sdd.id_prefix.feature>-nnn` id; Problem and evidence holds the request, the acceptance criteria hold the rules with their `Proof` commands, and `issue` names its one item. § 1, § 2 and the rule bullets of § 3 do not apply, `sdd-tasks` writes no rows (`task_table: false`), and the status follows the FEAT's PR (`TRACE sync-status`); a dropped FEAT becomes `cancelled` with the reason in History.

## 1. Confirm readiness

- Require a FEAT with `status: proposed` (or an open version block) whose Problem and Scope are written and whose rules are `approved`, on the main branch or in this branch. Anything else goes back to `sdd-specify` or `sdd-clarify`.
- A routed fix (`sdd-intake` § 4) on a delivered FEAT or on code no FEAT owns is the exception: its finding (the violated rule and the evidence) stands in for the request. The next version block, or the new FEAT, names in Scope the rules it restores; for a defect no rule states it carries the finding and a criterion that the failed check proves (`Proves`: `—`). A FEAT without `## Versions` first gains the section, its delivered rows in a first block with `Status: delivered` and a `Scope:` line naming every rule it lists.
- Read the actual modules and files plus the repository rules; do not infer structure from the desired design.

## 2. Size the delivery

- One FEAT is one use case, one actor and one goal, for the project's life. A later delivery of it is its next `## Versions` block (`### <version>` by `release.versioning`: `0.3.0`, or `M5`), never a second FEAT, and never a bucket that collects unrelated work. Platform work (tooling, CI, process) gets its own FEAT.
- Estimate the rows (one per verifiable outcome, `sdd-tasks` § 2). Above `max_feat_tasks`, first cut each homogeneous set as `sdd-tasks` § 2 says; then split into FEATs ordered by `depends_on` only at an independent module or a real breaking dependency, else move the work to the next version block. `check_spec.py` fails an open version block above the limit and warns on a FEAT without `## Versions`.
- Passes (`sdd.passes: [greybox, polish]`; `[]`, the default, plans one pass): a new mechanic, never content alone, is planned as two version blocks, `### <version> greybox` then `### <version> polish`. The greybox block delivers the rules, Design, Contract and the Data tunables with placeholder art; it owns no Plan § Assets row and no feel value (a tunable's final value). The polish block owns § Assets and the feel values inside each tunable's range, amends no rule, and is written only after the owner's playtest line (`../sdd-review/references/playtest.md`). A rule change goes to `sdd-clarify`; a broken split is `sdd-check` C16.

## 3. Complete the FEAT

- `requirements` lists every rule the FEAT implements, its own and the ones it shares, and each record's `features` lists the FEAT back. With `## Versions`, the open block holds `Status: proposed`, its `Scope:` line (the rules it adds or changes), its Plan delta, its task rows and its Closure.
- Acceptance criteria are technical (contract, unit, integration, e2e); each cites in `Proves` the rule ids it proves, and every rule in Scope is proved by at least one criterion. The rules' examples and counterexamples are the functional criteria; do not restate them.

## 4. Write the Plan sections

`## Plan` holds one `### <section>` per name in `plan_sections`, in this order: Design, Contract, Data, UI, Assets, Flag, Tests, Observability, Risks, Dependencies (`Risks` and `Tests` always; `Assets` only when listed). Each holds its content or one line `— <why it does not apply>`. What each section holds: `references/plan-sections.md`. The standards each section applies:

| Section | Reference |
|---|---|
| Design | `references/architecture.md` (blocks: `references/pattern-catalog.md`); a trust boundary `references/security-design.md`; a service `references/twelve-factor.md`; a Godot client `references/godot/README.md` |
| Contract | `references/contract.md` |
| Data | `references/data.md` (versions `references/postgres-18.md`, `references/redis-7.md`) |
| Assets | `references/plan-sections.md` § Assets rows; the import: skill `sdd-implement`, reference `assets.md` |
| Tests | skill `sdd-implement`, references `tdd.md` and `test-gates.md` |

- The Plan is the design: every choice the rows need is made here, so a task cell points to `Plan § <section>` and never restates it.
- Design names real rooted files, the `spec.md` § Architecture areas each change lands in, and what holds each state a scenario names; a state the Plan adds or drops goes back to `sdd-clarify`.
- Data maps each tunable value of the rules (`Tunable` not `fixed`) to where the code reads it from, never a literal (`sdd-check` C14).
- Assets: one row per asset the delivery needs, each with its source, its license and the rule or mock it serves, so the art is made or bought before the cut.
- Contract: every changed message, endpoint, schema or table another FEAT reads passes the four checks of `references/contract.md`. A contract several features share is stated once, in the schema or code that defines it and the FEAT that owns it; the others link it.

## 5. Record decisions

A choice that matters to this FEAT is one `[DECISION]` line in `## Decisions`: the choice over the alternative refused, why, who approved it and when, and what reopens it. Reuse elsewhere does not make it an ADR. Only an architecture choice that binds several features gets a file in `decisions/` (`../../templates/spec-decision.md`, `DEC-nnn` or the `decision_kinds` prefix), `proposed` until its owner approves.

A product choice returns to `sdd-clarify`. Several open choices form a tree, as in `sdd-clarify` § 2: settle from its frontier, one choice per question when it needs the owner, never one whose answer hinges on another still open. For an unanswered owner question, follow `../sdd-clarify/references/owner-decisions.md`. Do not hide a kit-rule exception in prose: record a blocker or an explicit decision.

Fold settled decisions (the profile's `decision_folding.marker`, default `→ folded into`): a `[DECISION]` line settled in `## Open questions` is not edited or deleted, except a `pending owner` line, rewritten when the owner answers. The next spec PR that touches the FEAT writes the decision where it belongs (a Scope bullet, a criterion, a rule through `sdd-clarify`, or `## Decisions`) and appends the marker and the target: `→ folded into CA-3`. Open questions lists the unfolded lines first.

## 6. Check restraint and consistency

Add no queue, cache, service or layer without demonstrated need. Ensure every criterion has a planned proof in Tests. Run `sdd-check FEAT-nnn` (full scope), pasting `CHECK_SPEC`, `TRACE similar`, with `## Versions` `TRACE versions`, `base=`/`base-diff=` and `since=`/`since-diff=` (`../sdd-check/references/pre-existing.md`); at most one full run per scope and change, and C8's task half waits for `sdd-tasks`. With no critical or high finding, set `status: planned` (and the open block's `Status: planned`) and update History. From then on the block's Scope is frozen: a new or amended rule goes to the next block (`sdd-check` C17).

Done when: the FEAT is one delivery within `max_feat_tasks`, proves every rule in Scope by a criterion, holds every `plan_sections` section (content or `— <why>`) naming real files, passes the contract checks, keeps its choices in Decisions and only cross-feature architecture in ADRs, and the full check is unblocked.
