---
description: Stable embedded spec records and lossless migration into a canonical FEAT, with semantic and reference checks.
kind: detail
---

# Embedded records and migration

`single-document.md` defines placement. Use ordinary FEAT sections for new content that needs no independent ID. Use a machine-checked embedded record when preserving externally referenced legacy IDs or when tests, catalogs or tools require a stable REQ/decision ID. This is identity and validation, not a requirement to create a NEED, decision or process for every change.

## Record syntax

A heading contains only the ID. Immediately below it, a fenced `spec-record` YAML block holds `record: <kind>` and the artifact's original metadata, including `id`. The metadata discriminator is `record`, so a requirement keeps its existing `type: functional` or `type: non-functional`. Supported kinds are `requirement`, `decision`, `need`, `process`, `debt` and `enabler`. Preserve required schema fields and explicit statuses; retain FEAT↔REQ links. Never infer approval from the parent FEAT's status.

````markdown
### REQ-F-001
```spec-record
record: requirement
id: REQ-F-001
title: Show the confirmed state
status: approved
type: functional
priority: must
features: [FEAT-001]
source: "Owner approval, 2026-12-05"
created: "2026-12-05"
```
#### Statement
[DECISION] The actor sees the last confirmed state.
#### Verification
- Example: confirmed A, pending B → shows A.
- Counterexample: showing B before confirmation violates this rule.
````

The record body ends at the next heading of the same or shallower depth. Its child headings must be deeper; the reader normalizes them for artifact validation. Never put the FEAT's next top-level section inside a record accidentally. The stable target above is `features/FEAT-001.md#req-f-001`. The containing FEAT's `requirements` lists `REQ-F-001`, and the embedded record's `features` lists `FEAT-001`. IDs are globally unique across files and embedded records; retired IDs remain retired and are never reused.

## Migration gate

1. Inventory the source set and commit: active rules, values/exceptions, scenarios, contracts, choices, approval sources/corrections, rejected alternatives, unresolved questions, retired IDs, delivery proofs and inbound links. Read each source before editing it; one file count is not a semantic inventory.
2. Draft the canonical FEAT as one coherent current specification. Resolve amendments against their approval history: carry the effective rule, not two contradictory versions. Keep obsolete wording as dated history only when it explains the choice. Preserve genuine uncertainty; moving text cannot approve it.
3. Map every old ID and link target to one canonical section/embedded record, explicit retirement or existing shared artifact. A referenced retired ID keeps an addressable retired record with its reason. A routine historical correction needs a History entry, not an active decision. Reusable policy stays in its owning FEAT; consumers link that section without inheriting unrelated exceptions.
4. Validate a representative pilot before deleting or moving canonical sources. A staging copy can isolate the pilot from duplicate source IDs; the final corpus must contain each ID once. Compare every inventory item, then run schema, trace, inbound-link, row and generated-view checks relevant to that project. Inspect generated links: they must target FEAT anchors, not removed files.
5. Keep a recoverable source commit/backup and the old→new map. Remove old sources only after the pilot's semantic review, identity checks, reference rewrites and the required authorization. A rename or concatenation alone is not migration. No redirect file per ID is needed when the resolver and inbound links reach the canonical record; preserve unsupported external file links explicitly instead of claiming they work.
6. Report separately what was verified (commands/results and semantic comparisons), what remains unverified (runtime behavior, external links or approvals), and the next action. Preserve the migration reason and evidence in FEAT History; no claim that a documentation migration changed runtime behavior.

## Shared-rule check

A migration with overlapping rules must name one effective scope. For example, a general explanation policy and a later journal-specific limit cannot become a promise to explain every blocker. Preserve the latest approved exceptions, knowledge boundaries, timing and server authority; recap/NPC consumers only inherit the shared rule they actually cite. Keep an obsolete requirement retired rather than reviving it through a broader summary.
