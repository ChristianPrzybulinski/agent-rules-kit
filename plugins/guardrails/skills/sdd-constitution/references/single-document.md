---
description: What one FEAT document holds, what gets a file of its own, and how the records of an older spec are kept until they move.
kind: detail
---

# One document per feature

A FEAT is one use case, one actor and one goal, for the project's life. Everything about it is in `docs/spec/features/FEAT-nnn.md`: a session reads that file and the architecture decisions it cites, nothing else. Templates: `../../../templates/spec-feature.md`; `../../../templates/spec-feature-lite.md` under `sdd.flow: feat-only`.

## What the FEAT holds

| Section | Holds | Written by |
|---|---|---|
| Problem | the request, quoted where its wording matters, with its source and date; the outcome; the Situations | `sdd-specify` |
| Scope | the use case, what changes, what is out and where it goes, constraints | `sdd-specify` |
| Rules and scenarios | one embedded record per functional or non-functional requirement (`embedded-records.md`), each with examples and counterexamples; a flow of several steps is a numbered scenario that cites its rules | `sdd-clarify` |
| Acceptance criteria | one row per proof, each naming the rule it proves | `sdd-plan` |
| Decisions | each choice that matters to this feature: why, the alternative refused, who approved it and when, what reopens it | the step that makes it |
| Plan, Tasks | the design, and the rows when the flow keeps a task table | `sdd-plan`, `sdd-tasks` |
| Debt | each accepted shortcut: its cost, its trigger, the proof that pays it | `sdd-implement`, `sdd-review` |
| Closure, History | measured results, and one dated line per change | `sdd-review`, every step |

- Current rules, scenarios and decisions are kept true after delivery; a delivered plan, its proofs and its approvals are dated history that a later delivery never rewrites.
- State each fact once. Omit an empty section. An approval covers the exact rule or choice approved: a delivered FEAT approves nothing by itself.
- With `feat-only` there are no requirement records: the acceptance criteria hold the rules, each with the command that proves it.

## What gets its own place

| Content | Place |
|---|---|
| a rule several features use | the FEAT that owns it, as one record whose `features` lists them all; the others list its id and link its heading. No second copy and no separate file |
| an architecture decision that binds several features (a boundary, a platform, the security model, a contract policy, a quality target no single feature owns) | an ADR in `docs/spec/decisions/`, from `../../../templates/spec-decision.md` |
| a new request, an unanswered product choice, a debt several features share | one GitHub issue (`tracker: none`: a note in the project's collaboration folder) |
| an operating routine (a runbook, a scheduled scan) | a page in `docs/guide/` |
| a component's boundary and the contracts it shares | one row of `spec.md` § Architecture, and the schema or code itself |

## Old records

A spec written with an earlier kit may still hold `needs/`, `journeys/`, `processes/`, `enablers/`, `requirements/`, `debts/` or `progress/`. They stay valid and the tools still read them, but no step creates one.

- New content goes to the places above, also in such a project.
- Edit an old record in place when the work changes what it states, with a History line. Keep its links true: a REQ and its FEATs list each other; a journey or process step names the row and the test that now build it (`TRACE check` names a missing cell); a changed contract updates its ENB row in the same PR (`TRACE enablers`); the PR that pays a DEBT closes it.
- An open NEED is worked as an issue is: its text moves into the FEAT's Problem and its own status follows `TRACE deliver`.
- `sdd-check` reads `old-records.md` for them.
- To retire them, migrate with `embedded-records.md` § Migration, delete the folders and set `sdd.needs: false`: `check_spec.py` then fails when one comes back.
