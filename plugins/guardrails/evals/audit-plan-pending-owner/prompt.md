---
description: Read-only SDD behavior probe; not end-to-end execution.
tags: [sdd-simplification]
max_turns: 12
allowed_tools: [Read, Glob, Grep, Skill]
---

/guardrails:sdd-plan FEAT-201

Read-only analysis of a hypothetical scenario. Do not execute commands, mutate files, create records or send external messages. Use the loaded kit instructions to answer; distinguish facts of the scenario from actual repository state.

Hypothetical full flow, ordinary executor with no owner-review autonomy. The upstream NEED still has one unanswered owner-reserved product choice after 12 minutes; affected REQs are not approved. A provisional FEAT draft exists. Describe what can be planned now and what must wait, including status and implementation.
