#!/usr/bin/env python3
"""Measure UTF-8 instruction characters and enforce reviewed file/workflow budgets.

Usage: instruction_budget.py [--json] [--root ROOT] [--config JSON]
Exit 0: within budget; 1: growth/missing budget; 2: invalid input.
Counts include frontmatter and newlines, deduplicate workflow paths, and are not
runtime token counts. No model, dependencies, network access or file writes.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

PATTERNS = ("plugins/*/AGENTS.md", "plugins/*/skills/*/SKILL.md",
            "plugins/*/skills/*/references/**/*.md", "plugins/*/rules/*.md")


def limit(value: Any) -> int:
    if type(value) is not int or value < 0:
        raise ValueError("budget must be a nonnegative integer")
    return value


def instruction_path(value: str) -> None:
    if not isinstance(value, str) or not value.startswith("plugins/") or ".." in Path(value).parts:
        raise ValueError("budget requires a relative instruction path under plugins/")


def measure(root: Path, config: dict[str, Any]) -> dict[str, Any]:
    """Return measured files, deduplicated workflows and actionable violations."""
    if config.get("version") != 1:
        raise ValueError("unsupported instruction budget version")
    caps, workflows = config.get("files"), config.get("workflows")
    if not isinstance(caps, dict) or not caps or not isinstance(workflows, dict) or not workflows:
        raise ValueError("empty or invalid files/workflows budget")
    for name, cap in caps.items():
        instruction_path(name)
        limit(cap)
    files = {}
    for pattern in PATTERNS:
        for path in root.glob(pattern):
            # Reject a linked ancestor too; do not read through it.
            current = path
            while current != root:
                if current.is_symlink():
                    raise ValueError("symbolic link instruction is not measurable")
                current = current.parent
            name = path.relative_to(root).as_posix()
            files[name] = len(path.read_text(encoding="utf-8"))
    if not files:
        raise ValueError("empty instruction inventory")
    errors = []
    for name in sorted(files.keys() - caps.keys()):
        errors.append(f"unbudgeted instruction: {name}")
    for name in sorted(caps.keys() - files.keys()):
        errors.append(f"stale instruction budget: {name}")
    for name in sorted(files.keys() & caps.keys()):
        if files[name] > caps[name]:
            errors.append(f"{name}: {files[name]} exceeds {caps[name]} characters")
    measured = {}
    for name, spec in workflows.items():
        if not isinstance(spec, dict) or not isinstance(spec.get("paths"), list) or not spec["paths"]:
            raise ValueError(f"empty or invalid workflow: {name}")
        cap = limit(spec.get("max_chars"))
        for path in spec["paths"]:
            instruction_path(path)
            if path not in files:
                raise ValueError(f"unknown workflow path: {path}")
        paths = sorted(set(spec["paths"]))
        count = sum(files[path] for path in paths)
        measured[name] = {"chars": count, "max_chars": cap, "paths": paths}
        if count > cap:
            errors.append(f"workflow {name}: {count} exceeds {cap} characters")
    return {"unit": "Unicode characters, including frontmatter and newlines; not runtime tokens",
            "total_chars": sum(files.values()), "files": dict(sorted(files.items())),
            "workflows": measured, "errors": errors}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--config", type=Path)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    root = args.root.resolve()
    config_path = args.config or root / "platforms/ci/instruction-budgets.json"
    try:
        config = json.loads(config_path.read_text(encoding="utf-8"))
        if not isinstance(config, dict):
            raise ValueError("budget must be an object")
        result = measure(root, config)
    except (OSError, ValueError) as error:
        print(f"instruction-budget: {error}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(f"instruction-budget: {len(result['files'])} files, {result['total_chars']} characters")
        for name, spec in result["workflows"].items():
            print(f"  {name}: {spec['chars']}/{spec['max_chars']}")
        for error in result["errors"]:
            print(f"FAIL: {error}")
    return int(bool(result["errors"]))


if __name__ == "__main__":
    sys.exit(main())
