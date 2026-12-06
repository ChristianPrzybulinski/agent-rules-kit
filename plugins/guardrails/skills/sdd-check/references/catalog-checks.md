---
description: Enabler and debt checks C18-C19/C25; load only when the project keeps an enabler catalog.
kind: detail
---

# Enabler and debt checks

Full scope and `all`, only with `<spec_root>/enablers/`. With feat-only, C18 does not apply.

| Id | Check | Severity |
|---|---|---|
| C18 | a REQ of the FEAT not `retired`, or a process step whose Rules cite REQs, that no ENB satisfies in its Aggregates or Qualities (full scope, with `docs/spec/enablers/`); tool: Enabler catalog below | high |
| C19 | a Plan § Contract reference `ENB-nnn:<contract>` the catalog lacks or to an ENB the FEAT's `enablers` omits, or a protocol schema or migration no ENB `Schema or file` cell covers; a provided contract with no consumer and no `public` mark; tool: Enabler catalog below | high; medium for no consumer |
| C25 | an open DEBT on an ENB the FEAT's `enablers` lists, whose trigger the FEAT meets (it touches that code, or the debt is due), that no task row pays (cites the DEBT) and no approved DEC the FEAT cites accepts; the calling session pastes `TRACE governance <spec_root> --feat FEAT-nnn 2>&1` (no `--feat` for `all`) after `governance=`, each `C25` line a candidate to judge by its trigger; a missing output, or one that exited 1 (`FAIL:` lines, no view), is `high \| debt check not run`, never no findings | high |

## Enabler catalog

Enabler catalog (full scope and `all`, only when `docs/spec/enablers/` exists). The calling session pastes `TRACE enablers <spec_root> --feat FEAT-nnn 2>&1` (no `--feat` for `all`) after `enablers=` and `TRACE check <spec_root> 2>&1` after `trace=`; both run, since `check` covers the rest of the trace. `enablers` also prints each ENB table error `check` fails, such as a row missing from `providesApis`, as a `FAIL:` line (#356); such an error that both print is one finding. Each `C18`/`C19` line is one finding of its printed severity and blocks by it (`../SKILL.md` § 3: high blocks, medium does not), each `check` failure one `high` finding; the tool exits 1 on any finding, a medium one included, so its exit code is not the verdict. The no-consumer and catalog-file checks read every ENB whatever `--feat` names. A missing `enablers=` is `high | enabler check not run`; a missing `trace=` is the one the Journey and process links check in `workflow-checks.md` finding. Protocol schemas are covered through `sdd.row_checks.protocol.schemas` and migrations through the profile's `sdd.migrations` folders; `--catalog <glob>` adds a folder the profile does not list yet.
