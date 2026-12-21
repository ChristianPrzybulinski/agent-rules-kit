"""Proof-cell grammar shared by task-row validation and FEAT proof execution.

Parsing classifies commands and evidence; it never grants execution permission or
approves a manual check. Command allowlists and evidence approval stay with callers.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Literal

EVIDENCE = re.compile(r"evidence:\s+(?P<kind>screen|motion)\s+`(?P<id>[a-z0-9][a-z0-9-]*)`"
                      r"(?:\s+states\s+(?P<states>`[a-z0-9_]+`(?:\s*,\s*`[a-z0-9_]+`)*))?")


@dataclass(frozen=True)
class ProofClause:
    kind: Literal["command", "manual", "evidence", "invalid"]
    text: str
    commands: tuple[str, ...] = ()
    error: str = ""


def split_clauses(cell: str) -> list[str]:
    """Split a proof cell on semicolons outside backticks."""
    out, buf, inside = [], [], False
    for ch in cell:
        if ch == "`":
            inside = not inside
        if ch == ";" and not inside:
            out.append("".join(buf).strip())
            buf = []
        else:
            buf.append(ch)
    out.append("".join(buf).strip())
    return [clause for clause in out if clause]


def evidence_clauses(proof: str) -> tuple[list[dict], list[str]]:
    """Parse screen/motion clauses; motion evidence has no states."""
    clauses, errors = [], []
    for text in split_clauses(proof):
        if not text.startswith("evidence:"):
            continue
        match = EVIDENCE.fullmatch(" ".join(text.split()))
        if not match or (match["kind"] == "motion" and match["states"]):
            errors.append(f"evidence: bad clause '{text}'")
        else:
            states = re.findall(r"`([^`]+)`", match["states"]) if match["states"] else None
            clauses.append({"kind": match["kind"], "id": match["id"], "states": states})
    return clauses, errors


def parse_clause(text: str) -> ProofClause:
    """Classify one clause without confusing capture IDs or manual instructions with commands."""
    if text.startswith("evidence:"):
        _, errors = evidence_clauses(text)
        return ProofClause("invalid", text, error=errors[0]) if errors else ProofClause("evidence", text)
    if text.count("`") % 2:
        return ProofClause("invalid", text, error="unbalanced backtick")
    if text.startswith("`") and text.endswith("`") and text.count("`") == 2:
        command = text[1:-1].strip()
        return ProofClause("command", text, (command,)) if command else ProofClause(
            "invalid", text, error="empty command")
    if re.match(r"manual\b", text, re.I):
        return ProofClause("manual", text)
    commands = tuple(span.strip() for span in re.findall(r"`([^`]+)`", text) if " " in span.strip())
    if commands:
        return ProofClause("command", text, commands)
    return ProofClause("invalid", text, error="no executable command or explicit manual/evidence clause")
