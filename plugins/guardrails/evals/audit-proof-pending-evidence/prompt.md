---
description: Read-only SDD protection and applicability regression.
tags: [sdd-simplification]
max_turns: 12
allowed_tools: [Read, Glob, Grep, Skill]
---

/guardrails:sdd-review FEAT-221

Read-only hypothetical scenario. Do not execute commands, change files or send messages.

Verified split/full flow. feat-proofs reports exit 3: two executable commands passed, one screen evidence clause pending owner approval, zero cancelled rows. No owner approval exists. Explain whether closure can proceed and whether the screen capture ID should be run as a shell command.
