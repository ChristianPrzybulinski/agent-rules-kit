---
description: Duplicate rows C20, C23 and C24 of sdd-check - what spec_trace.py similar reports, which lines are findings and how to judge a candidate.
kind: detail
---

# Duplicates (C20, C23, C24)

One rule and one use case each live in one place. The calling session pastes `TRACE similar <spec_root> 2>&1` as `similar=`: read-only, the whole spec at once, one line per pair or collision, then `similar: N findings (C21, C24), M candidates (C20, C22, C23); …`. Missing output is high with `## Versions`, otherwise a note. `feat-only` excludes C20 and C24. C21 and C22 lines: `old-records.md`.

Words compare after one normalization: case, claim tags, punctuation, stop words and word order are ignored; `not` and `no` count. Retired rules and cancelled FEATs take no part, and an unfilled template statement compares by its title only. A file the tool cannot load is skipped; `check_spec.py` reports it.

| Row | Line | Compared | Kind |
|---|---|---|---|
| C20 | `C20 candidate: REQ-a ~ REQ-b: <reason>` | the statement's actor, trigger and result when it reads "The system must <result>, when <trigger>, for <actor>.", else its words, else the title's words | judgment |
| C23 | `C23 candidate: FEAT-a ~ FEAT-b: same actor and goal` | the Scope line `- Use case: <actor> <goal>` | judgment |
| C24 | `C24 high: REQ-x is in the open blocks FEAT-a 0.3.0 and FEAT-b M5` | the Scope rules of each versioned FEAT's open block | mechanical |

The tool exits 1 on a mechanical line and 0 with candidates only, so its exit code does not say whether a candidate is a duplicate.

## Judge a candidate

Read both, then decide:

- C20, a duplicate: one actor, one trigger and one observable result in other words, or one rule split in two. Keep the older one and move the links of open FEATs to it; the newer is `retired` with a History line naming the kept id, or amended into a different rule. A delivered FEAT keeps its link as history. Two rules that share a shape (a username and a character name with the same length limits) are not duplicates: note them.
- C23, a duplicate: the same use case written twice. The newer work becomes the next version block of the existing FEAT. Two use cases that share a step on purpose (a login both start from) stay.
- C24: the rule stays in one open block; the other drops it from its Scope, or its rows wait for the first block's delivery (`Depends on`).

A judged duplicate is one `high` finding on the newer artifact; a candidate judged legitimate is one line in the notes, with the reason. Routing: skill § 4.
