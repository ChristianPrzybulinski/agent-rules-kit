---
description: FEAT-only mapping to the shared implementation cycle, with no invented task rows or closure stages.
kind: detail
---

# FEAT-only implementation

Use the authorized FEAT's Scope, acceptance criteria with Proof, Plan and Decisions as one delivery item. Where `sdd.record_when` permits no FEAT, the request/issue supplies these; do not fabricate a record.

Run `../SKILL.md` §§ 2–3 and § 5's documentation and safety duties: item means this delivery, Files means its scope, Proof means its acceptance commands. Keep Red/Green/Refactor, self-check, independent review, evals, visual approval, secrets, `commits_by` and all gates. Replace only row status bookkeeping: record a blocker or PR on the issue. Use `worktrees.md`; fix mode stays on the existing PR branch.

Skip § 4's waves, readiness tables and task transitions. One PR closes this feature's issue. Record it on the FEAT if present; `TRACE sync-status` derives status from the PR. Never use `mark-done`, set status by hand or require `sdd-review` closure. Never merge your own PR; completion still waits for required gates and merge.
