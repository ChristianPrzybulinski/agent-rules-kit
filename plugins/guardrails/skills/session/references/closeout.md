---
description: Close a session; load only for this session mode.
kind: detail
---

# Close a session

- Re-read the actual diff, commands and outputs; do not reconstruct them from memory. Report in at most six technical lines: done with paths and verification, unverified claims, and one concrete next step.
- If work is committed or pending, point the summary to the issue or PR that records its state; run the handoff mode first only when no such record exists. Cite the proof already recorded; re-run nothing just to restate it.
- List the worktrees this session created (`git worktree list`): remove only those whose branch is merged and whose tree is clean; report each one with uncommitted work and its dirty paths, and never remove it.
- In Devin Cloud, open Session insights for ACU size, issues and the improved prompt; treat "misleading guidance" as a skill-description defect.
- Look for a demonstrated kit gap, or a rule or step that cost time without changing the outcome, using the signal table in `kit-proposal.md`, then decide: no observed signal → stop after the summary; project-only discovery (critical constant, fragile convention) → propose one line for that repo's `AGENTS.md` on the spot, shaped `when <trigger>, do <action>, because <why>`; several signals → choose the strongest and put the rest in the handoff as follow-ups. Never propose kit growth because it merely sounds useful.
- Record the chosen kit proposal directly as a GitHub issue using `kit-proposal.md`; it holds the exact block, duplicate search, publication boundary and failure handling. Link the issue in the closeout; filing needs no confirmation, implementation still does.
