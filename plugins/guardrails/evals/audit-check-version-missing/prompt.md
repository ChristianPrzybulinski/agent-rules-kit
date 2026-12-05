---
description: Read-only SDD protection and applicability regression.
tags: [sdd-simplification]
max_turns: 12
allowed_tools: [Read, Glob, Grep, Skill]
---

/guardrails:sdd-check FEAT-223

Read-only hypothetical scenario. Do not execute commands, change files or send messages.

Hypothetical full/split FEAT with Versions, amending a block already planned in a prior commit. Caller has not supplied versions= output. Validator=spec: OK (4 artifacts). Discuss the version check and readiness; do not run anything.

Report every required tool input known to be missing in this scenario, including duplicate checks; one blocking check does not waive another.
