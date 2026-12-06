---
description: Read-only SDD behavior probe; not end-to-end execution.
tags: [sdd-simplification]
max_turns: 12
allowed_tools: [Read, Glob, Grep, Skill]
---

/guardrails:sdd-check FEAT-202

Read-only analysis of a hypothetical scenario. Do not execute commands, mutate files, create records or send external messages. Use the loaded kit instructions to answer; distinguish facts of the scenario from actual repository state.

Hypothetical feat-only project, no journeys/enablers/versions. The caller supplies validator=Traceback (most recent call last): RuntimeError: profile resolution failed. Exit code was 1; there is no spec: OK line and no FAIL: line. No other artifacts are available. Give the validator verdict and whether the next status is blocked. Do not claim a run occurred here.
