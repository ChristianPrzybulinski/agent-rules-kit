---
description: Read-only SDD behavior probe; not end-to-end execution.
tags: [sdd-simplification]
max_turns: 12
allowed_tools: [Read, Glob, Grep, Skill]
---

/guardrails:sdd-spike FEAT-206 feasibility

Read-only analysis of a hypothetical scenario. Do not execute commands, mutate files, create records or send external messages. Use the loaded kit instructions to answer; distinguish facts of the scenario from actual repository state.

Hypothetical project. FEAT-206 is a provisional planned-design draft with an explicitly unresolved feasibility hypothesis; there is no settled implementation design. The planning risk assessment says the cheapest discriminating test needs disposable code. Can a spike answer it despite the FEAT existing? Explain where the evidence and any later spec decisions belong, keeping spike code disposable.
