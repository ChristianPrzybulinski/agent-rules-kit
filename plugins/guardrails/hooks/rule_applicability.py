#!/usr/bin/env python3
"""Shared rule selection and scoped globs for the path-rule hook and sync-project.sh.

The caller supplies the validated profile. The CLI renders temporary rule inputs for
sync_agents_md.py; it never writes to the consumer repository. Python 3.9, stdlib only.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PLUGIN = Path(__file__).resolve().parent.parent
STACK_RULES = {"godot", "java", "python"}


def rule_map(path: Path) -> dict[str, set[str]]:
    """Read the existing profile map in delivery order."""
    result = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        entry, _, receivers = line.partition("|")
        entry = entry.strip()
        if entry.startswith("rules/") and entry.endswith(".md"):
            result[entry[6:-3]] = set(receivers.split())
    return result


def stack_folders(stacks: dict) -> dict[str, list[str]]:
    result = {}
    for folder, names in stacks.items():
        for name in [names] if isinstance(names, str) else names:
            result.setdefault(name, []).append(folder)
    return result


def selected_rules(stacks: dict, mapping: dict[str, set[str]]) -> list[str]:
    names = set(stack_folders(stacks))
    return [name for name, receivers in mapping.items() if names & receivers]


def validate_rules(rule_paths: dict, rules_dir: Path) -> None:
    known = {path.stem for path in rules_dir.glob("*.md")}
    for name in rule_paths:
        if name not in known:
            raise ValueError(f".ai-kit.yaml sdd.rule_paths names rule {name!r}, which the kit does not ship"
                             f" ({', '.join(sorted(known))})")


def scopes(name: str, profile: dict, receivers: set[str]) -> list[str]:
    """Explicit prefixes win; a named stack uses its own folders, then receiver folders."""
    explicit = profile.get("rule_paths", {})
    folders = stack_folders(profile["stacks"])
    if name in explicit:
        chosen = explicit[name]
    elif name == "spec":
        chosen = ["."]  # spec_root is already relative to the repository, not to a docs stack
    elif name in folders:
        chosen = folders[name]
    else:
        chosen = [folder for stack, paths in folders.items() if stack in receivers for folder in paths]
    return ["."] if "." in chosen else sorted(set(chosen))


def effective_globs(name: str, globs: list[str], profile: dict, receivers: set[str]) -> list[str]:
    if name == "spec":
        globs = [profile["spec_root"] + glob[len("docs/spec"):] if glob.startswith("docs/spec/") else glob
                 for glob in globs]
    return [glob if folder == "." else f"{folder}/{glob}"
            for glob in globs for folder in scopes(name, profile, receivers)]


def agents_wanted(name: str, profile: dict) -> bool:
    """Incidental languages stay path-triggered; AGENTS blocks load only declared stacks."""
    return name not in STACK_RULES or name in stack_folders(profile["stacks"]) or name in profile.get("rule_paths", {})


def render_rule(path: Path, profile: dict, receivers: set[str], version: str) -> str:
    """Keep rule text unchanged except its two glob lists and the generated marker."""
    lines = path.read_text(encoding="utf-8").splitlines()
    end = lines.index("---", 1)
    output, index = [], 0
    while index <= end:
        line = lines[index]
        output.append(line)
        index += 1
        if line in ("paths:", "globs:"):
            globs = []
            while index < end and lines[index].startswith("  - "):
                globs.append(lines[index][4:].strip().strip("\"'"))
                index += 1
            output.extend(f"  - {json.dumps(glob)}" for glob in effective_globs(path.stem, globs, profile, receivers))
    output.append(f"<!-- agent-rules-kit: generated from plugins/{PLUGIN.name}/rules/{path.name} by"
                  f" platforms/tools/sync-project.sh; kit {version}; do not edit -->")
    return "\n".join(output + lines[end + 1:]) + "\n"


def sync_profile(resolved: dict, profiles: str) -> dict:
    """The sync's normalized fallback list is used only when the profile has no stacks."""
    stacks = resolved.get("stacks") or {}
    if not stacks:
        for entry in profiles.split(","):
            name, _, folder = entry.partition(":")
            stacks.setdefault(folder or ".", []).append(name)
    return {"stacks": stacks, "spec_root": resolved["spec_root"],
            "rule_paths": resolved["sdd"]["rule_paths"]}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile_json", type=Path)
    parser.add_argument("profiles")
    parser.add_argument("version")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    profile = sync_profile(json.loads(args.profile_json.read_text(encoding="utf-8")), args.profiles)
    rules = PLUGIN / "rules"
    mapping = rule_map(PLUGIN / "hooks/sync-profiles.txt")
    try:
        validate_rules(profile["rule_paths"], rules)
    except ValueError as error:
        print(f"sync: {error}", file=sys.stderr)
        return 2
    selected = selected_rules(profile["stacks"], mapping)
    for name in profile["rule_paths"]:
        if name not in selected:
            print(f"sync: warning: sdd.rule_paths.{name} does nothing: profile {args.profiles} receives no"
                  f" rules/{name}.md", file=sys.stderr)
    args.output.mkdir(parents=True, exist_ok=True)
    for name in selected:
        if agents_wanted(name, profile):
            text = render_rule(rules / f"{name}.md", profile, mapping[name], args.version)
            (args.output / f"{PLUGIN.name}-{name}.md").write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
