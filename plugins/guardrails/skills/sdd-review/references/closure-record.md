---
description: The FEAT's Closure section that sdd-review writes — its rows, the outcome line and the retro numbers.
kind: detail
---

# Closure record

Write the FEAT's `## Closure`, or the open version's `#### Closure`. `validate` requires an outcome and a measured Result in `Check | Command or measurement | Result` (header case/spaces ignored). Storage and acceptance differ: `returned:` records may be stored but never advance status. Both targets reject missing execution, placeholders and planned Results. Manual validation accepts `validated`; merge delivery also accepts `delivered`.

## Shape

```markdown
## Closure

Main: 1a2b3c4 · 2026-11-20 · reviewer provider=claude tier=opus session=<id> · outcome validated

| Check | Command or measurement | Result |
|---|---|---|
| Task proofs | `review_checks.py feat-proofs --feat … --run` | 9 command proofs passed; stale paths corrected and rerun |
| Lint | `spec_trace.py lint docs/spec FEAT-109` | 8 stale items fixed (Not verified, Audit Pending, 3 `[PROPOSAL]` → folded into Scope, …) |
| Trace | same lint | REQ-F-997: `HaircutRefundMigrationIT` named in CA-3 |
| Reused record | T4 gate `./mvnw verify -DskipITs` at 9f8e7d6, same inputs; limits: no ITs | pass |
| REQ-NF-003 p95 latency ≤ 50 ms | measured 31 ms, `k6 run trade.js` on hml, 2026-11-20 | pass |
| Rule clauses → tests | model reading, each "untested" grep-checked | 2 missing tests filed as T11, T12 |
| Scenario "Refund a haircut", step 5, manual | owner, 2026-11-20 | pass |
| Playtest (with `sdd.passes`, greybox block) | the History line `- 2026-11-20 playtest: 0.3 greybox at 1a2b3c4 — go — owner: "…"` (`playtest.md`) | go |

Retro: blocked rows 1 (T5, spec gap) · review rounds 9 over 6 PRs, max 3 on T4 · rules amended after planned 1 (REQ-F-015)
```

- A spec that still holds enabler files adds a row: `TRACE enablers docs/spec --feat FEAT-nnn` and `TRACE check docs/spec`. A `high` finding, or any finding on this FEAT's own contracts, blocks; a `medium` one elsewhere is reported only.
- One row per check; `not run: <why>` blocks either status transition. A pending manual/evidence item needs its required approval recorded with who, commit and result; never call it executed. Missing-test follow-ups remain nonblocking.
- The outcome is `validated`, `delivered (release: merge)` or `returned: <the rows, spec PRs, owner questions, clarify, issue or debt it filed>`. Rewrite a returned closure on the next run; never append another.
- Results are measured, with the command; targets and estimates are labeled `planned:` and never fill the Result column.

## Retro numbers

| Number | Counts | Command or source |
|---|---|---|
| Blocked rows | task rows that went blocked at least once | the items' history (issue events or the TASK files' log), or `[BLOCKER]` comments |
| Review rounds | delivery verdicts across the FEAT's PRs, and the most on one PR | the PRs' review records or the loop ledger |
| Rules amended after planned | records changed after the FEAT's `planned` date | `git log -p --since=<planned date> -- <FEAT file>` |
