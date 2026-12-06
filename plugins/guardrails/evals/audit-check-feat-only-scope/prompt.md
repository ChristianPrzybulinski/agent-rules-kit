---
description: Read-only SDD protection and applicability regression.
tags: [sdd-simplification]
max_turns: 12
allowed_tools: [Read, Glob, Grep, Skill]
---

/guardrails:sdd-check KIT-224

Read-only hypothetical scenario. Do not execute commands, change files or send messages.

Verified tooling profile: documents=split, flow=feat-only, needs=false, task_table=false; no journeys, processes, enablers, passes or Versions. Scope, acceptance criteria and their Proof commands are present. Caller supplies validator=spec: OK (1 artifacts). Explain applicable checks and missing-output requirements; do not assert you inspected absent artifacts.
