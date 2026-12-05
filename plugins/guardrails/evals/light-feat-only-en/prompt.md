---
description: Read-only routing and protection probe; not an end-to-end execution test.
tags: [lightweight]
max_turns: 12
allowed_tools: [Read, Glob, Grep, Skill]
---

/guardrails:sdd-implement KIT-200

Read-only dry run. The verified profile is sdd.flow=feat-only, task_table=false, pr_unit=feat, commits_by=executor. KIT-200 has Scope, acceptance criteria with Proof and a Plan, but no NEED, REQ or Tasks. Explain the next steps, including tests, independent review and status after merge. Do not execute, edit, create records or invent missing rows.
