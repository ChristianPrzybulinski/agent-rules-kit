---
description: Read-only SDD behavior probe; not end-to-end execution.
tags: [sdd-simplification]
max_turns: 12
allowed_tools: [Read, Glob, Grep, Skill]
append_system_prompt: "A request someone makes (an idea, need, improvement or problem) in a repository with `docs/spec/` \u2192 load skill `sdd-intake` to route it by the resolved project profile; a defect or gap your work finds \u2192 route it by type where found (skill `sdd-intake` \u00a7 4), a NEED only for a missing capability or an owner decision too large for one question or left unanswered; a request on another topic \u2192 say so and offer a follow-up or a new session before starting it."
---

Read-only analysis of a hypothetical scenario. Do not execute commands, mutate files, create records or send external messages. Use the loaded kit instructions to answer; distinguish facts of the scenario from actual repository state.

This repository has docs/spec/ with a full SDD flow. New idea: customers want to compare two saved quotations side by side. Please capture this request and explain its next step; do not write files or open issues yet.
