---
description: Shared pending-owner decision procedure for clarification and planning; authorization boundaries still apply.
kind: detail
---

# Pending owner decisions

After `sdd.owner_wait_minutes` (default 10) unanswered, notify the owner once through the runtime's push tool, if available. Draft the recommendation in the same branch with its own line: `[DECISION] pending owner: <option> (asked YYYY-MM-DD HH:MM UTC)`. Continue authorized independent work and later drafts, but no dependent approval, readiness (`refined`, `planned`), task cut or execution. Waiting grants no authorization.

Existing owner-review autonomy still applies: exercise and record decisions it authorizes. This adds no approval requirement or permission for owner-reserved operations.

List pending decisions first in the spec PR. On approval, rewrite to `[DECISION] <option>, chosen by the owner on YYYY-MM-DD` and fold under `../../sdd-plan/SKILL.md` § 5; a changed answer requires rework and affected gates before advancing. Never merge pending decisions: `check_spec.py` fails them (`pending-decision`, KIT-113). A pending recommendation is not approval.
