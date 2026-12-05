---
description: Documentation closure checklist for README, CHANGELOG, public APIs, decisions, debt, feature status and prose for people.
kind: detail
---

# Living documentation

An outdated document is worse than a missing one: the agent trusts it. Written artifacts are English, and every behavior change updates the doc **in the same PR**.

## Closing checklist (documentation Definition of Done)

| Changed... | Update |
|---|---|
| build/run/test command | the module's `README.md` + the repo's `AGENTS.md`, both naming the recipe of the kit's just module for the folder's stack and skill `sdd-implement`, which runs it (`recipes.md`), never a `just` command or a kit script path |
| new authored folder, with `sdd.doc_structure` on | its `README.md` (title and the configured headings); a new child of a `done/` folder → that folder's `INDEX.md` |
| public Java API | Javadoc on the public class/method (the what + invariants; do not repeat the signature) |
| exported GDScript/autoload script | `##` docstring above `class_name`, `@export`, signals |
| user-visible behavior | `CHANGELOG.md` `Unreleased` section |
| client↔server contract message | protocol doc + example + `protocol_version` if incompatible |
| a contract (endpoint, message, event, job, file layout, table or migration, content key, config), with `docs/spec/enablers/` | its row in the owning ENB's Provided contracts (and `providesApis`), or Required contracts on the consumer side, in the same PR; then `spec_trace.py enablers --feat FEAT-nnn` (C18, C19) and `spec_trace.py generate` |
| decision with trade-off | the owning FEAT, including reasons, alternatives and approval; only a project-wide architecture choice gets an ADR in `decisions/` with the declared decision prefix (`sdd-plan` § 5) |
| feature status | status, history and frontmatter of `docs/spec/features/FEAT-xxx.md` |
| consciously assumed debt | with `sdd.documents: single`, the FEAT Debt section (cross-feature: one shared issue); otherwise `docs/spec/debts/DEBT-xxx.md`; always a trigger and proof, retaining existing DEBT links until migrated |

## Javadoc / docstring

- Only on public API and non-obvious invariants. Getter, `record`, trivial override → no Javadoc.
- Content: purpose, pre/post-conditions, thrown exceptions, thread-safety when relevant. No `@author`, no date.
- A short example beats a paragraph.

## Module/project README

Purpose (2 lines) → prerequisites with versions → exact commands (build, run, test) → structure (5-10 lines) → where the rest lives (`docs/`). No framework tutorial; remove a stale command rather than keeping historical alternatives.

## CHANGELOG and release notes

Keep a Changelog. `## [Unreleased]` always present, under Added/Changed/Deprecated/Removed/Fixed/Security; a release moves it to `## [X.Y.Z] - YYYY-MM-DD`. Write the impact for the user, not the diff. Release notes and tag match `VERSION` and the SemVer policy (skill `git` § 5).

## Prose for people

For README narrative, reports, release notes, e-mail and team messages:

- Put the conclusion before its justification and use concrete subjects; match terminology to the reader (exact mechanism for technical readers, effect before mechanism for product readers).
- Preserve uncertainty; never invent examples, names, numbers or anecdotes for fluency.
- Cut AI clichés and filler: "it is important to note", "worth highlighting", "in summary", decorative triads ("fast, secure and efficient"), bold on half the words, a list where a paragraph suffices, closing with a rhetorical question or an offer of help, unmeasured "robust", "scalable" or "seamless"; and the structural tells: a "not X but Y" whose X nobody claimed, a "no X, no Y, no Z" list, a run-up sentence before the point, a one-line closer that repeats the paragraph. After rewriting, check that no fact, number, name or quote changed.
- Governed text (specs, CHANGELOG, commits, comments, `AGENTS.md`, skills, protocol contracts) follows its template and schema, keeps `[FACT]`, `[DECISION]`, `[PROPOSAL]`, `[HYPOTHESIS]` and `[BLOCKER]`, and never compresses structural repetition; inside a technical answer, a governed passage is still emitted in its final format.

## Folder READMEs and done/ indexes

With `sdd.doc_structure.enabled: true`, `check_docs_structure.py` (the kit's, run by the `docs` stack's `lint` recipe, `recipes.md`, and the CI spec-tools action) holds every folder `git ls-files` lists to a `README.md` with a `# ` title and the `headings` (default `## What goes here` and `## What does not go here`), and every `done/` folder to an `INDEX.md` naming each direct child. A generated or vendored folder goes in the `exempt` file (default `.github/doc-structure-exempt.txt`): one glob per line, a `#` line for the reason; `.github` itself and the folders `sync-project.sh` generates are always exempt. Keys: skill `sdd-constitution`, reference `sdd-parameters.md`.

## Condition → action

- PR ready → run the checklist above; an applicable item without an update → PR is not ready.
- Before closing → search for the old command, name or version, resolve relative links and run the documentation/project checks; grep or run every command, flag, path and symbol the changed text names, and replace a count that will drift (tests, rows, files) with the command that derives it.
- Doc contradicts code → code wins; fix the doc in the current PR (or record debt in the project's selected layout if it's large).
- Long chat explanation of how something works → candidate for `knowledge/` or `docs/`; do not leave it only in the conversation.
