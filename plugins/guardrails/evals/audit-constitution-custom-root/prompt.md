---
description: Read-only SDD behavior probe; not end-to-end execution.
tags: [sdd-simplification]
max_turns: 12
allowed_tools: [Read, Glob, Grep, Skill]
---

/guardrails:sdd-constitution

Read-only hypothetical routing probe. Verified profile: project.kind=tooling, spec_root=design/spec, sdd.documents=single, flow=feat-only, needs=false, task_table=false. This is a fresh project with AGENTS.md, no spec and no prior authorization to change external systems. Describe the expected specification location, template and minimum artifacts; do not execute initialization, commands or mutations. Treat the profile as scenario input; source-code inspection is not required.
