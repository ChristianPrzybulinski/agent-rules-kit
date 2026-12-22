---
description: SDD flow, entry points, step outputs, identifiers, statuses, register and the layout of docs/spec.
kind: detail
---

# SDD — Spec-Driven Development

Adapted from [github/spec-kit](https://github.com/github/spec-kit). The process lives in the kit; a project keeps its parameters in `.ai-kit.yaml` → `sdd` (`sdd-parameters.md`) and its spec in `docs/spec/`, created by `platform/kits/sdd/init-spec.sh <repo>`. What a FEAT holds, and the records of an older spec: `single-document.md`.

## Flow

Entry: a request someone makes is one GitHub issue, or joins the FEAT that already serves its actor and goal (`sdd-intake`). A finding that work turns up is routed by its finder (`sdd-intake` § 4): a fix row, a spec fix or one owner question. A bug with no named cause goes through `investigate` first; a feel or feasibility question through an `sdd-spike`, whose branch never merges. A new project or new principles start with `sdd-constitution`.

Chain with `flow: full`: intake → specify → clarify → plan → tasks → implement → review → sdd-review → sdd-release. With `flow: feat-only`: intake → plan → implement → review, one PR per FEAT, and a FEAT only for what `record_when` records. `sdd-check` is a read-only tool that `sdd-clarify` and `sdd-plan` call; anyone may run it as an audit (`all`).

| Step | Skill | Input | Output |
|---|---|---|---|
| 0 | `sdd-constitution` | product and stack | project rules, `spec.md`, parameters |
| entry | `sdd-intake` | a request; a finding | an issue; the finding's route |
| 1 | `sdd-specify` | an issue or a request | the decision (type, route, priority), then the FEAT `proposed` with Problem and Scope |
| 2 | `sdd-clarify` | a `proposed` FEAT | its rules and scenarios, approved by product |
| tool | `sdd-check` | a FEAT, or `all` | read-only report that blocks the approval or `planned` |
| 4 | `sdd-plan` | approved rules | criteria, decisions and Plan in the same FEAT; `planned` |
| 5 | `sdd-tasks` | a planned FEAT | task rows (spec PR), then one issue per FEAT (`tracker: none`: TASK files) |
| 6 | `sdd-implement` | a row, a FEAT's ready rows or a PR's findings | code, tests and docs; a PR per `pr_unit` |
| 7 | `review` | one PR | READY, PARTIAL or NOT READY |
| 8 | `sdd-review` | a FEAT whose last row merged | closure on `main`; `validated` (`delivered` under `release: merge`) |
| 9 | `sdd-release` | validated FEATs | release, acceptance, flag on; `delivered` |

- One FEAT per use case. A later delivery of it is its next `## Versions` block, one per project version, never a second FEAT. Steps 1 to 5 of one FEAT may land in one spec PR, each status move a commit in it. The cut waits for that PR's approval or merge.
- One worktree per PR. `review` runs in another context, and no one merges a PR they wrote. After each wave the broad suite runs once on `main`; a red `main` stops merges and gets a fix row.
- Step 3 does not exist: the numbers are the ones the skills cite.

## Identifiers and status

`FEAT-nnn` (or `sdd.id_prefix.feature`) in `features/`; `REQ-F-nnn` and `REQ-NF-nnn` as records inside a FEAT (`embedded-records.md`); `DEC-nnn`, or the prefix of a kind `spec.md` declares in `decision_kinds`, in `decisions/`; `TASK-nnn` in `tasks/` with `tracker: none`. Each file is named by its id alone, so a GitHub autolink reaches it. Number in sequence inside each prefix and never reuse an id. When two or more spec sessions run at once, each prompt reserves a block of ids per kind; an unused one stays a gap.

Every claim is `[FACT]`, `[DECISION]`, `[PROPOSAL]`, `[HYPOTHESIS]` or `[BLOCKER]`. `baseline.json` holds old findings per rule so they neither block nor hide new ones; it only shrinks.

| Machine | States | Who sets them |
|---|---|---|
| FEAT | `proposed → planned → in-progress → validated → delivered`, or `cancelled` | `planned` by `sdd-plan` after a clean check; `in-progress` is derived from the rows (feat-only: from the PR, with `delivered`); `validated` by `sdd-review` and `delivered` by `sdd-release` (or `sdd-review` under `release: merge`) through `spec_trace.py`. Never by hand. With `## Versions` it is the last block's |
| Requirement | `proposed → approved → retired` | product, in `sdd-clarify` § 4 |
| Decision | `proposed → approved`, `rejected` or `superseded` | the owner of its kind |
| Task row | `todo`, `doing`, `blocked`, `done`, `cancelled` | per row, with execution and merge evidence (`mark-done`); never read from the shared issue |

## Register

Each part is written for its reader (owner rule, 2026-11-16).

| Part | Reader | Not allowed |
|---|---|---|
| Problem | the user's own words | a solution, framework, table, endpoint or path |
| Scope, Rules and scenarios; `spec.md` Vision to Out of scope | product: actor, condition, visible result, the values the actor experiences | how the code does it (`sdd-check` C11) |
| Criteria, Plan, Tasks, technical decisions, ADRs | technical | restating a rule instead of citing its id |
| Glossary | domain terms | process terms |

## Project layout

`docs/spec/` holds `spec.md`, `features/FEAT-nnn.md` and `decisions/DEC-nnn.md`; plus `tasks/` with `tracker: none`, `baseline.json` for old findings and the generated `traceability.md` where a project keeps one. Operating pages live in `docs/guide/`.
