---
id: FEAT-000
title: "[One actor and goal]"
status: proposed
issue: ""
requirements: []
depends_on: []
created: "YYYY-MM-DD"
updated: "YYYY-MM-DD"
---
<!-- Canonical FEAT for sdd.documents: single, independent of sdd.flow. Replace FEAT with sdd.id_prefix.feature.
     Core: Problem, Scope, Rules and scenarios, Acceptance criteria, Decisions, Evidence and History.
     Optional: add only useful Plan subsections, Tasks/Versions (full orchestration), Debt and shared-artifact links.
     Keep current rules maintained; delivered work and approval evidence remain dated history.
     Preserve independent IDs with ID-only headings and spec-record metadata (record: requirement|decision|...).
     Syntax/migration: skills/sdd-constitution/references/embedded-records.md. Do not concatenate legacy templates.
     The feat-only flow may add pr: <qualified PR>; full flow uses the canonical issue and task evidence.
     FEAT state is derived by the configured flow; embedded approval/retirement state never inherits it. -->

# FEAT-000 — [Title]

## Problem

[FACT] [Who needs what, the observed problem and its source. Quote the request only where its wording matters.]

## Scope

- [DECISION] Use case: [actor] [goal].
- [DECISION] [What this delivery changes; rooted files when execution is ready.]
- Out of scope: [what is excluded, why and where it belongs].

## Rules and scenarios

<!-- Observable behavior in product language: one canonical rule, concrete values/units, happy path,
     counterexamples and boundaries. For shared rules, link their owning FEAT section; do not copy them.
     Keep stable REQ IDs as embedded records when traceability requires them; list them in requirements above.
     New rules need no REQ file. Migrated records keep their schemas and historical approval provenance. -->

### [Stable rule heading]

[DECISION] [Observable rule and its conditions.]

- Example: [initial state → action → visible result].
- Counterexample: [invalid state, missing knowledge, refusal or failure → expected result].

## Acceptance criteria

<!-- Proof verifies a rule/scenario above; do not repeat its full policy text. With embedded REQs under full flow,
     use the full template's Test type / Proves columns too. Each active rule must have a proof. -->

| ID | Given | When | Then | Proof |
|---|---|---|---|---|
| CA-1 | [state] | [action] | [observable result; rule link] | [command or named manual check] |

## Decisions

<!-- Local product and technical choices live here, including ones reused elsewhere. Only project-wide
     architecture commitments become separate ADRs in decisions/. Preserve reasons, rejected alternatives,
     approval source/date, corrections, consequences and revisit triggers. Open choices stay marked. -->

- [DECISION] [Choice] over [alternative], because [reason]. Approved by [source/date]; revisit when [condition].

## Plan

<!-- Add design/contract/data/UI/asset sections only when needed. In full flow, retain configured plan_sections,
     Versions/Tasks and their gates from spec-feature.md; rows refer to Plan sections instead of restating them. -->

### Tests

[Proofs for the rules, including failure cases, and where the assertions live.]

### Risks

[Known risks, uncertainties and the evidence that would resolve them.]

## Evidence

[Commands, environment/commit and observed results; source links and unresolved limitations. In full flow,
closure uses the required Closure heading/record and keeps per-row proof evidence.]

## History

- YYYY-MM-DD [action, reason and source; preserve prior decisions and delivery evidence].
