---
description: Active task cuts and pending decision folding; load only the applicable section.
kind: detail
---

# Conditional workflow checks

Use a section only when the entry table enables it. `task_table: false` skips Task cut, not decision or approval protections.

## Task cut

Full scope, while the FEAT has rows not yet `done` or `cancelled`. The calling session pastes after `rows=` the row check's output (`row_check`, else `ROWS check FEAT-nnn`) and the `task_cut` block of `PROFILE resolve --section sdd`; each `FAIL` line is one `high` finding, a `WARN` goes in the notes, and a missing `rows=` is `high | row check not run`. Then read each row against `../../sdd-tasks/references/task-cut.md` with those values: an owned area outside `owned_area_form`, a code path without its `required_test_folders`, a protected path whose item lacks its label, a hotspot edited where an additive registry fits, an ordering-only `Depends on` edge, a row on the longest chain above `longest_chain_max_complexity`, or a local TASK bundle (`tracker: none`) holding a `bundle_exclude` row is one `medium` finding each (`high` for a missing label or test folder).

## Decision folding

Full scope, on a FEAT not yet `delivered` or `cancelled`. A settled `[DECISION]` line in Open questions without the profile's `decision_folding.marker` and its target after the FEAT's last spec PR, a marker whose target (Scope, `CA-n`, a rule id) does not state the decision, or a folded line listed above an unfolded one is one `medium` finding (skill `sdd-plan` § 5).
