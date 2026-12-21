# sdd/ — docs/spec bootstrap

| File | Scope |
|---|---|
| `init-spec.sh` | creates `docs/spec/` in a repo: `spec.md` from `plugins/guardrails/templates/spec-index.md` and an empty `features/`; writes `sdd.needs: false` in the `.ai-kit.yaml` of a fresh spec, so no retired record folder appears; then runs `platform/tools/sync-project.sh` (spec CI is born in the project) |
| `progress.example.json` | example of `docs/spec/progress/FEAT-nnn.json`, the executor progress of a FEAT cut by an older kit; schema `platform/ci/schemas/progress.schema.json` |

Usage: `platform/kits/sdd/init-spec.sh <repo-dir>`. Precondition: the repo must already have `AGENTS.md` (the sync generates `CLAUDE.md` importing it). Full process: `plugins/guardrails/skills/sdd-constitution/references/sdd-process.md`.
