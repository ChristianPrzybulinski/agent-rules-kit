#!/usr/bin/env python3
"""Audit a lossless consolidation before deleting any source.

Usage: spec_migrate.py SPEC FEATURE CANDIDATE SOURCE [SOURCE ...]
FEATURE and SOURCE paths are relative to SPEC; CANDIDATE is a staged file outside
SPEC. Prints a JSON disposition with source hashes and canonical anchors. Reads
only: it never deletes, writes, approves semantic edits or marks a FEAT delivered.
After this conservation audit, validate the projected tree with check_spec and
spec_trace, regenerate traceability and relocate inbound file links. A green
conservation audit alone is not a green repository migration. The lossless candidate
keeps the parent body in place and appends records under plain container headings;
semantic rewrites require a separate inventory and independent review.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

from check_spec import load_yaml
from spec_records import parse_embedded

KINDS = {"requirements": "requirement", "decisions": "decision", "needs": "need",
         "processes": "process", "debts": "debt", "enablers": "enabler"}


def inside(spec: Path, value: str) -> Path:
    path = (spec / value).resolve()
    if not path.is_relative_to(spec) or not path.is_file():
        raise ValueError(f"source outside spec or missing: {value}")
    return path


def read_document(text: str) -> tuple[dict, str]:
    match = re.match(r"\A---\n(.*?)\n---(?:\n|$)(.*)\Z", text, re.S)
    if not match:
        raise ValueError("record requires YAML frontmatter")
    data = load_yaml(match[1])
    if not isinstance(data, dict):
        raise ValueError("record metadata must be a mapping")
    return data, match[2]


def content(body: str) -> str:
    """Title lives in metadata; heading depth/outer whitespace are representation."""
    return re.sub(r"\A\s*# [^\n]*(?:\n|$)", "", body).strip()


def parent_preserved(original: str, candidate: str) -> bool:
    """Keep active parent text exact; archived/commented copies are not evidence."""
    before, after = content(original), content(candidate)
    if not after.startswith(before):
        return False
    containers = {"Canonical records", "Requirements", "Rules", "Rules and scenarios",
                  "Decisions", "Debt", "Processes", "Provenance"}
    for line in after[len(before):].splitlines():
        if line.strip() and line.strip().removeprefix("## ") not in containers:
            return False
        if line.strip() and not line.startswith("## "):
            return False
    return True


def source_record(spec: Path, source: Path, records: dict) -> dict:
    original = source.read_text(encoding="utf-8")
    data, body = read_document(original)
    rid = data.get("id")
    matches = records.get(rid, [])
    if len(matches) != 1:
        raise ValueError(f"{rid}: expected one destination, found {len(matches)}")
    record = matches[0]
    kind = KINDS.get(source.relative_to(spec).parts[0])
    if record.kind != kind:
        raise ValueError(f"{rid}: record kind changed ({kind} -> {record.kind})")
    if record.data != data:
        raise ValueError(f"{rid}: metadata changed; preserve status, approval and relationships")
    if content(record.body) != content(body):
        raise ValueError(f"{rid}: body changed; conservation audit cannot approve a rule deletion or semantic rewrite")
    return {"id": rid, "source": source.relative_to(spec).as_posix(),
            "sha256": hashlib.sha256(source.read_bytes()).hexdigest(), "anchor": record.anchor}


def audit(spec: Path, feature: str, candidate: Path, sources: list[str]) -> dict:
    spec, candidate = spec.resolve(), candidate.resolve()
    if candidate.is_relative_to(spec):
        raise ValueError("candidate must be staged outside the live spec tree")
    parent = inside(spec, feature)
    paths = [inside(spec, value) for value in sources]
    if len(set(paths)) != len(paths) or parent in paths:
        raise ValueError("sources must be unique and exclude the target feature")
    text = candidate.read_text(encoding="utf-8")
    embedded = parse_embedded(candidate, text, load_yaml)
    records: dict[str, list] = {}
    for record in embedded:
        records.setdefault(record.id, []).append(record)
    original_data, original_body = read_document(parent.read_text(encoding="utf-8"))
    new_data, _ = read_document(text)
    if new_data != original_data:
        raise ValueError(f"{original_data.get('id')}: parent metadata changed")
    root = text
    for record in reversed(embedded):
        root = root[:record.start] + root[record.end:]
    _, root_body = read_document(root)
    if not parent_preserved(original_body, root_body):
        raise ValueError(f"{original_data.get('id')}: parent content changed")
    mapped = [source_record(spec, path, records) for path in paths]
    for row in mapped:
        row["target"] = f"{feature}#{row.pop('anchor')}"
    return {"status": "preserved", "feature": feature,
            "feature_sha256": hashlib.sha256(parent.read_bytes()).hexdigest(),
            "candidate_sha256": hashlib.sha256(candidate.read_bytes()).hexdigest(),
            "records": mapped,
            "remaining_gates": ["projected schema and trace", "incoming links", "independent semantic review"]}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    parser.add_argument("feature")
    parser.add_argument("candidate", type=Path)
    parser.add_argument("sources", nargs="+")
    args = parser.parse_args()
    try:
        report = audit(args.spec, args.feature, args.candidate, args.sources)
    except (OSError, ValueError) as error:
        print(f"migration: FAIL: {error}", file=sys.stderr)
        return 1
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
