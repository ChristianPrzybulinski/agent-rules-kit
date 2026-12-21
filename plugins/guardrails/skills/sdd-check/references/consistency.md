---
description: Core consistency rows for sdd-check; apply only the rows selected by its Scope.
kind: detail
---

# Core consistency checks

Apply only the rows `../SKILL.md` Scope selects. C10 uses the validator result; do not repeat its schema check.

| Id | Check | Severity |
|---|---|---|
| C1 | a Situation with no rule, scenario, decision or cut; a rule its FEAT's `requirements` omits or whose `features` misses a FEAT that uses it | high |
| C2 | contradictory criteria or rules, in one FEAT or between FEATs | critical |
| C3 | dependency on a lower-status feature | high |
| C4 | undefined glossary term | low |
| C5 | vague unmeasured quantity | medium |
| C6 | unclassified claim | medium |
| C7 | a local choice without its reason and alternative; an architecture choice that binds several features without an ADR | medium |
| C8 | a rule in Scope with no criterion proving it; once Tasks exist, a criterion without a task or a task without a criterion | high |
| C9 | plan violating a kit or repository rule | critical |
| C10 | invalid frontmatter or record | high |
| C11 | a rule states how instead of what (algorithm, message, table, framework): `../../sdd-clarify/references/req-scope.md` | medium |
| C12 | a scenario state nothing enters or with no way out, a decision point without a branch per outcome, or a step whose rule is prose instead of a cited rule: `../../sdd-clarify/SKILL.md` § 1 | high |
| C13 | with `## Pillars` in `spec.md`, a `new`, `improvement`, `content` or `decision` FEAT that names no pillar or one not listed; or a FEAT that matches an Out of scope line: `../../sdd-specify/SKILL.md` § 1 | high |
| C14 | a value whose `Tunable` cell is empty, or neither `fixed` nor a range with its unit and where it is tuned; in the full scope, a tunable value with no line in Plan § Data: `../../sdd-clarify/references/req-scope.md` § 1 | medium |
| C15 | a Plan § Assets row without its source, its license or what it serves: `../../sdd-plan/references/plan-sections.md` | medium |
| C26 | technical text (a framework, table, endpoint, class, file path, engine call or message format) in Problem, Scope, a scenario or a product decision: `../../sdd-constitution/references/sdd-process.md` § Register | medium |
