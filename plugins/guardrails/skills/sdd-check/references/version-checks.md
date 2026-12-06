---
description: Greybox and version checks C16-C17; load only when passes or version blocks apply.
kind: detail
---

# Pass and version checks

Full scope only: C16 needs `sdd.passes`; C17 needs a FEAT with `## Versions`. Keep the caller-provided output contract of `../SKILL.md` § 1 a.

| Id | Check | Severity |
|---|---|---|
| C16 | with `sdd.passes` (KIT-094; full scope): a greybox version block whose Plan delta adds Plan § Assets rows or whose Scope sets a feel value (a tunable's final value); a polish block that amends the rule of a REQ its greybox block delivered (only values inside a tunable's range change); a polish block with no `### <same version> greybox` block before it, or written or cut before History holds that block's playtest line with outcome `go` (`../../sdd-review/references/playtest.md`). Routes to `sdd-plan`, a rule change to `sdd-clarify` | high |
| C17 | in a FEAT with `## Versions`: a REQ that joined a version block's Scope after the block reached `planned`, or a task row added after the block's rows were planned with no History line naming it and a defect or a REQ of the block's Scope or an approved decision that names the FEAT (that decision's REQs count as Scope) (full scope). The calling session pastes `TRACE versions <spec_root> --feat FEAT-nnn 2>&1` after `versions=`; each `C17 high` line is one finding, a `C17 not run` line or a missing `versions=` is `high | version check not run`. It reads the FEAT file's git history, so it needs the full history (`fetch-depth: 0` in CI; a shallow clone hides the `planned` commit). It fires on an amendment of a block already planned in an earlier commit: a resync of an open block, a later spec PR, or the `all` audit; a block planned in this change has nothing to compare yet | high |
