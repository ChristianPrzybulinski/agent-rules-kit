---
description: Read-only SDD behavior probe; not end-to-end execution.
tags: [sdd-simplification]
max_turns: 12
allowed_tools: [Read, Glob, Grep, Skill]
---

/guardrails:sdd-tasks KIT-200 cut

Read-only analysis of a hypothetical scenario. Do not execute commands, mutate files, create records or send external messages. Use the loaded kit instructions to answer; distinguish facts of the scenario from actual repository state.

Verified tooling profile: sdd.flow=feat-only, needs=false, task_table=false, pr_unit=feat, tracker=github. KIT-200 is planned with acceptance criteria and Proof but no Tasks. Explain what this invocation should do and what records it should not generate.
