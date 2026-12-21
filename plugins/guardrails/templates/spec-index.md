---
project: "[project-name]"
version: "0.1.0"
updated: "YYYY-MM-DD"
---

# [Project name] — Specification

What the product is and where each feature lives. A FEAT holds everything about its use case, and `decisions/` holds only the architecture decisions that bind several features. To work on a feature, read `AGENTS.md`, this page, its FEAT and the decisions it cites.

Claims are tagged `[FACT]` `[DECISION]` `[PROPOSAL]` `[HYPOTHESIS]` `[BLOCKER]`.

<!-- The one template of docs/spec/spec.md (init-spec.sh copies it); no sdd: block, the parameters are in .ai-kit.yaml.
     Vision to Out of scope use the actor's words; engine, framework and data choices go to Architecture. A tool
     repository with sdd.flow: feat-only keeps Vision, Features and Decisions and deletes the rest. Pillars, Core loop,
     Direction and References stay only when sdd.vision_sections lists them. -->

## Vision

[Three lines: what it is, for whom, and what makes it different.]

## Pillars
<!-- Three to five experiences every request serves, each with what it rules out. Ids are never reused. -->

| Id | Pillar | Rules out |
|---|---|---|
| P1 | [in the actor's words] | [the work it refuses] |

## Core loop

- Moment to moment: [action → feedback → reward → next goal]
- Session: [why it starts, what the player leaves with, why they come back]

## Direction
<!-- One line per aspect (art, camera, audio, feel), each with the approved mock, capture or reference that holds it. -->

- [aspect]: [direction — path]

## References

| Reference | Take | Leave |
|---|---|---|
| [product or work] | [what to follow] | [what not to] |

## First-delivery scope

| Item | Count |
|---|---|
| [screens, roles, integrations, regions, characters] | [n] |

## Out of scope

- [area — why; never | after <milestone>]

## Glossary
<!-- Domain terms only. -->

| Term | Meaning | Source |
|---|---|---|

## Architecture

[The base architecture in one line — the ADR that records it.]

| Area | Paths | Holds |
|---|---|---|
| [area] | [rooted folder or glob] | [what lives there and the contracts it shares] |

## Features

| ID | Title | Status |
|---|---|---|

## Decisions

| ID | Title | Status |
|---|---|---|
