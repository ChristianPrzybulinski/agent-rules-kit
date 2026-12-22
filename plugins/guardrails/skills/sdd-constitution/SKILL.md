---
name: sdd-constitution
description: SDD step 0 — constitution, spec index, parameters, REVIEW.md. Use when starting a project or changing principles. Not for one feature (skill sdd-specify).
argument-hint: "[product description and stack, or 'review']"
triggers:
  - user
disable-model-invocation: true
allowed-tools: [Read, Glob, Grep, Edit, Bash, exec]
---

# SDD 0 — Constitution

Process: `references/sdd-process.md`. What a FEAT holds and where the rest goes: `references/single-document.md`. Record syntax and migration: `references/embedded-records.md`. Parameters: `references/sdd-parameters.md`. Templates: `../../templates/spec-index.md` and `../../templates/project-agents-*.md`.

## 1. Inspect before creating

Resolve the project profile first (`../session/references/project-profile.md`): `project`, `stacks`, `spec_root` (`docs/spec` paths) and `sdd`; a refused profile is fixed in § 4 before anything else.

Read the README, repository structure and stack manifests. If `AGENTS.md`, `REVIEW.md` or `docs/spec/` exists, review and propose a diff instead of overwriting it. Ask for missing product choices such as language, engine or database.

## 2. Write the project constitution

- Select the closest project template and replace placeholders only with verified versions, commands and paths.
- Keep repository `AGENTS.md` within 150 lines: Stack, Commands, Structure, condition→action Patterns, Always/Ask/Never boundaries, Sessions and pointers to detail. The path-rule blocks `sync-project.sh` generates in it do not count.
- Add one line to `AGENTS.md` that says the FEAT holds everything about a feature and that FEAT and task status is derived, never typed.
- Do not copy the kit's global rules or the `sdd-*` steps into the project: the project keeps its parameters, its own patterns and the exceptions it lists. One subject has one owner page; everywhere else links it.

## 3. Initialize the spec

Run `"$KIT/platform/kits/sdd/init-spec.sh" <repo>` before writing any spec file, then re-resolve. It creates `docs/spec/spec.md` from the template and `features/`; `decisions/` appears with the first ADR. An existing spec that still holds one file per record is migrated only with the owner's yes (`references/embedded-records.md` § Migration).

Fill `spec.md` with facts and approved decisions only, in the register of `references/sdd-process.md` § Register. Parameters belong only in `.ai-kit.yaml` (§ 4); `check_spec.py` rejects `sdd:` in `spec.md`. When the project numbers decisions per kind, declare the kinds once there (`decision_kinds: {tech: TEC, product: PRD}`).

- Vision: three lines; one paragraph for a tool repository.
- Vision sections: keep each one `sdd.vision_sections` lists (`PROFILE resolve --section sdd`), delete the others, and add any other heading it lists after References. Three to five Pillars (`P1`…), each with what it rules out, so triage can cite one; a Core loop as actions and visible results; a Direction line per aspect with the mock or reference that holds it; References with what each gives and leaves.
- First-delivery scope is counted: each item carries a number (screens, roles, integrations, regions; for a game, maps, characters, items, quests). Out of scope: one line per refused or deferred area, with why and `never` or the milestone that reopens it.
- Glossary: one row per domain term the product already uses, one sentence each with its source. Process terms stay out: the kit defines them.
- Architecture: the base architecture in one line with the ADR that records it, then one row per area with its rooted paths, what it holds and the contracts it shares. Areas are the parts a change is counted against: `sdd-tasks` sizes a row by the areas it touches and `sdd-plan` places the design in them. Take them from the repository's top folders and modules, not from a target layout.

## 4. Set the process parameters

Write the `sdd` section of the project's `.ai-kit.yaml` at the git top level (with `project.kind` and `stacks`, if the file is new); `references/sdd-parameters.md` says what each key changes and which step reads it. Set a key only on a fact or a product choice: `tracker: none` when the project cuts no issues, `rule_paths` when its folders differ from the `stacks` folders, `protected_paths` for the paths its review gate labels, `needs: false` so that no retired record folder comes back; `review.rounds` and `evidence.visual_approval` are their own sections. Leave every other key out, so it takes its kind preset or default, and say so in one line. Then run `PROFILE resolve --section sdd` and read the resolved section back to product.

## 5. Write the review criteria

Copy the kit's `platform/kits/github/REVIEW.md` to `REVIEW.md` at the repository root: the project's quality definition of done, read by every reviewer and by hosted Claude Code Review. Each criterion line ends with the rule, skill section or reference that holds it.

- Remove each line a project gate already enforces (CI job, hook, PR gate script, linter, spec validator), and name that gate under "Do not report", so a reviewer spends no finding on it.
- Add a project criterion only with the skill section or the project decision that holds its rule; a line with neither waits for one.
- Keep the five headings (Scope, Correctness, Architecture, Security, Docs), so findings group the same way in every project.

## 6. Record existing decisions

An already-approved architecture decision that binds several features becomes one ADR (`../../templates/spec-decision.md`) with `status: approved` and its source. A decision about one feature goes into that FEAT. Unknown numeric targets remain hypotheses with a measurement method.

## 7. Validate

Run the project spec validator (`CHECK_SPEC`), `PROFILE resolve` (exit 0, no conflict), `SYNC --check <repo>` and one real build/test command. Mark only observed commands and versions as facts.

Done when: project principles change behavior, `spec.md` validates and `.ai-kit.yaml` resolves, the glossary, architecture areas, counted scope and each vision section `sdd.vision_sections` lists are filled, `REVIEW.md` has no line a gate enforces, and no version, command, path or target was invented.
