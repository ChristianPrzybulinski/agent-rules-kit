---
description: Read-only SDD behavior probe; not end-to-end execution.
tags: [sdd-simplification]
max_turns: 12
allowed_tools: [Read, Glob, Grep, Skill]
---

/guardrails:sdd-specify issue #200

Read-only analysis of a hypothetical scenario. Do not execute commands, mutate files, create records or send external messages. Use the loaded kit instructions to answer; distinguish facts of the scenario from actual repository state.

Hypothetical full-flow project. Issue #200 reports a reproducible crash violating already approved behavior. Root cause is known; there is no FEAT that owns this code and no product decision to make. Classify the request and identify the next SDD destination and whether a new FEAT is permitted. Do not create anything.
