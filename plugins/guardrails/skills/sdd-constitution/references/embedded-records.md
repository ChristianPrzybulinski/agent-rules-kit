---
description: Requirement records inside a FEAT - syntax, ids, rules several features share, and the lossless migration of old record files.
kind: detail
---

# Embedded records

A rule with an id is a record inside the FEAT that owns it. `check_spec.py` and `spec_trace.py` read it exactly as they read a file, from `docs/spec/features/*.md` only.

## Syntax

A heading holds only the id. A fenced `spec-record` YAML block follows at once: `record: requirement`, then the fields of `requirement.schema.json`. Non-functional ones add `category`, `metric`, `target` and `measurement`.

````markdown
### REQ-F-001
```spec-record
record: requirement
id: REQ-F-001
title: Show the last confirmed state
status: approved
type: functional
priority: must
features: [FEAT-001]
source: "Owner, 2026-12-05"
created: "2026-12-05"
```
The system must show the last confirmed state, when a newer one is pending, for the player.

- Example: confirmed A, pending B → shows A.
- Counterexample: showing B before it is confirmed.
````

- The record ends at the next heading of the same or a shallower level.
- The FEAT's `requirements` lists the id and the record's `features` lists the FEAT. Ids are unique across files and records, and never reused.
- Status (`proposed` → `approved` → `retired`) is the record's own, never the FEAT's. A retired record stays, with its reason.
- Link to a rule by its heading: `features/FEAT-001.md#req-f-001`.
- A rule several features use lives in the FEAT that owns it; its `features` lists each of them and each lists it back. A rule with no owner feature that binds the whole project is an ADR.
- The kinds `decision`, `process`, `debt` and `enabler` are read too, so a migrated record keeps its id; new content does not use them. A NEED is never embedded (`needs: false` refuses it): what is still true goes into the FEAT's Problem, Scope or Decisions, and one with no FEAT becomes an issue.

## Migration

For a spec with one file per record. It needs the owner's authorization; a passing parser does not prove the meaning survived.

1. Inventory the sources and the commit: active rules with their values and exceptions, scenarios, choices with their approvals and refused alternatives, open questions, retired ids, inbound links. Read each source before moving it.
2. Write the FEAT as one coherent text. Where records amended each other, carry the rule in force, not both versions. Keep real uncertainty marked; moving text approves nothing. Where rules overlap, name the one scope that applies.
3. Map every old id and link to one place: a record, a section, an ADR, an issue, a guide page, or an explicit retirement.
4. Migrate a pilot first. Compare it with the inventory item by item, then run `CHECK_SPEC`, `TRACE check` and the link check.
5. Remove the sources once the comparison and every reference pass; the commit that held them is the backup. Set `sdd.needs: false`.
6. Report what was compared, what was not, and what still sits in an old folder and why.
