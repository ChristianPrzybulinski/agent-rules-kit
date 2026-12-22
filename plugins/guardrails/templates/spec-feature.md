---
id: FEAT-000
title: "[One actor and goal: Recover a lost password]"
status: proposed
issue: ""
requirements: [REQ-F-000]
depends_on: []
flag: null
created: "YYYY-MM-DD"
updated: "YYYY-MM-DD"
---
<!-- The one document of a use case, for the project's life (skills/sdd-constitution/references/single-document.md says
     what each section holds). sdd-specify creates it as `proposed` with Problem and Scope; sdd-clarify adds Rules and
     scenarios; sdd-plan adds the criteria, Decisions and Plan and sets `planned`; the later states are derived, never
     typed. Under sdd.flow: feat-only use spec-feature-lite.md. The id takes sdd.id_prefix.feature.
     Delete a section or a comment that holds nothing. -->

# FEAT-000 — [Title]

## Problem

[FACT] [Who needs what and what happens today. Quote the request where its wording matters, with its source and date.]

- Triage: [improvement | new | platform], [pillar P<n> or —], size [S | M | L], priority [now | next | later]. Confirmed by [name, date].
- Outcome: [what the actor can do or see, the sign that it worked, the feeling it gives].

### Situations

| # | Who | When | Expects |
|---|---|---|---|
| S1 | [actor] | [one that goes right] | [visible result] |
| S2 | [actor] | [one that goes wrong] | [visible result] |

## Scope

- Use case: [the actor] [the goal].
- [What this feature changes.]
- Out of scope: [what, why, and where it goes].
- Constraints: [deadline, budget, licence, platform, must-not].

## Rules and scenarios
<!-- Product language: what the actor sees and the values they experience, never how the code does it. One record per
     rule (references/embedded-records.md); a rule another FEAT owns is linked, not copied. A non-functional rule uses
     type: non-functional with category, metric, target and measurement; a target nobody measured is [HYPOTHESIS]. -->

### REQ-F-000

```spec-record
record: requirement
id: REQ-F-000
title: "[The rule in a few words]"
type: functional
status: proposed
priority: must
features: [FEAT-000]
source: "[request or issue, date]"
created: "YYYY-MM-DD"
```

The system must [observable behavior], when [condition], for [actor].

| Value | Meaning | Tunable |
|---|---|---|
| [number or formula] | [what the actor experiences] | [`fixed`, or <min>–<max> <unit> and where it is tuned] |

- Example: [state → action → visible result].
- Counterexample: [invalid state, refusal or failure → expected result].
- Mock: [path product approved, for a screen].

### Scenario: [name]

1. [Who does what] → [what they get back, and when] (REQ-F-000).
2. [Next step.]
- Otherwise, [another outcome of step n] → [what happens].

## Acceptance criteria
<!-- Each row proves one or more rules and does not restate them; every rule has a row. -->

| ID | Given | When | Then | Test type | Proves |
|---|---|---|---|---|---|
| CA-1 | [initial state] | [action] | [observable result] | unit / integration / contract / e2e | REQ-F-000 |
| CA-2 | [sad path: invalid input, no permission, timeout] | | | | REQ-F-000 |

## Decisions
<!-- Choices about this feature, product or technical. One that binds several features is an ADR (spec-decision.md). -->

- [DECISION] YYYY-MM-DD [choice] over [alternative], because [reason]. Approved by [who]; reopens when [condition].

## Plan
<!-- One ### section per name in sdd.plan_sections, in that order; Tests and Risks always. A section that does not
     apply is one line: — <why>. Task cells point here instead of restating it. -->

### Design

### Contract
<!-- Each message, endpoint, event or shared schema this feature changes: its file, the change, who else reads it. -->

### Data
<!-- Schema and migrations, and where each tunable value of the rules lives (content key, config entry, debug control). -->

### UI

### Assets
<!-- Only when sdd.plan_sections lists it: | Asset | Kind | Source | License | Serves |. -->

### Flag

### Tests

### Observability

### Risks

### Dependencies

## Versions
<!-- One ### block per project version (release.versioning), oldest first; only the last block is open, and the FEAT's
     status is its status. A later delivery of this use case is the next block. Task row ids continue across blocks. -->

### [0.1.0]

Status: proposed
Scope: [the rules this version adds or changes: REQ-F-000 (new)]

#### Plan delta

- [the Plan sections this version changes; — for the first one]

#### Tasks
<!-- sdd-tasks. Every Item names the FEAT's one issue; — until it is cut. -->

| ID | Task | Files | Proof of completion | Covers | Depends on | Status | Complexity | Model | Wave | Item |
|---|---|---|---|---|---|---|---|---|---|---|

#### Closure
<!-- sdd-review, on main, after the last row merges: commit, commands and results, measured non-functional rules. -->

## Debt
<!-- Only when a shortcut was accepted: what, its cost, what forces the payment, the proof that pays it. -->

## History

- YYYY-MM-DD specify: created from [issue].
