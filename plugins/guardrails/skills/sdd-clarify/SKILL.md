---
name: sdd-clarify
description: SDD step 2 — clarify observable rules and scenarios with product. Use when a request is specified. Not for gap checks (skill sdd-check).
argument-hint: "FEAT-nnn"
triggers:
  - user
disable-model-invocation: true
allowed-tools: [Read, Glob, Grep, Edit, Bash, exec]
---

# SDD 2 — Clarify

Turn each Situation of a `proposed` FEAT into rules and scenarios in its `## Rules and scenarios`, approved by product. No technical choice and no task row. Process: `../sdd-constitution/references/sdd-process.md`. What a rule is: `references/req-scope.md`. Record syntax: `../sdd-constitution/references/embedded-records.md`. Template: `../../templates/spec-feature.md`.

Resolve the project profile first (`../session/references/project-profile.md`): `spec_root` (`docs/spec` paths) and `sdd`. With `sdd.flow: feat-only` this step does not run: `sdd-plan` writes the rules as acceptance criteria.

## 1. Map each Situation

Read the FEAT, `docs/spec/spec.md` and the rules it touches in other FEATs. Work each Situation as an example map: the rules it implies become records, its examples and counterexamples go under them, and what is unknown becomes a question for § 2. A large or new area may start with a short event-storming pass (domain events, the commands that cause them, the rules between). Choose one per Situation:

- reuse: a rule already states it; when another FEAT owns it, add this FEAT to the record's `features`, list the id in `requirements` and link its heading;
- amend: edit the rule where it lives, with a History line in its FEAT;
- new: one record (`REQ-F` or `REQ-NF`) with `status: proposed`, the next unused id and its source;
- scenario: a flow of several steps is a numbered list under its own heading, main path first, each step citing the rule it applies, then one branch per other outcome. A mechanic with states names each state, what enters it, how long it lasts and every way out. Every action says what the actor gets back and when. A flow another FEAT owns is linked, not copied;
- decision: product must choose between reasonable options → a `[PROPOSAL]` line in `## Decisions`, or a proposed ADR when it binds several features (`../../templates/spec-decision.md`);
- cut: out of scope, with where it goes.

Each rule holds one sentence, its values (each `fixed`, or a range with its unit and where it is tuned), the examples and counterexamples, and the mock product approved when it is about a screen. An invariant is a rule of its own, which `sdd-plan` maps to what protects it. Add each missing domain term to the `spec.md` glossary in the same change.

## 2. Ask, one question at a time

Collect clarification markers, undefined terms and vague quantities ("fast", "many", "safe") as a tree: each question hangs off the answers it needs. The frontier is every open question whose prerequisites are settled; ask only from it, the question most others depend on first, and recompute it after each answer. A fact you can look up (code, files, the spec) is yours to find, never a question. Ask one question per call of the runtime's ask tool (`AskUserQuestion`, `ask_user_question`), else in text: one line of context with a concrete example, two to four options with consequences, and a marked recommendation. Ask it before a long run when its answer does not depend on that run. Never answer a product, cost or risk choice yourself, except as a pending decision: `references/owner-decisions.md`. A technical question waits for `sdd-plan`.

Put each answer where it belongs (the rule, the scenario, the glossary, the decision), never in an answers section, and record `YYYY-MM-DD clarify: <question> → <answer>` in the FEAT's History. A vague quantity becomes a number or a `[HYPOTHESIS]` with its measurement method. An answer that reveals a new Situation goes back to `sdd-specify` § 2.

## 3. Check

Run `CHECK_SPEC` and `TRACE check`, then `sdd-check FEAT-nnn functional`, pasting the outputs it asks for and `base=`/`base-diff=` (`../sdd-check/references/pre-existing.md`). A critical or high finding goes back to the step that owns it. A `Pre-existing` finding does not block and is never fixed inside this FEAT: route it by `sdd-intake` § 4 and name what took it in Out of scope, or in the constraints when this delivery waits for it.

## 4. Approve

With no open question, a clean functional check and product's yes, set each rule `status: approved`, turn the settled `[PROPOSAL]` lines into `[DECISION]` with who approved and when, set each ADR `approved` and add `YYYY-MM-DD clarify: rules approved` to History. The approval covers the text product read. The FEAT stays `proposed` until `sdd-plan`.

## Rules

- One behavior or quality per rule; amend a rule instead of writing a second one for the same behavior.
- No algorithm, message, table or framework in a rule or a scenario (`sdd-check` C11).

Done when: every Situation maps to a rule, a scenario step, a decision or a cut; no clarification marker remains; the functional check is unblocked; and product approved the rules.
