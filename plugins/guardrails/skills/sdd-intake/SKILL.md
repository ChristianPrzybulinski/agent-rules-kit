---
name: sdd-intake
description: "SDD entry — route a request by the project profile and a finding by type. Use when a request arrives or work finds a defect. Not for triage (skill sdd-specify)."
argument-hint: "<request in natural language> | <finding with its evidence>"
triggers:
  - user
  - model
allowed-tools: [Read, Glob, Grep, Edit, Bash, exec]
---

# SDD entry — Intake

A request someone makes becomes one GitHub issue, or joins the FEAT that already serves its actor and goal. A finding that work turns up goes by its type (§ 4). Intake creates no file under `docs/spec/`. Process: `../sdd-constitution/references/sdd-process.md`.

Resolve the project profile first (`../session/references/project-profile.md`): `spec_root` (`docs/spec` paths) and `sdd`.

## 1. Find what already covers it

- Search the open issues and `docs/spec/features/` for the same actor and goal. A duplicate is a comment on the issue it repeats; a change to a FEAT in progress is named on that FEAT's issue.
- A request holding several outcomes becomes one issue each, linked to the first.

## 2. Record the request

- Open one issue: a title that names the outcome, the request verbatim in the asker's language with its date and channel, and one line on who needs it. A report handed over by `investigate` or `sdd-spike` is linked.
- With `tracker: none`, write the same as a note in the project's collaboration folder.
- Record without judging, prioritizing or designing. When the user asks to start at once and a FEAT will hold the request in this same change, its Problem section is the record and no issue is needed first.

## 3. Hand off

- `sdd.flow: full`: `sdd-specify <issue>`, now or later. Open choices are settled and rules approved in `sdd-clarify` before `sdd-plan` (`../sdd-constitution/references/single-document.md`).
- `sdd.flow: feat-only`: `sdd-plan`, whose `record_when` decides whether the change gets a FEAT. No requirement ids and no triage.

## 4. Route a finding where it is found

A finding is a defect or gap that work turns up: an audit (`sdd-check all` included), `sdd-check` on drift the change under check did not write, `sdd-review`, `sdd-release` acceptance, smoke or production, `investigate`, a security scan, a migration. The agent that found it routes it, by type, first match wins, with its evidence (`path:line`, the failing output):

| Type | Rule | Route |
|---|---|---|
| fix | a rule, scenario or decision states the right behavior and the code differs, or nobody would choose what the code does (a crash, lost data, a red check) | a fix task row on the FEAT that owns the code, citing the violated rule and the evidence |
| spec fix | the spec text is stale or silent, and another approved rule or a recorded owner decision already states what the code does, so restating it changes nothing the actor experiences | fixed in the same change, or in the next spec PR of that area, whose body lists each spec fix with its finding for product to review. An amended rule takes a History line naming the finding and the source it now follows; an approved decision changes only with the owner's yes (`owner_approvals`); a new rule joins the FEAT that owns the code with `status: proposed` (only `sdd-clarify` § 4 approves it) |
| product choice | the code and the spec disagree on what the actor experiences, or nothing states what the code does, and either could be right | one question to the product owner with a concrete example and a recommendation (`sdd-clarify` § 2); the answer becomes a fix row or a spec fix. A choice that needs more than one question, or is still unanswered when the session ends, becomes an issue that names the row or PR that takes its answer |
| new capability | someone needs what no rule covers | an issue (§ 2) |

- Fix row: the owning FEAT is the one whose rows' Files hold the path; when several do, the one with an open block first, else the most recently delivered; with no row holding it, the one that holds the violated rule. A `planned`, `in-progress` or `validated` FEAT takes the row in its table (its open block with `## Versions`), with a History line naming the row and the defect; a `validated` one first goes back to `in-progress` through `TRACE status --write` once the row is open. Then the row check (`sdd-tasks` § 3, `sdd-check` C17) runs and `sdd-tasks FEAT-nnn resync` cuts the row. A FEAT or block not yet planned takes the row when `sdd-plan` plans it. A delivered FEAT takes it in its next version block, and code no FEAT owns in a new FEAT, both opened by `sdd-plan` § 1.
- With `sdd.flow: feat-only` a fix is its own PR, with a FEAT only when `record_when` asks for one.
- The report that found it (the audit, the closure, the release PR, the `investigate` report) names each finding's route and the row, PR, question or issue that took it.

## Rules

- Never change the meaning of the quoted request, and write no rule, FEAT, decision or task row in §§ 1–3.
- A finding costs no issue unless its type says so.

Done when: the request is one issue (or note) with its verbatim text, or sits in the FEAT that this change writes, and its next step is named; or each finding names its route and what took it.
