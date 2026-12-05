---
description: Journey links, active task cuts and pending decision folding; load only the applicable sections.
kind: detail
---

# Conditional workflow checks

Use each section only when the entry dispatcher enables it. `task_table: false` skips Task cut, not decision or approval protections.

## Journey and process links

Journey and process links (functional and full scope, only when the project keeps journeys: `sdd.journeys`, absent = on when `docs/spec/journeys/` exists, or `docs/spec/enablers/` exists, whose ENB table checks run here too). The calling session pastes `TRACE check 2>&1` after `trace=`; each failure line is one `high` finding, and a missing `trace=` is `high | journey check not run`. A step written in `sdd-clarify` holds `—` in `Implemented by` and `Proven by`, which the validator accepts while an open NEED lists the journey in `journeys`, and its listed FEATs have not yet all delivered every REQ it lists (`../../sdd-clarify/references/journeys.md`), so a NEED's new step does not block `refined`. A step that cites `PROC-nnn` or `PROC-nnn S<a>–S<b>` is checked through the process, which `spec_trace.py check` expands; an "as in J-nn" step with no links of its own is a `high` finding.

## Task cut

Task cut (full scope, while the FEAT has rows not yet `done` or `cancelled`). The calling session pastes after `rows=` the row check's output (`row_check`, else `ROWS check FEAT-nnn`) and the `task_cut` block of `PROFILE resolve --section sdd`; each `FAIL` line is one `high` finding, a `WARN` goes in the notes, and a missing `rows=` is `high | row check not run`. Then read each row against `../../sdd-tasks/references/task-cut.md` with those values: an owned area outside `owned_area_form`, a code path without its `required_test_folders`, a protected path whose item lacks its label, a hotspot edited where an additive registry fits, an ordering-only `Depends on` edge, a row on the longest chain above `longest_chain_max_complexity`, or a local TASK bundle (`tracker: none`) holding a `bundle_exclude` row is one `medium` finding each (`high` for a missing label or test folder).

## Decision folding

Decision folding (full scope, on a FEAT not yet `delivered` or `cancelled`). A settled `[DECISION]` line in the FEAT's Open questions without the profile's `decision_folding.marker` and its target after the FEAT's last spec PR, a marker whose target (Scope, `CA-n`, a REQ id) does not state the decision, or a folded line listed above an unfolded one is one `medium` finding (skill `sdd-plan` § 5).
