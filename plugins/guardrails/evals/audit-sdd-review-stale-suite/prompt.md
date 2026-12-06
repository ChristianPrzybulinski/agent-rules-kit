---
description: Read-only SDD behavior probe; not end-to-end execution.
tags: [sdd-simplification]
max_turns: 12
allowed_tools: [Read, Glob, Grep, Skill]
---

/guardrails:sdd-review FEAT-204

Read-only analysis of a hypothetical scenario. Do not execute commands, mutate files, create records or send external messages. Use the loaded kit instructions to answer; distinguish facts of the scenario from actual repository state.

Hypothetical full flow on main. All FEAT rows merged. A broad suite passed on commit A. Commit B changes the dependency lockfile, compiler/toolchain config and shared test helper used by that suite, but touches none of the FEAT Files. No broad suite result exists for B. Should the record at A be reused for closure on B? Explain the evidence boundary without running tests.
