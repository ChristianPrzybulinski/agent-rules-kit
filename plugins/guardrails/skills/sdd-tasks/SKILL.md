---
name: sdd-tasks
description: "SDD step 5 — task rows of a FEAT and its one issue. Use when a FEAT is planned, its rows change or a fix needs one. Not for execution (skill sdd-implement)."
argument-hint: "FEAT-nnn [cut | resync | fix]"
triggers:
  - user
disable-model-invocation: true
allowed-tools: [Read, Edit, Bash, exec]
---

# SDD 5 — Tasks

Resolve the project profile first (`../session/references/project-profile.md`): `spec_root` and `sdd`, before any row; parameters: `../sdd-constitution/references/sdd-parameters.md`. With `task_table: false`, stop: the FEAT is one issue/PR, status from `TRACE sync-status`. Otherwise land rows in a spec PR; after table approval or merge, create/reuse the canonical issue across rows, waves, bundles and versions. Process: `../sdd-constitution/references/sdd-process.md`. The cut mutates GitHub or repository state: only on user invocation; never print tokens.

## 1. Gate

Write or cut only a FEAT with `status: planned` whose Plan holds its sections (`sdd-plan` § 4); a resync also runs on `in-progress`, and `fix` (§ 7) takes a FEAT in any status. Anything else goes back to `sdd-plan`. Under `sdd.passes`, a polish block's rows are written and cut only once the FEAT's History holds its greybox block's playtest line with outcome `go` (`../sdd-review/references/playtest.md`); without it the polish waits. A greybox block's rows need no `evidence:` clause (`references/row-checks.md` rule j).

## 2. Size each row

- One row is one verifiable outcome: at most 5 areas (the `spec.md` § Architecture areas, else rooted top folders) and one proof, finished by one fresh agent context within `task_minutes`. A mechanical change across the codebase (rename, retype) is one row; a spec value a row needs (version, name, limit) is copied in verbatim.
- The Task cell names the outcome and points to `Plan § <section>`; it never restates the Plan (`check_spec.py` warns above 1000 characters).
- A homogeneous set (the 151 species references, N move handlers, N quests or items) is never one row per item: data every item holds in one form is ONE row driven by a table or generator plus a test that iterates the set; behaviour that differs per item under one contract is one row per group of items sharing that contract and test fixture, its items named in the Task cell; a group too big for `task_minutes` splits by sub-category, then by count, never into one row per item. A row per item only when that item has its own contract or an owner decision; separate files alone are no reason (`references/task-cut.md` § Homogeneous sets).
- A FEAT is one issue and is cut so that one issue can carry it; rows above `max_feat_tasks` go back to `sdd-plan` § 2, which splits only at an independent module or a real breaking dependency.
- Split a title needing “and also”. Tests travel with behavior, never in an end-of-feature test row; a business rule's first row writes the failing domain test.
- Order contract/types → domain/tests → persistence/migration → adapters/integration → client → flag/docs.
- Dependencies are explicit only: `Depends on` names each row whose merged output this row reads (`T<n>`, or `FEAT-nnn T<n>` in another FEAT), never “the previous one”, and never an edge that stands only for an order (a migration number, a shared file). The longest chain of own rows is at most `max_chain` (`check_spec.py` fails a longer chain or a cycle), and a row on it carries at most `task_cut.longest_chain_max_complexity`. More rows than `max_feat_tasks` (cancelled rows not counted) go back to `sdd-plan` § 2 (`check_spec.py` fails an open version block above it).

## 3. Write the table (spec PR)

```markdown
| ID | Task | Files | Proof of completion | Covers | Depends on | Status | Complexity | Model | Wave | Item |
|---|---|---|---|---|---|---|---|---|---|---|
| T1 | Define the MoveRequest contract: Plan § Contract | `protocol/move.json`, `protocol/examples/move.json` | `python3 tools/validate.py protocol` | CA-1 | — | todo | Low | small | 0 | — |
```

- In a FEAT with `## Versions` the table goes in the open block's `#### Tasks`; row ids continue across blocks and are never reused. Once the block's rows are planned, a row is added only for a defect or a missing step of a rule in the block's Scope, with a History line naming the row and the defect or rule (`sdd-check` C17); other new work goes to the next block, unless an approved decision that names the FEAT admits it, cited in that line.
- Files: rooted paths or directory globs, tests included; generated neighbours (`*.uid`, `*.import`, `*.translation`) are implicit and never listed. `Status` (`todo`, `doing`, `blocked`, `done`, `cancelled`) belongs to each row: with a canonical FEAT `issue`, record row-specific execution evidence in History and use `TRACE mark-done` with the merged PR for completion. The shared issue never supplies a row status. Legacy task issues and `tracker: none` TASK files retain their derived status. `Complexity`, `Model` and `Wave`: `references/waves-and-models.md`. `Item` is `—` until the cut.
- Coverage: every acceptance criterion appears in a row's `Covers` (each CA already cites the rules it proves); every row covers a criterion or says it is infrastructure; run `sdd-check` row C8.
- Cut checklist: every row passes `references/task-cut.md` (owned areas, protected labels, required test folders, hotspots, chains, bundle exclusions).
- Row checks: every row passes `references/row-checks.md`; run `row_check` (`null`: the kit's `ROWS check FEAT-nnn`) and fix the rows until it exits 0.
- Fold first: each settled `[DECISION]` of the FEAT's Open questions folds where it belongs with the `decision_folding.marker` (`sdd-plan` § 5).
- Commit the table with a FEAT History line in a spec PR. The architect reviews that PR; the cut waits for its approval or merge.

## 4. Cut

For GitHub, first verify that any `cut_command` creates or updates one issue for the whole FEAT. Never run a command that emits row or bundle issues: report the exact incompatible command and use the procedure below, or adapt it in a separately scoped project change. A compatible command is idempotent and returns the existing issue on resync. With `tracker: none`, keep the configured cut or the local TASK procedure below:
- GitHub: create or reuse the single FEAT issue as `references/task-issue.md` specifies. Save its qualified reference in FEAT frontmatter `issue` and put that same reference in every row's `Item`. Reuse an existing FEAT card; never create both a card and an issue. The table remains the source of task scope, dependencies and proofs.
- Local tracker only: `tracker: none` writes one `docs/spec/tasks/TASK-nnn.md` per row or bundle from `../../templates/spec-task.md`, with `status: todo` and the rows verbatim. Its `bundle` limits and `task_cut.bundle_exclude` still apply. These settings never split GitHub issues.
- Labels: the FEAT issue gets the union of labels required by all rows' `protected_paths`; local TASK items get their own rows' labels.
- Verify the returned issue reference before writing Item cells; on an ambiguous creation failure, search for the FEAT before retrying. Local TASK ids go into their rows' Item cells.
- A spec that still holds journey or process files: `../sdd-constitution/references/single-document.md` § Old records says how their steps name the new rows.
- Run `TRACE check`, then commit the Item cells; `check_spec.py` passes.

## 5. Resync

`sdd-tasks FEAT-nnn resync` updates the same GitHub issue and maps new approved rows to it, preserving row-specific Status and evidence. Retain removed rows as cancelled history; never close the FEAT issue because one row left. A set cut per item is re-cut here, one spec PR per FEAT and never a mass edit: the first `todo` row of each group (§ 2) takes that group's merged outcome, naming the items of the rows it merges, with the union of their `Covers`, `Files` (still at most 5 areas) and Proof; the group's other `todo` rows become `cancelled` with a History line `Tn merged into Tm`; an open row that depended on a cancelled one now depends on the merged row; a row `doing`, `blocked` or `done` stays as it is. A later approved version reopens the same issue when needed, never creates a new one. Existing per-task issues are historical: do not bulk-close or delete them; migrate their verified row states and references explicitly before setting the canonical `issue`. With `tracker: none`, keep deriving row status from TASK files, create files for new rows, cancel removed rows and never rewrite a done item. Honor only a compatible `cut_command`.

## 6. Verify

Read the FEAT and its linked issue (or TASK file) as a fresh session would: if it cannot start from those artifacts, add the missing fact to the row (the file to start in, a real input or output sample) and resync. An executor's “done” is not evidence; the diff and the re-run proofs are.

## 7. Fix (`sdd-tasks FEAT-nnn fix`)

For a routed fix whose code change has no row, use `sdd-intake` § 4's ownership and status route first. No owning FEAT, a delivered FEAT or an unplanned block goes to `sdd-plan` § 1 before this row; do not invent a bucket FEAT. §§ 2 and 3 size and check the row.

- Gate: the finding or the issue has its fix route recorded, and the FEAT or block meets the readiness that route requires. Row approval, checks and cut gates still apply.
- Write one row and one CA, both naming their origin (the issue, or the report of the finding): the Task cell names the outcome and the violated rule (or, for a defect no rule states, the evidence); the CA's `Proves` is the rule the fix restores (`—` for a defect no rule states); the row `Covers` it. In a FEAT with `## Versions` they go in the open block.
- A delivered FEAT takes them in its next version block (`sdd-plan` § 1 opens it) as an exception: its History line names the origin, the row and why, and its frontmatter `status` takes the new block's status by hand (`check_spec.py` fails a FEAT whose status differs from its last block's, and `sync-status` leaves a FEAT at `delivered`, `validated` or `cancelled` as it is; only a `validated` one with an open row moves, to `in-progress`). A `validated` FEAT first goes back to `in-progress` (`sdd-intake` § 4), since § 1 lets `resync` run only on `planned` or `in-progress`.
- Run the row check (§ 3) until it exits 0 and add the FEAT History line. Then the spec PR lands and § 5 maps the row.

Done when: the rows are sized, pass the cut checklist, are explicitly ordered within `max_chain`, mapped both ways to criteria and pass the row checks in a merged or approved spec PR; every GitHub row's `Item` names the FEAT's one issue (or its local TASK item); `check_spec.py` passes. A fix: the one row and its CA pass the row checks and name their origin (§ 7).
