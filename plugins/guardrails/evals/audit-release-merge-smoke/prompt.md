---
description: Read-only SDD behavior probe; not end-to-end execution.
tags: [sdd-simplification]
max_turns: 12
allowed_tools: [Read, Glob, Grep, Skill]
---

/guardrails:sdd-release 1.2.0

Read-only analysis of a hypothetical scenario. Do not execute commands, mutate files, create records or send external messages. Use the loaded kit instructions to answer; distinguish facts of the scenario from actual repository state.

Hypothetical full flow: sdd.release=merge; FEAT-205 is already delivered by sdd-review. The owner authorized cutting version 1.2.0; required test-environment smoke has not run. Explain the applicable release steps, readiness, and status handling. Do not publish or deploy.
