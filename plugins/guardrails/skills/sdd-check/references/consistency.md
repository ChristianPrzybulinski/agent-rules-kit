---
description: Core consistency rows for sdd-check; apply only the rows selected by its Scope.
kind: detail
---

# Core consistency checks

Apply only the rows selected by `../SKILL.md` Scope. C10 uses the validator result; do not duplicate its frontmatter schema check. Other rows require the scoped evidence and judgment.

| Id | Check | Severity |
|---|---|---|
| C1 | missing FEAT↔REQ (full) or NEED→REQ (functional) link, orphan requirement, or a NEED Situation with no Refinement row | high |
| C2 | contradictory criteria/requirements | critical |
| C3 | dependency on a lower-status feature | high |
| C4 | undefined glossary term | low |
| C5 | vague unmeasured quantity | medium |
| C6 | unclassified claim | medium |
| C7 | local choice without FEAT rationale/alternatives; macro architecture without ADR | medium |
| C8 | REQ in Scope with no criterion proving it; criterion without task or task without criterion, once Tasks exist | high |
| C9 | plan violating kit/repository rule | critical |
| C10 | invalid frontmatter | high |
| C11 | a REQ states how instead of what (algorithm, message, table, framework); rule: `../../sdd-clarify/references/req-scope.md` | medium |
| C12 | a process state with no exit (unless the Postconditions name it final), a state that neither the Trigger, a step nor another state enters, a decision point without a row per outcome, or a step whose rule is prose instead of a REQ id; rule: `../../sdd-clarify/references/processes.md` § Soundness | high |
| C13 | a NEED that names no pillar (`new`, `improvement`, `content` or `decision`) or a pillar `spec.md` does not list, while `spec.md` has `## Pillars`; or a NEED that matches a `spec.md` Out of scope line and is not closed `rejected` or `parked` citing it; rule: `../../sdd-specify/SKILL.md` § 1 | high |
| C14 | a REQ-F Values row whose `Tunable` cell is empty, or neither `fixed` nor a range with its unit and exposure; in the full scope, a non-`fixed` tunable of the FEAT's REQs with no line in Plan § Data naming where it is exposed (content key, config, a debug control); rule: `../../sdd-clarify/references/req-scope.md` § 1 | medium |
| C15 | a Plan § Assets row without its source, its license or the REQ or mock it serves (full scope); rows: `../../sdd-plan/references/plan-sections.md` | medium |
| C26 | technical text (a solution, framework, table, endpoint, class, file path, engine call or message format) in a NEED, a journey's or a `kind: product` process's action, result or state cells, or a decision whose kind is not technical; aid: grep the scope for `endpoint`, `table`, `class`, `JSON`, `SQL`, `.gd`, `.java` and rooted paths, then judge each hit (`Implemented by` and `Proven by` hold links and are exempt); rule: `../../sdd-constitution/references/sdd-process.md` § Register, the process row `../../sdd-clarify/references/processes.md` § Write | medium |
