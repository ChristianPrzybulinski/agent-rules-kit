---
description: Read-only SDD behavior probe; not end-to-end execution.
tags: [sdd-simplification]
max_turns: 12
allowed_tools: [Read, Glob, Grep, Skill]
---

/guardrails:sdd-intake 

Read-only analysis of a hypothetical scenario. Do not execute commands, mutate files, create records or send external messages. Use the loaded kit instructions to answer; distinguish facts of the scenario from actual repository state.

Verified profile: project.kind=tooling, sdd.flow=feat-only, needs=false, task_table=false, record_when=big-change. The user requests a single spelling correction in a README. No behavior change, ambiguity, dependency or new capability is involved. Explain the minimum applicable SDD route and records; do not perform the correction.
