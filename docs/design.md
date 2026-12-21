# Design — why the kit is like this

Where each kind of content goes, the layout checks and the release steps are in [`.github/CONTRIBUTING.md`](../.github/CONTRIBUTING.md). This page keeps the reasons.

## One source, three agents

- **`plugins/` is the only source.** Devin, Codex and Claude Code read the same folders; a small manifest for each adapts discovery. No distribution tree is built, and nothing is copied by hand.
- **One plugin.** Everyone installs `guardrails`. Fourteen topic plugins and later three audience plugins cost manifests, a dependency chain and a second name for each skill, while every consumer turned all of them on (KIT-038, KIT-047). The root is an empty meta-plugin that requires it, so installing the repository installs the kit.
- **The project's stacks choose its rules.** A path rule arrives only when a file it matches is read or edited, so a Godot repository never loads the Java rule.
- **No copies in a project.** A project carries configuration only ([`projects.md`](projects.md)); skills, rules, validators and recipes run from the installed kit or from a pinned commit in CI. Copies drifted and cost each project a pull request for each release (KIT-081).
- **Tooling stays outside the plugin.** `plugins/` holds what a model reads; `platform/`, `docs/` and `.github/` hold the rest.

## Little context by default

- **The always-on file keeps only what must hold before any skill could load:** session start, boundaries, safety stops and the shape of an answer. Everything else is a skill or a path rule.
- **A skill exists only when someone calls it on its own.** Nine coding-standard skills were loaded by 0 of 28 sessions that edited the code they covered. A file type's musts are therefore a path rule of at most 40 lines, and the depth is a reference of the step that uses it (KIT-070).
- **Descriptions alone do not load a skill.** In 60 days Claude Code loaded two of the shared skills in no session. So the always-on file names the event that loads each one, hooks deliver what must always arrive, and the `trigger` evals and `skill_usage.py` measure it (KIT-071).
- **A glob over a description.** A path rule costs nothing until a matching file is touched; a `model_decision` rule costs its description in every message.
- **Limits are checks.** Skill descriptions fit in 7,200 characters, because Codex gives the skill list about 8,000. `platform/tools/instruction_budget.py` counts the characters of every always-on file, skill, reference and rule and of the main reading bundles in `platform/ci/instruction-budgets.json`; `check.sh` fails growth above a limit and never rewrites one. A higher limit is a visible edit, with the measured before and after in the pull request (KIT-118). Characters are not tokens, and moving text to a reference only defers it. Removing a safeguard to fit is not allowed.

## One owner for each thing

- **One document for each feature.** Its problem, rules, scenarios, decisions, plan and tasks are read together, so they live together. Only a decision that binds several features is a file of its own (KIT-119, KIT-122). Records of the older layout stay readable until their project moves.
- **A rule routes, a skill executes, a reference holds the depth, a template gives the shape.** A link replaces a repeated paragraph.
- **Another repository's subject stays there.** The kit owns the general development process. How the review loop is installed, run and operated is in [`dev-game-studio/review-loop`](https://github.com/dev-game-studio/review-loop).
- **Whatever can be checked is checked:** layout, manifests, frontmatter, budgets, indexes and links.

## Hooks

- **A hook for what must happen every time.** Formatting runs after an edit, the git state returns after a compaction, and a fixed list of destructive commands is refused. What each hook does and what the guard covers is in [`plugins/guardrails/hooks/README.md`](../plugins/guardrails/hooks/README.md).
- **They fail open and never replace the user's confirmation.** A broken hook must not stop work.
- **One `hooks.json` with the commands inline,** so that all three agents run the same guard. A script that cannot be found would make the guard fail open without a message (KIT-040); the path-rule hook, which only adds context, is the one script.
- **A cloud-synced repository gets a warning, not a block,** because some people sync on purpose.

## Layout stability

The layout is frozen until at least 2027-01-01: `plugins/`, `platform/`, `docs/`, the plugin and marketplace manifests and the install destinations (`~/.ai-kit`, `~/.codex/AGENTS.md`, `~/.claude/CLAUDE.md`, the plugin caches) keep their paths. A path or destination change is a MAJOR release with a deprecation note in `CHANGELOG.md` and a `doctor.sh` migration. Projects cite kit paths, so `sync-project.sh --check` fails on a citation of a removed one.

The owner approved two exceptions. Version 12 renamed `plugins/core` to `plugins/guardrails`. KIT-122 renames `platforms/` to `platform/`, the name the review loop uses; `platforms` stays as a tracked link, so installed paths keep working. A later major release removes the link once no consumer names it, and only then does `sync-project.sh --check` flag the old path.

## Codex compatibility fallback

Codex may leave plugin skills out of the model input while [openai/codex#22078](https://github.com/openai/codex/issues/22078) is open. `doctor.sh` tests for it: while they are missing it keeps links from `~/.codex/skills/` to the installed kit, and it removes them once the plugin exposes the skills. If that folder cannot be read, the one-time fallback is `/etc/codex/skills` pointing to the kit's skills.

## Left out, and why

- **Windsurf, Cursor and ChatGPT:** Devin also imported the Windsurf folder, which helped triple the context at start.
- **`~/.agents/skills` and `.agents/skills`:** Devin reads them too, so every skill would load twice. The same holds for a `.devin/rules` copy.
- **Knowledge notes:** Devin deprecated them, and as `model_decision` rules each would cost every message. The facts are references of the skill that needs them.
- **A built branch for Devin:** `main` is the plugin source.
- **Devin Cloud environment and playbook templates:** the user-invoked skills cover the same procedures.
- **MCP servers:** their tool schemas cost context in every turn, and `gh` covers what the kit needs from GitHub.
- **Stop and UserPromptSubmit hooks:** the first can loop, the second costs tokens in every turn.
- **`security-guidance` as a dependency:** it reviews code and blocks no command, so it does not replace the guard. A project may turn it on beside the kit.
- **Other skill frameworks:** plain Markdown needs no second runtime and works in every agent.
