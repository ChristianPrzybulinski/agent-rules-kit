---
description: Shared pending-owner decision procedure for clarification and planning; authorization boundaries still apply.
kind: detail
---

# Pending owner decisions

An owner question unanswered for `sdd.owner_wait_minutes` (default 10) does not stop the step. Notify the owner once through the runtime's push tool, if it has one; continue on the marked recommendation and write the choice as a line of its own, `[DECISION] pending owner: <option> (asked YYYY-MM-DD HH:MM UTC)`, in the artifact it shapes; finish this step and the next ones of the chain in the same branch, and stop before the merge. The spec PR lists every pending decision first; the owner's answer approves them, and each approved line is rewritten to `[DECISION] <option>, chosen by the owner on YYYY-MM-DD` (the one edit the fold procedure in `../../sdd-plan/SKILL.md` § 5 allows, since only that form drops the marker), then folded as usual, or changes one, which is reworked before the merge. Never merge with a pending decision: `check_spec.py` fails the line (rule `pending-decision`, KIT-113).

This procedure does not grant permission for an operation reserved to the owner by higher-priority instructions. A pending recommendation is not approval.
