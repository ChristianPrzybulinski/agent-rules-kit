---
description: Canonical FEAT workflow, local decisions, shared architecture and optional artifacts when sdd.documents is single.
kind: detail
---

# Single-document features

Resolve `sdd.documents` before the artifact-per-file instructions. `single` uses `../../../templates/spec-feature-single.md`; `split` keeps the existing templates and workflow. `documents` controls storage; `flow` controls execution. Fresh init writes `single` with `feat-only`, no NEEDs or journeys; an existing project changes only by an explicit migration. A `full` project may use `single` and retain task tables, versions, row proofs and closure gates. Embedded records and migration: `embedded-records.md`.

## Canonical content

One FEAT owns one actor and goal across deliveries. Write an integrated specification: problem and scope; current observable rules with examples and counterexamples; local decisions with reasons, alternatives and provenance; a plan/tasks when execution needs them; evidence and history. Keep functional rules in product language and technical design in Plan. A section carries each fact once; links replace repeated text. Do not paste every old template into the FEAT or add empty process sections for ceremony.

Current behavior, scenarios and local decisions remain maintained after delivery. Delivered plans, task proofs, approvals and release evidence are dated history; a later delivery does not rewrite them. Record each changed rule's reason and previous meaning. Keep unanswered questions and hypotheses visibly unresolved. An approval belongs to the exact choice or rule it approved: FEAT delivery never approves an embedded requirement or decision automatically.

## Routes by skill

| Route | Single-document procedure |
|---|---|
| Constitution | Keep `spec.md` as the project overview, glossary and architecture map. Create `features/`; create `decisions/` only for the first macro decision and other optional folders only for a demonstrated shared purpose. Keep project setup, profile validation and review criteria. Do not migrate an existing corpus during initialization. |
| Intake | Capture the request, date, source and evidence in the owning FEAT or its issue; no mandatory NEED. Reuse the existing actor/goal before creating a FEAT. A tiny fix under `record_when: big-change` may remain in its PR with a link to its owning rule. An explicitly retained NEED remains supported, not a second copy of the problem. |
| Specify | Apply type, priority, pillar and scope reasoning in the FEAT Problem/Scope; preserve the original request as provenance, not a compulsory Triage/Refinement form. A refused or deferred request records why in its issue or History. Facts are investigated before asking the owner. |
| Clarify | Write observable rules and scenarios in the FEAT. Give each rule a stable heading; use embedded REQs when traceability requires IDs, preserving one rule per REQ and its independent status. Reuse shared rules by linking their canonical section. Ask unresolved product choices with concrete alternatives; record answers and approval provenance locally. Run functional checks on these sections without requiring NEED state. |
| Plan | Require settled scope and approved rules, then write the same FEAT's Plan; do not create a second delivery document. Apply the design/contract/test standards of `sdd-plan` §§ 4–6. With `full`, retain configured Plan sections, version scopes and task limits. With `feat-only`, use only the useful plan sections, always Tests and Risks. Run the full spec check before planned; preserve status derivation. |
| Check | Read the FEAT's Problem as the request, its rules as requirements and its local choices as decisions. Apply the same contradiction, coverage, glossary, register, provenance, dependency and proof checks. C1/C8 map rule → scenario → proof, including embedded REQs; C7 accepts local rationale/alternatives and requires an ADR only for macro architecture. Apply journey/ENB/version/row checks only when those structures exist; do not demand them because a folder could exist. |
| Tasks | With `task_table: false`, the FEAT's one issue/PR is the item. Otherwise use `sdd-tasks` sizing, dependencies, Files, Proof and row checks in this FEAT and reuse its canonical issue. No new NEED is required for a fix: cite the finding and violated rule. Legacy TASK/issue sources remain authoritative until explicitly migrated; `tracker: none` keeps its existing TASK mode. |
| Implement | Run the existing test/review cycle against the FEAT's rules, scenarios and plan. With no task table, the FEAT Scope and acceptance proofs supply the row's Files and Proof. Record a new local choice in Decisions, local debt in Debt, evidence in History/Closure. Update ENB contracts only where they exist and are touched. |
| Review | For `feat-only`, review of the one PR closes the delivery and `TRACE sync-status` derives its state. For `full`, keep `sdd-review` closure and proof gates; inspect embedded rules like standalone REQs. An accepted gap follows the Debt rule below. Missing proofs remain unverified, regardless of layout. |
| Release | Keep the configured acceptance, rollback and release gates. Route feedback to the existing FEAT (new delivery/version when needed), or one new FEAT for a new actor/goal; no automatic child NEED. Flag expiry is local debt unless it spans features. |
| Spike | Keep the non-merging prototype lane. Its report stays in the issue/collaboration folder; the owning FEAT links the evidence and records a local choice. Only a macro architecture choice becomes an ADR; an investigation does not itself create another specification. |

For `feat-only` with no task table, implement the whole FEAT: Scope and acceptance proofs replace row selection. Do not invent `Tn`, `## Task rows` or call `mark-done`. The PR uses `Closes <issue>` (or sets the FEAT `pr` explicitly before `sync-status`); these rules replace the row-only Deliver/PR instructions. Independent PR review and merge close that delivery; `sync-status` derives its status. Do not send it to a second `sdd-review` closure. Full orchestration retains row evidence and acceptance closure.


## Decisions, enablers and debt

- Local decisions belong in the FEAT even when another feature references them. Record the choice, why, meaningful alternatives, consequences, approval source/date and what would reopen it. A reused rule needs one canonical heading and links; reuse alone is not an ADR criterion.
- A separate ADR is for a project-wide architecture commitment: boundaries, platform/runtime, security model or contract policy across components. Use `decisions/` and existing `decision_kinds`/prefixes; do not rename all existing decisions. Preserve rejected options and approval corrections. A product policy stays in its owning spec, not an ADR merely to give it an ID.
- An ENB exists only for shared component ownership, dependencies and provided/required contracts. Its aggregate/quality rows reference the owning rules rather than restating feature policy. A capability implemented for one feature alone needs no ENB. Keep existing ENB links and contract validation until explicitly migrated.
- Debt local to a FEAT lives in its Debt section: reason, concrete cost, owner, trigger, repayment proof and state. Cross-feature debt gets one shared issue referenced by each affected FEAT (without a tracker, one shared debt record). Retain existing DEBT IDs and links until migrated. Accepting debt records who accepted it and why; no automatic ADR for a local shortcut.
- Journeys and processes are optional, separate only for a genuinely cross-feature flow whose ordering/states add value. A local flow is the FEAT's scenarios; do not generate a PROC just because it has branches. Preserve any already referenced flow until its references and proofs migrate.

## Verification

Run `CHECK_SPEC` and the project's enabled trace/row checks, preserving required acceptance and independent review. Validate embedded records with their own schemas and cross-links, not merely Markdown syntax. Check each active rule's positive and negative scenario and proof; compare semantics and provenance before removing a source (`embedded-records.md`). A passing parser cannot prove semantic equivalence.
