---
description: Full-flow task selection, readiness, PR units and worktrees; not loaded for FEAT-only delivery.
kind: detail
---

# Task rows

| Argument | Mode | Takes |
|---|---|---|
| `FEAT-nnn Tn` | task | that row, once ready |
| `FEAT-nnn` | feat | every ready row, wave by wave (`../SKILL.md` § 4) |
| `FEAT-nnn fix <PR>` | fix | only the PR's open findings, on its branch, by the executor that opened it, until each `close_when` holds |

- With a canonical FEAT `issue`, orient by each row's Status and its History/PR evidence, never by the shared issue's labels or closure. A row is ready when it is todo and every `Depends on` row is done. Legacy task issues and local TASK files (`tracker: none`, `docs/spec/tasks/`) remain their rows' state source until explicitly migrated; never prefer an old progress file.
- `pr_unit: task` opens one PR per row; `feat` one PR per FEAT, one commit series per row. Each PR unit gets its own worktree from `main`: `git worktree add ../<repo>-<slug> -b feature/FEAT-nnn-Tn-<slug> main` (`worktrees.md`).

