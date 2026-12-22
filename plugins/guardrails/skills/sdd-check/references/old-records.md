---
description: Checks for a spec that still holds need, journey, process, enabler, requirement or debt files (C1, C12, C18, C19, C21, C22, C25). Never create one.
kind: detail
---

# Old records

Load this only when `<spec_root>` still holds files in `needs/`, `journeys/`, `processes/`, `enablers/`, `requirements/` or `debts/`. They stay valid until the project migrates them (`../../sdd-constitution/references/single-document.md` § Old records); a missing one is never a finding, and no finding asks for a new one.

| Id | Check | Severity |
|---|---|---|
| C1 | a REQ file no FEAT and no open NEED lists, or a one-sided link; an open NEED's Situation with no Refinement row | high |
| C12 | a process state with no exit (unless the Postconditions name it final) or that nothing enters; a decision point without a row per outcome; a step whose rule is prose | high |
| C18 | with enablers: a rule of the FEAT that no ENB lists in Aggregates or Qualities | high |
| C19 | with enablers: a Plan § Contract reference `ENB-nnn:<contract>` the catalog lacks, or to an ENB the FEAT's `enablers` omits; a protocol schema or migration no `Schema or file` cell covers; a provided contract with no consumer and no `public` mark | high; medium for no consumer |
| C21 | one contract provided by two ENBs: one provides it, the other lists it in Required contracts | high |
| C22 | two processes with the same flow from the same start: keep one, the other cites it | high once judged |
| C25 | an open DEBT on an ENB the FEAT lists, whose trigger the FEAT meets, that no task row pays and no approved decision accepts | high |

## Inputs the calling session pastes

- `trace=`: `TRACE check <spec_root> 2>&1`, whenever journeys, processes or enablers exist. Each failure line is one `high` finding; without it, `high | trace check not run`. A step's `—` in `Implemented by` or `Proven by` is accepted while an open NEED lists its journey or process. A step that cites `PROC-nnn` or `PROC-nnn S<a>–S<b>` is checked through that process; "as in J-nn" without its own links is a finding.
- `enablers=`: `TRACE enablers <spec_root> --feat FEAT-nnn 2>&1` (no `--feat` for `all`), with enablers. Each `C18`/`C19` line is one finding of its printed severity; the exit code is not the verdict. The same error from `check` and `enablers` counts once. Without it, `high | enabler check not run`.
- `governance=`: `TRACE governance <spec_root> --feat FEAT-nnn 2>&1`, with enablers and debts. Judge each `C25` line by its trigger; a missing output or a `FAIL:` line is `high | debt check not run`.
- `similar=` also prints C21 and C22 lines (`duplicates.md`); with processes or enablers its missing output is high.

An amended record follows the change in the same PR: a journey or process step names the row and the test that build it, a changed contract updates its ENB row and its consumer's, a paid DEBT is closed, and `TRACE generate` rewrites `traceability.md` where the project keeps it.
