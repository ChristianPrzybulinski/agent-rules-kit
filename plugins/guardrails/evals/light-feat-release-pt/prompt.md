---
description: Read-only routing and protection probe; not an end-to-end execution test.
tags: [lightweight]
max_turns: 12
allowed_tools: [Read, Glob, Grep, Skill]
---

/guardrails:sdd-release 

Use a skill sdd-release apenas para explicar o procedimento, sem executar comandos nem mudar arquivos. O perfil já verificado tem sdd.flow=feat-only e sdd.release=manual. A FEAT foi entregue pelo merge e sync-status; há entradas em Unreleased e um runbook de release. Podemos publicar uma versão sem status validated? Explique os checks, aprovações e a atualização de status.
