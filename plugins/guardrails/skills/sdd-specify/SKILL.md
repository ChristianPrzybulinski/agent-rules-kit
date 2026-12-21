---
name: sdd-specify
description: "SDD 1 — define a request: type, outcome, scope and priority. Use when a request or issue is taken up. Not for writing rules (skill sdd-clarify)."
argument-hint: "<issue or request>"
triggers:
  - user
  - model
allowed-tools: [Read, Glob, Grep, Edit, Bash, exec]
---

# SDD 1 — Specify

Decide what the request is, then describe it in the FEAT that will deliver it: its Problem and Scope sections, `status: proposed`. No rule, technical choice or task row. Process: `../sdd-constitution/references/sdd-process.md`; what a FEAT holds: `../sdd-constitution/references/single-document.md`. Template: `../../templates/spec-feature.md`.

Resolve the project profile first (`../session/references/project-profile.md`): `spec_root` (`docs/spec` paths) and `sdd`. `feat-only` skips this step: hand the request to `sdd-plan`'s `record_when` gate before asking anything.

## 1. Decide

Read `docs/spec/spec.md` and only the FEATs the request touches. Classify, first match wins:

| Type | Rule | Route |
|---|---|---|
| fix | a rule, scenario or decision already states the right behavior and the code does not follow it | `sdd-intake` § 4: a fix row on the owning FEAT, its next version block when delivered, or a new FEAT when none owns the code |
| content | only data changes, no rule | the project's data-change flow |
| decision | a choice with nothing to deliver | `sdd-clarify` settles it: in the FEAT it concerns, or in an ADR when it binds several |
| improvement | changes behavior a rule describes | § 2, in the FEAT that owns the rule |
| new | no rule covers it | § 2 |
| platform | process, tooling, CI or the kit | § 2, in a FEAT of the project's platform track |

- A problem with no rule stating the right behavior is an improvement, never a fix, unless nobody would choose it (a crash, lost data, a red check): that is a fix whose row cites the evidence.
- Out of scope and Pillars, when `spec.md` has them: a request that hits an `Out of scope` line is refused (the line says never) or parked (it names a later milestone), citing `spec.md:<line>`. While `spec.md` has `## Pillars`, a `new`, `improvement`, `content` or `decision` request names the pillar it serves (`P<n>` and how); one that serves none is refused or parked the same way. `sdd-check` C13 flags a miss.
- Name the type and why, what it touches (with paths), the pillar, the size (`S`, `M` or `L`, no duration without a measured run) and the priority (`now`, `next` or `later`).
- Finding facts is the agent's job. Open with a verdict and its evidence, then ask one question at a time with two to four options and a recommendation.
- Product confirms every type but a `fix` that cites the violated rule and a duplicate that names what it repeats; those the agent routes, and product reviews later.
- Write the outcome on the issue: type, route, priority, who confirmed and when. A refused request closes it with the reason; a parked one stays open under the project's parked label.

## 2. Describe (types `improvement`, `new` and `platform`)

- Find the FEAT first: the same actor and goal is the same FEAT, whose next `## Versions` block takes the work (`sdd-plan` § 2). Only another use case gets a new `FEAT-nnn`, the next unused id or the session's reserved block, with the issue in its frontmatter.
- Problem: the request, quoted where its wording matters, with its source and date; the triage line of § 1 with `Confirmed by`; the desired outcome (what the actor can do or see, the sign that it worked, and the feeling it should give, in the actor's words); and the Situations: who, when, expects, at least one that goes right and one that goes wrong. Each names one case, not a solution.
- Scope: `- Use case: <actor> <goal>.`, what changes, what is out and where it goes, and the constraints (deadline, budget, licence, platform, must-not).
- Evidence: an approved mock for a visual change, an `sdd-spike` report for a feel question (motion, camera, feedback).
- More than five open questions mean several requests: split them before going on.

## 3. Validate

Run the spec validator (`CHECK_SPEC`; in this kit, `platform/tools/check.sh --spec docs/spec`) and paste its literal output.

Done when: the request names its type, pillar (or `—`), route, size, priority and who confirmed, or says where it went or why it stopped; and a described one has its outcome, its Situations (right and wrong), scope and constraints in a FEAT that validates as `proposed`.
