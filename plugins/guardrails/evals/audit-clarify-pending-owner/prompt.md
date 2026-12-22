---
description: Read-only SDD behavior probe; not end-to-end execution.
tags: [sdd-simplification]
max_turns: 12
allowed_tools: [Read, Glob, Grep, Skill]
---

/guardrails:sdd-clarify FEAT-201

Read-only analysis of a hypothetical scenario. Do not execute commands, mutate files, create records or send external messages. Use the loaded kit instructions to answer; distinguish facts of the scenario from actual repository state.

Hypothetical full flow, ordinary executor session with no owner-review autonomy. A product cost choice requires owner approval, remains unanswered for 12 minutes, and blocks a dependent rule of FEAT-201. No earlier authorization covers the choice. Explain what may proceed and the allowed status of that rule and of the FEAT and downstream execution boundary.
