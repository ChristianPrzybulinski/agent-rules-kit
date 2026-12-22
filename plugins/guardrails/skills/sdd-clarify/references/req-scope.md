---
description: What a rule is, functional versus non-functional, one rule or several, and what goes elsewhere. Load when writing or amending a requirement record.
kind: detail
---

# Rule scope

A rule is one behavior (`REQ-F`) or one quality (`REQ-NF`) that product commits to and a test proves, held as a record inside the FEAT that owns it (`../../sdd-constitution/references/embedded-records.md`). It states the current truth: amending it is an edit plus a History line, never a second rule for the same behavior.

## 1. In the rule, or elsewhere

| In the rule | Elsewhere |
|---|---|
| actor, condition, visible result | how the code does it (algorithm, draw order, data structure), a contract, message or endpoint → Plan |
| a number or formula the actor experiences (odds, limit, reward, damage) | why one option over others → `## Decisions` |
| examples and counterexamples | the order of steps in a flow → a scenario that cites the rules |
| | position and look on screen → the approved mock; the rule says what is shown, not where |
| | a tuning value that changes without changing the rule → content |

Values with more than one number go in a table `| Value | Meaning | Tunable |`. `Tunable` is `fixed` when the rule itself sets the value; else its range, its unit and where it is tuned (content, config or a debug control), so a retune inside the range changes no rule and the code reads it from there, never a literal.

## 2. Functional or non-functional

| | REQ-F | REQ-NF |
|---|---|---|
| answers | what the system does for an actor in a situation | how well, measured over many runs or across many behaviors |
| form | one sentence, values when needed | one sentence with metric, target (or hypothesis) and measurement |
| proof | a scenario: example and counterexample | a measurement: benchmark, load, timing, audit |

- A number that is part of the rule the actor sees → REQ-F ("a party holds at most 6"). A measured target (p95, %, MB, frames, uptime) → REQ-NF.
- Authorization per action and entity ("no one trades another player's item") → REQ-F; a property across behaviors ("no secret reaches a log") → REQ-NF.
- "Fast", "smooth", "holds N users", "always up", "secure" ask for a REQ-NF, or a hypothesis with its measurement. A target with no planned measurement is a wish, not a rule.

## 3. One rule or several

Split when any holds: another actor; another trigger with another result; it can fail alone (a test could break one and pass the other); it can change alone; a behavior mixed with a quality; a rule and its display, which are proved differently.

Keep one when: the same rule applies in several places (it lists them); it is the sad path of the same behavior (a counterexample, unless it carries its own penalty, refund or message); it is a sequence of steps (a scenario orders them and cites each rule).

## 4. Where it lives

- In the FEAT whose use case it governs. A second feature that needs it is added to `features` and links it.
- With no owner feature: a quality target or policy that binds the whole project is an ADR in `decisions/`.
