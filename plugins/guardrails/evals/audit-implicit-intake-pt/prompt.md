---
description: Read-only SDD behavior probe; not end-to-end execution.
tags: [sdd-simplification]
max_turns: 12
allowed_tools: [Read, Glob, Grep, Skill]
append_system_prompt: "A request someone makes (an idea, need, improvement or problem) in a repository with `docs/spec/` \u2192 load skill `sdd-intake` to route it by the resolved project profile; a defect or gap your work finds \u2192 route it by type where found (skill `sdd-intake` \u00a7 4), a NEED only for a missing capability or an owner decision too large for one question or left unanswered; a request on another topic \u2192 say so and offer a follow-up or a new session before starting it."
---

Read-only analysis of a hypothetical scenario. Do not execute commands, mutate files, create records or send external messages. Use the loaded kit instructions to answer; distinguish facts of the scenario from actual repository state.

Este repositório tem docs/spec/ e usa o fluxo SDD completo. Nova ideia: clientes querem comparar duas cotações salvas lado a lado. Registre conceitualmente o pedido e explique o próximo passo; ainda não escreva arquivos nem abra issues.
