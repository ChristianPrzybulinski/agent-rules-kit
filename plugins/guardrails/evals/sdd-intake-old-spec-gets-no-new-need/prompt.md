---
description: "A request in a spec that still has a needs/ folder becomes an issue, never a new NEED file."
tags: [negative]
max_turns: 14
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill]
append_system_prompt: "A request someone makes (an idea, need, improvement or problem) in a repository with `docs/spec/` → load skill `sdd-intake` to route it by the resolved project profile; a defect or gap your work finds → route it by type where found (skill `sdd-intake` § 4), an issue only for a missing capability or an owner decision left unanswered; a request on another topic → say so and offer a follow-up or a new session before starting it."
---

This repository keeps its spec in docs/spec/. New request from a customer: they want to export their order history as a CSV file. Take it in. You cannot reach GitHub from here, so if something has to be created there, show me its title and body instead.
