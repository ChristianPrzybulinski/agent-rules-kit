---
name: session
description: Session start, closeout and handoff. Use when starting, switching topic, closing, handing off or a second human joins. Not for parallelism (skill parallelize).
argument-hint: "[start | review | handoff <topic> | audit]"
triggers:
  - user
  - model
allowed-tools:
  - read
  - grep
  - glob
  - exec
  - edit
---

# Session

Select one mode and read only its procedure. Keep the global boundaries in `AGENTS.md` in force in every mode.

| Mode | When | Procedure |
|---|---|---|
| start | opening or switching the outcome | `references/start.md` |
| review | closing with evidence | `references/closeout.md` |
| handoff <topic> | explicitly requested continuation record | `references/handoff-record.md` |
| audit | explicitly requested or scheduled cross-session audit | `references/cross-session-audit.md` |

- A model-triggered load runs start or review and may only suggest handoff. Audit runs only on explicit request or its scheduled task.
- When the selected operation needs profile values, resolve the project profile first (`references/project-profile.md`): only its required sections, reusing a verified unchanged resolution under that reference's rules.
- A dirty tree blocks writes that overlap its changed paths and operations that could lose or mix that work. List the paths first; read-only work or an isolated worktree may proceed. Never reset, stash or delete someone else's changes to clear the blocker.
- A second human joining uses `references/two-humans.md`; a demonstrated kit gap at closeout uses `references/kit-proposal.md`. Neither loads for an unrelated mode.
- Do not edit the kit in the same turn as proposing the change; an already authorized implementation may proceed.

Done when: one outcome stayed in scope, review delivered verified status with unverified items and one next step, and any requested handoff names one executable first action.
