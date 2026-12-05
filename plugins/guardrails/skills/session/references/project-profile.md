---
description: Resolves the project profile (.ai-kit.yaml) and names the kit tools a skill runs, with their paths. Reuse unchanged resolutions within the session.
kind: detail
---

# Project profile

A project never calls a kit script and never copies a step (KIT-087): the skill reads the project's profile, `.ai-kit.yaml` at its git top level, and runs the kit's tools itself. CI, which runs no skill, uses the kit's composite actions and `$AI_KIT_DIR`.

## 1. Find the kit

`KIT` is the first of these folders that holds `platforms/tools/profile.py`, the order the hooks use (`hook_profile.py`):

1. `$AI_KIT_DIR`;
2. the kit root this plugin runs from: the folder that holds `plugins/guardrails`, two folders above this plugin's own folder, as the hooks resolve it;
3. `~/.ai-kit`, the user install `bootstrap.sh` clones.

None holds it → say so and stop; the install is missing (`bootstrap.sh`), never copy a tool into the project. In the kit's own repository `KIT` is the working tree.

## 2. Resolve the profile

Run from the project root when no valid resolution for the required sections is already in this session:

Reuse only for the same canonical project root and KIT checkout, with the same contents (including absence) of `.ai-kit.yaml`, `profile.py`, its imported parser, schema, presets and `KIT/VERSION`, plus existence of the resolved `spec_root/journeys` directory. Verify those inputs are unchanged before reuse; after an edit, checkout switch, compaction without their recorded identity, or any uncertainty, resolve again. Cache only successful results and only the sections actually resolved. This is session context reuse, not a persistent cache; never reuse another repository's profile.

```bash
python3 "$KIT/platforms/tools/profile.py" resolve --json [--section <name>] .
```

- Read only the sections the skill's first step names, each at its resolved value: the project's own, else the `project.kind` preset, else the schema default (`$KIT/platforms/ci/schemas/profile.schema.json`, whose `x-read-by` names each key's phase).
- `.ai-kit.yaml` is the only home (KIT-087 P4): the `sdd:` block of `spec.md`, the profile list of an older `CLAUDE.md` marker and the gates JSON are not read for any key. A missing file is one warning on stderr, and every key takes its preset or default.
- Exit 1 (an unknown key, a value outside the schema) → report its lines and stop; never guess a value. Fixing the profile is skill `sdd-constitution` § 4.
- `sdd.documents` selects storage independently of execution: `single` owns feature rules and local choices in a FEAT; `split` preserves the existing artifacts. Missing keys resolve to `split`; fresh initialization explicitly selects `single`. Never infer migration from a missing folder.
- `spec_root` (default `docs/spec`) is the spec folder: every step that names `docs/spec` means it.

## 3. The kit tools a skill runs

Each name below is the command a skill step writes; the path always comes from `KIT`, never from a copy in the project.

| Name | Command |
|---|---|
| `PROFILE` | `python3 "$KIT/platforms/tools/profile.py"` |
| `CHECK_SPEC` | `python3 "$KIT/platforms/ci/validations/check_spec.py" <spec_root> "$KIT/platforms/ci/schemas"` (the spec validator) |
| `TRACE` | `python3 "$KIT/platforms/ci/validations/spec_trace.py"` |
| `ROWS` | `python3 "$KIT/platforms/ci/validations/row_checks.py"`, unless `sdd.row_check` names the project's own command |
| `RC` | `python3 "$KIT/platforms/tools/review_checks.py"` |
| `COMPLEXITY` | `python3 "$KIT/platforms/tools/complexity.py"` (advisory) |
| `GD_COVERAGE` | `python3 "$KIT/platforms/tools/gd_coverage.py"` (advisory) |
| `GD_MUTATION` | `python3 "$KIT/platforms/tools/gd_mutation.py"` (advisory) |
| `GD_DUPLICATES` | `python3 "$KIT/platforms/tools/gd_duplicates.py"` (advisory) |
| `AUDIT` | `python3 "$KIT/platforms/tools/session_audit.py"` |
| `SYNC` | `"$KIT/platforms/tools/sync-project.sh"` |
| a stack recipe | `just -f "$KIT/platforms/kits/just/<stack>.just" -d <folder> <recipe>` (`../../sdd-implement/references/recipes.md`) |

In the kit's own repository the spec gate is `platforms/tools/check.sh --spec <spec_root>`, which runs the same validator.
