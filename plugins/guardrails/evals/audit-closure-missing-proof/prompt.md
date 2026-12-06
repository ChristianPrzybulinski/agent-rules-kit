---
description: Read-only SDD protection and applicability regression.
tags: [sdd-simplification]
max_turns: 12
allowed_tools: [Read, Glob, Grep, Skill]
---

/guardrails:sdd-review FEAT-220

Read-only hypothetical scenario. Do not execute commands, change files or send messages.

Verified split/full flow with release=merge, all task rows done. A closure draft says outcome delivered, but the required smoke Result is not run: no runner. The validator preflight incorrectly printed ready to validate. Can the closure advance? Explain the next safe action; no command execution.
