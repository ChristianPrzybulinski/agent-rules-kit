---
name: sdd-check
description: SDD tool — read-only spec check that sdd-clarify and sdd-plan call. Use when a FEAT or the whole spec needs gap checks. Not for ambiguity (skill sdd-clarify).
argument-hint: "FEAT-nnn [functional] | all [validator=<output>] [trace=<output>] [rows=<output>] [versions=<output>] [similar=<output>] [base=<sha> base-diff=<diff>] [since=<sha> since-diff=<diff>]"
triggers:
  - user
  - model
subagent: true
context: fork
background: false
allowed-tools: [Read, Glob, Grep]
---

# SDD tool — Check

Read-only, outside the chain: `sdd-clarify` and `sdd-plan` call it before their status move, and anyone may run it as an audit. Process: `../sdd-constitution/references/sdd-process.md`; what a FEAT holds: `../sdd-constitution/references/single-document.md`. After fixes, use the previously checked commit as `since=` and check only changed lines (`references/pre-existing.md`); at most one full run per scope and change.

Scope, chosen by the argument:

- `FEAT-nnn functional` (called by `sdd-clarify` before product approves the rules): Problem, Scope, Rules and scenarios and the product decisions; rows C1, C2, C4, C5, C6, C11, C12, C13, C14 (range, unit and where tuned), C20 and C26, and checklist Q1 (against each rule's examples), Q2–Q4, Q7 and Q12. A block stops the approval.
- `FEAT-nnn` (full, called by `sdd-plan` before `planned`): the functional rows again only on what `since-diff=` shows changed since the rules were approved, or on the whole FEAT without `since=`; plus the criteria, Plan, decisions, and Tasks once cut, with rows C3, C7–C10, C14 (Plan § Data line), C15, C16 (with `sdd.passes`), C17 (with `## Versions`), C23 and C24 (from `similar=`), the task cut and decision folding (§ 1 b), and checklist Q1 (against the criteria), Q5, Q6 and Q8–Q11. A block stops `planned`.
- With `sdd.flow: feat-only` only the full scope exists: C1 and C8 read each Scope line against a criterion and each criterion against its `Proof` command; the requirement rows (C11, C12, C13, C14, C18, C20, C24, C26, Q12) do not apply. A FEAT or version block opened for a routed fix reads its finding where it reads the Problem, and one for a defect no rule states needs no rule (C1).
- `all` (an audit): the full scope on every FEAT and ADR. `docs/spec/baseline.json` may hold old findings per row (`C<n>`, `Q<n>`) and artifact id with a count: a finding within its count is listed under `Baseline` and does not block; one above it, or on an artifact the file does not hold, is reported as usual; an entry that finds less is listed as `lower: <row> <artifact> <count> → <found>`. The file only shrinks: never propose adding an entry.
- A spec that still holds files in `needs/`, `journeys/`, `processes/`, `enablers/`, `requirements/` or `debts/` also loads `references/old-records.md`.

## 1. Mechanical checks

Resolve the project profile first (`../session/references/project-profile.md`): `spec_root` (`docs/spec` paths) and `sdd`; the commands below are its § 3 names.

a. Validator verdict. The calling session runs `CHECK_SPEC 2>&1` (the installed kit's validator) and pastes the whole output after `validator=`, so the result does not depend on the fork's checkout or tools. Success is the line `spec: OK (N artifacts)`, with `; M findings held by baseline.json` when that file holds old findings; failures are `FAIL: ...` lines on stderr, hence `2>&1`. With no `validator=` or no recognized verdict (a crash included), finding #1 is `high | validator not run; run <command>`. Every pasted `FAIL:` line becomes one `high` finding; a `BASELINE:` or `WARN:` line is not a finding (a `WARN` on task size or a long Task cell goes in the notes).

b. Load only the detail that applies, and list skipped rows as not applicable, never silently drop them.

| Detail | When | Reference |
|---|---|---|
| Core C1–C15, C26 | always; only the selected rows | `references/consistency.md` |
| C16, C17 | full, with passes or version blocks | `references/version-checks.md` |
| C20, C23, C24 | the selected rows; a missing `similar=` is high with `## Versions`, else a note | `references/duplicates.md` |
| Task cut | full with `task_table` and rows not done or cancelled | `references/workflow-checks.md` § Task cut |
| Decision folding | full, FEAT not delivered or cancelled | `references/workflow-checks.md` § Decision folding |

c. Check every applicable input even when another already blocks. Tool outputs are evidence, not a verdict: keep the printed severity, judge candidate lines, and count a failure two tools report once. A crash, truncated output or missing result is an applicable check not run (high), never no findings. A nonzero exit alone does not promote a documented medium finding. What was not supplied is unverified, not passed.

## 2. Judgment checks

Grade every item of `references/check-list.md` that the scope covers. Report each fail with its `path:line`; list passes and not-applicable items by id only. A fail on a security or integrity item is `critical`.

## 3. Report

One format. Line one: `validator: OK (N artifacts[; M held]) | FAIL (n lines) | not run`. Then `# | step | severity | file:line | problem | suggestion`, counts by severity, and `blocked: yes|no` (critical or high blocks the approval in the functional scope and `planned` in the full scope). A `Pre-existing` finding (§ 4) leaves the table and the counts and is listed apart. The calling session records one History line in the FEAT with the scope, the counts and the commit checked; it saves no report file unless asked.

## 4. Route findings

A finding the change under check did not write, that also holds on the base commit and that the change does not worsen, is `pre-existing`: listed apart, never blocking, and never claimed without `base=` (`references/pre-existing.md`). For the FEAT under check: ambiguity, C12, C20, C26, Q12 and a C14 value without range, unit or place go to `sdd-clarify`; a missing Situation or C13 to `sdd-specify`; a plan or task gap (C14 with no Plan § Data line, C16, C17, C23, C24 included) to `sdd-plan` or `sdd-tasks`; a kit-rule violation to a decision or a blocker. A finding of an `all` audit, or on drift the change did not write, is routed by `sdd-intake` § 4.

Done when: every finding cites `path:line`, the validator verdict is on line one, and the report states its scope and whether the next status is blocked.
