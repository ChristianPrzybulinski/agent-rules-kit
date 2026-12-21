---
description: Always/never constraints for governed documents under docs/spec; procedures stay in the sdd-* skills.
trigger: glob
globs:
  - "docs/spec/**/*.md"
paths:
  - "docs/spec/**/*.md"
---

Always/never for governed documents under `docs/spec`. Procedures: the `sdd-*` skills and `sdd-constitution/references/sdd-process.md`.

- Always: one FEAT document per use case, from `spec-feature.md` (`spec-feature-lite.md` under `sdd.flow: feat-only`), holds its problem, scope, rules, scenarios, criteria, decisions, plan and tasks; omit an empty section. `decisions/` holds only an architecture decision that binds several features. What goes where: `sdd-constitution/references/single-document.md`.
- Never: create a file under `needs/`, `journeys/`, `processes/`, `enablers/`, `requirements/`, `debts/` or `progress/`. Records an older spec keeps there stay valid until they are migrated: edit them in place and keep their links true.
- Always: ids sequential and never reused (`FEAT-nnn`, `REQ-F-nnn`, `REQ-NF-nnn`, `DEC-nnn` or the prefixes `spec.md` `decision_kinds` declares, `TASK-nnn`); a file is named by its id alone and an embedded record sits under an ID-only heading.
- Always: every claim tagged `[FACT]` (with source), `[DECISION]`, `[PROPOSAL]`, `[HYPOTHESIS]` or `[BLOCKER]`; an untagged assertion counts as `[HYPOTHESIS]`.
- Always: each requirement record lists the FEATs that implement it and they list it back; a one-sided or missing link fails `check_spec.py`.
- Never: edit a `status` field or a task row's `Status` by hand when the repo's tooling derives it from GitHub or a `TASK-nnn` file; the execution owner records a row's evidence in History and uses `mark-done`. Otherwise only the architect edits it and the PR says why.
- Always: task rows point to `Plan § <section>` instead of restating the Plan, and are cut only after their table is approved or merged.
- Never: add an entry to `docs/spec/baseline.json` or raise a count; old findings only leave it.
- Always: prose and frontmatter in English, dates as `YYYY-MM-DD`; a verbatim quote of the request keeps the asker's language.
- Always: open only the FEATs and decisions the task cites and orient with `docs/spec/spec.md`; never bulk-read the corpus.
- Always: dispatch by profile before artifacts (`sdd-intake`); for spec edits run the editing skill's validator/trace gates and paste their literal result.
