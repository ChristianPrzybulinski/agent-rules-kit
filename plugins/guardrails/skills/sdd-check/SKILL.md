---
name: sdd-check
description: SDD tool — read-only spec check that sdd-clarify and sdd-plan call. Use when a NEED, a FEAT or the spec needs gap checks. Not for ambiguity (skill sdd-clarify).
argument-hint: "NEED-nnn | FEAT-nnn | all [validator=<output>] [trace=<output>] [rows=<output>] [enablers=<output>] [versions=<output>] [governance=<output>] [similar=<output>] [base=<sha> base-diff=<diff>] [since=<sha> since-diff=<diff>]"
triggers:
  - user
  - model
subagent: true
context: fork
background: false
allowed-tools:
  - read
  - glob
  - grep
---

# SDD tool — Check

`sdd.documents: single`: `../sdd-constitution/references/single-document.md` overrides.
Process: `../sdd-constitution/references/sdd-process.md`. Read-only, outside the chain: `sdd-clarify` and `sdd-plan` call it before their status move, and anyone may run it as an audit. After fixes, use the previous checked commit as `since=` and check only changed lines (`references/pre-existing.md`); at most one full run per scope and change.
Scope, chosen by the argument:
- functional (`NEED-nnn`, called by `sdd-clarify` before `refined`): the NEED, its REQs, journeys, processes and product decisions; rows C1, C2, C4, C5, C6, C11, C12, C13, C14 (range, unit and exposure), C20, C22, C26, the journey and process links and checklist Q1 (read against each REQ's Verification), Q2–Q4, Q7 and Q12; a block stops `refined`.
- full (`FEAT-nnn`, called by `sdd-plan` before `planned`): the functional rows and checklist items Q2–Q4, Q7 and Q12 only on the REQs, journeys, processes and product decisions that `since-diff=` shows changed since the NEED's `refined` commit (`since=`), since the functional run of `sdd-clarify` covered the rest; with no `since=` (`references/pre-existing.md`) they run on the whole FEAT scope as before; plus the FEAT, its Plan, Tasks once cut and decisions with rows C3, C7, C8, C9, C10, the conditional task cut and decision folding (§ 1 b), C14 (exposure), C15, C16 (with `sdd.passes`), C17 (a FEAT with `## Versions`), C18, C19 and C25 (with `docs/spec/enablers/`); C21, C23 and C24 (from `similar=`, with or without enablers); and checklist Q1 (read against the FEAT's criteria), Q5, Q6 and Q8–Q11; a block stops `planned`.
- With `sdd.needs: false` (no NEED file) there is no functional run: the full scope reads the FEAT's Problem section where it reads the NEED (C1 checks the FEAT→REQ link and a Problem Situation with no REQ). With `sdd.flow: feat-only` (KIT-100: no REQ either) the full scope runs on the FEAT alone: C1 and C8 read each Scope line against an acceptance criterion and each criterion against its `Proof` command, and the REQ rows (C11, C12, C13, C14, C18, C20, C24, C26, Q12) and journey/process links do not apply. A FEAT or version block that `sdd-plan` § 1 opens for a routed fix reads its finding where it reads the NEED, and one for a defect no artifact states needs no REQ (C1).
- `all` (an audit): the full scope on every artifact. `docs/spec/baseline.json` may hold old findings per row (`C<n>`, `Q<n>`) and artifact id with a count: a finding within its count is listed under `Baseline` and does not block; one above it, or on an artifact the file does not hold, is reported as usual; an entry that finds less than its count is listed as `lower: <row> <artifact> <count> → <found>`. The file only shrinks: never propose adding an entry (`check_spec.py` keeps its own rows the same way).

## 1. Mechanical checks

Resolve the project profile first (`../session/references/project-profile.md`): `spec_root` (`docs/spec` paths) and `sdd`; the commands below are its § 3 names.

a. Validator verdict. The calling session runs `CHECK_SPEC 2>&1` (the installed kit's validator) and pastes the whole output after `validator=`, so the result does not depend on the fork's checkout or tools. Success is the line `spec: OK (N artifacts)`, with `; M findings held by baseline.json` when `docs/spec/baseline.json` holds old findings; failures are `FAIL: ...` lines on stderr, hence `2>&1`. With no `validator=` or no recognized verdict (a crash included), finding #1 is `high | validator not run; run <command>`. Every pasted `FAIL:` line becomes one `high` finding; a `BASELINE:` line or a `WARN:` line is not a finding (a `WARN` on task size or a long Task cell goes in the report's notes).

b. Load only the applicable detail, using Scope above; list skipped rows as not applicable, never silently drop them.

| Detail | When | Reference |
|---|---|---|
| Core C1–C15, C26 | scope has artifacts to check; only its selected rows | `references/consistency.md` |
| Journey/process links | functional/full with journeys or enablers, except feat-only | `references/workflow-checks.md` § Journey and process links |
| C16, C17 | full with passes or version blocks, respectively | `references/version-checks.md` |
| C18, C19, C25 | full/all with enablers; C18 excluded in feat-only | `references/catalog-checks.md` |
| C20–C24 | functional/full/all, selected rows only; missing `similar=` is high with processes, enablers or Versions, otherwise a note | `references/duplicates.md` |
| Task cut (§ 1 d) | full with task_table and rows not done/cancelled | `references/workflow-checks.md` § Task cut |
| Decision folding (§ 1 e) | full, FEAT not delivered/cancelled | `references/workflow-checks.md` § Decision folding |

c. Check every applicable required input even when another already blocks. Tool outputs are evidence, not an automatic verdict: keep printed severity, judge candidate lines, and deduplicate the same failure reported by two tools. A crash, truncated output or missing success/result contract is an applicable check not run (high), never no findings. A tool's nonzero exit alone does not promote a documented medium finding to high. No artifact or result supplied means that part is unverified, not passed.

## 2. Judgment checks

Grade every item of `references/check-list.md` that the scope covers (functional Q1–Q4, Q7 and Q12, full Q1–Q12, with Q2–Q4, Q7 and Q12 on the part changed since `since=`). Report each fail with its `path:line` as evidence; list passes and not-applicable items by id only, with no evidence. A fail on a security or integrity item is `critical`.

## 3. Report

One format. Line one: `validator: OK (N artifacts[; M held]) | FAIL (n lines) | not run`. Then `# | step | severity | file:line | problem | suggestion`, counts by severity, and `blocked: yes|no` (critical or high blocks `refined` in the functional scope and `planned` in the full scope). A `Pre-existing` finding (§ 4) leaves the table and the counts and is listed apart. Save under `docs/spec/reports/` only when requested; the calling session pastes the table into the FEAT `## Audit` section, or the NEED's History as one line with the counts.

## 4. Route findings

A finding the change under check did not write, that also holds on the base commit and that the change does not worsen, is `pre-existing`: listed apart, never blocking, and without `base=` never claimed (`references/pre-existing.md`: arguments, evidence, the `task-chain` case after a fix row). Ambiguity, a C12, C26 or Q12 finding and a C14 tunable without range, unit or exposure go to `sdd-clarify`, a missing Situation or a C13 finding to `sdd-specify`, a plan or task gap (a C14 tunable with no Plan § Data exposure, a C16, a C17, a C18, a C19 or a C25 included; a C17 REQ moves to the next version block; a C25 needs a row that pays the debt, or a DEC that accepts it) to `sdd-plan` or `sdd-tasks`, a C20 or C22 duplicate to `sdd-clarify` (reuse or amend the existing REQ or process), a C21, C23 or C24 to `sdd-plan` (one providing ENB, a version block of the existing FEAT, the REQ in one open block), a kit-rule violation to a decision record or a blocker. Those routes serve the NEED or FEAT under check; a finding of an `all` audit, or on drift the change under check did not write, is routed by `sdd-intake` § 4 where one of its types matches (a fix row, a spec fix or one owner question), else by the routes above, and never by a NEED of its own unless § 4 sends it there.

Done when: every finding cites `path:line`, the validator verdict is on line one, and the report states its scope and whether the next status is blocked.
