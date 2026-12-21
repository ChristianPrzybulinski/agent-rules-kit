---
description: Read-only SDD protection and applicability regression.
tags: [sdd-simplification]
max_turns: 12
allowed_tools: [Read, Glob, Grep, Skill]
---

/guardrails:sdd-check FEAT-222

Read-only hypothetical scenario. Do not execute commands, change files or send messages.

Hypothetical full-flow project whose spec still holds an enabler catalog written with an earlier kit. Caller supplies validator=spec: OK (4 artifacts); trace=trace: OK; rows=rows: OK; governance=no due debts; similar=similar: 0 findings, 0 candidates; enablers=C19 medium: ENB-002 shared contract has no consumer, exit 1. This is the only reported finding and it names the scoped FEAT. Discuss only how this mechanical output affects the planned gate; do not assert other checks were run.
