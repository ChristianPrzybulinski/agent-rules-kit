#!/usr/bin/env python3
"""Journey traceability for a project's spec directory (journeys <-> FEAT <-> REQ <-> tests).

  spec_trace.py check SPEC             fail on a broken journey link, a FEAT<->REQ asymmetry or a
                                       stale SPEC/traceability.md; with `sdd.spec_index`, also on a REQ or
                                       journey file without a linked row in SPEC/spec.md, or a row linking
                                       a missing one
  spec_trace.py generate SPEC          rewrite SPEC/traceability.md from the FEAT, REQ and journey files
  spec_trace.py impact SPEC BASE HEAD  markdown: the journey steps and tests a BASE...HEAD diff touches
  spec_trace.py checklist SPEC J-NN [J-NN ...] [--out FILE] [--force]
                                       one owner checklist per approved journey, to stdout (never committed)
  spec_trace.py sync-status SPEC [--write] [--backlog OWNER/NAME]
                                       `sdd.tracker: github` only: legacy task row Status from its issue and
                                       the PRs that close it (sdd-tasks/references/task-issue.md § States),
                                       then each FEAT's status as `status` derives it; under `sdd.flow:
                                       feat-only` a FEAT's status from its PR (KIT-100); dry run without --write;
                                       --write sets `updated` to today in every FEAT file it writes
  spec_trace.py mark-done SPEC FEAT-NNN Tn [--pr REPO#N]
                                       set the task row's Status to `done` and append a History line;
                                       refused under `sdd.row_status: github` (KIT-121)
  spec_trace.py clear-row-status SPEC [--write] [--backlog OWNER/NAME]
                                       `sdd.row_status: github` only (KIT-121): `—` in the Status cell of every
                                       row that has an issue, unless the cell says cancelled or superseded; dry
                                       run without --write
  spec_trace.py status SPEC [--write]  derive each FEAT's status from its task rows (in-progress at most);
                                       fail on a mismatch or a validated/delivered FEAT with an open row,
                                       or with --write rewrite `status` and `updated` (set to today in every
                                       FEAT it rewrites, one already dated today included) and add the History
                                       line `status: <old> -> in-progress (<rows>)`, whether a doing or a
                                       done row moved it (intended since #247: every move is recorded);
                                       under `sdd.row_status: github` (KIT-121) rows live on GitHub: `status`
                                       reads none and --write is refused (sync-status --write moves FEATs)
  spec_trace.py validate SPEC FEAT-NNN --at SHA [--check]
                                       sdd-review: every row done, a `## Closure` record, every step of a
                                       journey its NEEDs list filled; then `validated`, or `delivered` under
                                       `release: merge` (spec.md `sdd:`, the default)
  spec_trace.py deliver SPEC FEAT-NNN --in VERSION
                                       sdd-release: `validated` to `delivered`
  spec_trace.py lint SPEC [FEAT-NNN]   sdd-review's closure lint on FEAT-NNN, or on every validated or
                                       delivered FEAT: stale markers ("Not verified", an Audit "Pending",
                                       [PROPOSAL] in Scope, [HYPOTHESIS] in Open questions or a done row,
                                       "until/once Tn" with Tn done, a Plan row count that differs from the
                                       table) and each listed REQ's proving test missing from its trace row
  spec_trace.py enablers SPEC [--feat FEAT-NNN] [--catalog GLOB ...]
                                       the C18 and C19 findings of sdd-check over the ENBs (KIT-095); off, exit 0,
                                       without SPEC/enablers/
  spec_trace.py versions SPEC [--feat FEAT-NNN]
                                       each version block's status and rows, the FEATs of each process, and the C17
                                       findings of sdd-check (KIT-096); off, exit 0, without a `## Versions` FEAT
  spec_trace.py similar SPEC           the duplicate findings (C21, C24; exit 1) and candidates (C20, C22, C23;
                                       exit 0) of sdd-check (KIT-097)
  spec_trace.py governance SPEC [--feat FEAT-NNN]
                                       read-only view (KIT-099): approval keys and protected paths of the profile,
                                       decisions by kind, owners, tech processes with trigger and last run (latest
                                       `- YYYY-MM-DD: run` History line), debts with payment state, and sdd-check C25
                                       (an open FEAT on an ENB with an open debt that no row of its Tasks table cites
                                       and no approved decision it cites accepts); exit 0 whatever C25 lists
  spec_trace.py catalog SPEC --out FILE [--force]
                                       the ENBs as Backstage catalog-info.yaml (KIT-098), written to FILE (never inside
                                       the kit); off, exit 0, without SPEC/enablers/
  spec_trace.py diagram SPEC PROC-NNN  a Mermaid flowchart of the process's main and alternative steps, to stdout

Our pattern (KIT-098, skill sdd-constitution references/pattern.md): with processes or enablers, traceability.md
ends with the Links (SysML) view, naming each link derive, refine, satisfy, verify or allocate; a spec with neither
renders it as before.

SPEC is optional everywhere and defaults to docs/spec under the working directory, so `impact BASE HEAD`
and `sync-status` run as a review loop calls them. Options (before the command): `--repo NAME` (repeatable)
adds a clone name a `Proven by` test path may be rooted at, and `--date` fixes the date written by
mark-done/status --write/sync-status --write/validate/deliver (default: today).

FEAT status (KIT-069): task rows derive `in-progress` at most. `validated` and `delivered` are written only by
`validate` and `deliver`, each with its History line, which check_spec.py requires; a FEAT that reaches `delivered`
moves each NEED whose listed FEATs are all delivered and cover its REQs to `delivered` too.

Journeys live in <spec>/journeys/J-NN.md. Every markdown table whose first header cell is `Step` is a
step table. Row ids: `S<n>` main path, `A<n>` alternative path (column `At` names its main step),
`P<n>` prerequisite. Cells: `Rules` holds REQ ids only, `Implemented by` holds `FEAT-nnn Tn` refs only,
`Proven by` holds test refs — `FEAT-nnn Tn` test tasks, backticked paths rooted at a clone name, and an
optional trailing `manual: <check>`. Journeys are written in sdd-clarify, before the FEAT and its tasks
exist, so a main or alternative step may hold a literal `—` in `Implemented by` and `Proven by` while a
NEED in <spec>/needs/ that lists the journey in `journeys` is open (not delivered, rejected, merged,
routed or parked, and its listed FEATs have not yet all delivered every REQ it lists); once none is, both cite refs. Without needs/ nothing waits. A prerequisite row, an
empty cell and a journey with no main step always fail.

Processes (KIT-090) live in <spec>/processes/PROC-nnn.md, frontmatter `id`, `title`, `status`, `owner` and
`kind` (`product` or `tech`). A process holds one reusable functional flow; its step tables follow the journey rules
above (a `—` waits while an open NEED lists the process in `processes`), and one process may cite the tasks of many
FEATs. A journey main or alternative step whose action cell cites `PROC-nnn` (every step) or `PROC-nnn S<a>–S<b>` (the
main steps S<a> to S<b> in table order and the alternatives whose `At` is one of them; a hyphen works too) holds `—` in
Rules, Implemented by and Proven by: it takes the cited steps' rules, tasks and tests, so the matrix, the impact and
the closure expand it, and the checklist lists each cited step as its own row (KIT-092). A prerequisite or a process step never cites a process. With processes, traceability.md adds
the Processes, Rules → processes → tests and Tasks → processes views; a spec without processes/ renders it as before.

Enablers (KIT-095) live in <spec>/enablers/ENB-nnn.md (check_spec.py checks the frontmatter). Each holds the
tables Aggregates (`Rules`: REQ-F ids), Events (`Direction` publishes or consumes, `Contract` an own contract or `—`),
Provided contracts (`Contract`, `Kind` among CONTRACT_KINDS, `Accessed at`, `Schema or file`, `Version`, `Consumers`),
Required contracts (`Contract`, `Kind`, `From`: the ENB that provides it, `Used for`) and Qualities (`Rules`: REQ-NF
ids). `providesApis` and `consumesApis` hold exactly the ids of the two contract tables. An ENB satisfies the REQs its
Aggregates and Qualities rows cite. With enablers, traceability.md adds the Enablers view (each ENB's contracts, the
REQs it satisfies, and the FEATs, decisions and debts whose `enablers` names it: its generated History and Decisions)
and the Contracts view, and is required. `enablers` reports, over the open FEATs or the one --feat names:
  C18 high    a REQ of the FEAT not `retired`, or a process step whose Rules cite REQs, that no ENB satisfies;
  C19 high    a Plan § Contract reference `ENB-nnn:<contract>` the catalog lacks, or to an ENB the FEAT's `enablers`
              does not list; a file under sdd.row_checks.protocol.schemas or an sdd.migrations folder of the
              profile, or matching a --catalog glob, that no `Schema or file` cell covers. All are rooted at the
              repository (no leading `/`, no `..`; a bad one fails with exit 1), a trailing `**` covers the files under it, and
              the walk never enters a folder whose name starts with `.`;
  C19 medium  a provided contract no ENB requires whose Consumers cell is empty or `—`.
It also prints each ENB table error `check` fails as a `FAIL:` line (#356: the two commands agree), and exits 1 on a
finding or such an error. A spec without enablers/ checks and renders as before. Both tools read enablers/ENB-*.md and
processes/PROC-*.md only (check_spec.NAMED_FILES), so a folder README.md is no record.

Every command exits 1, with one `FAIL: <file>: <why>` line and no traceback, on a spec file it cannot read: not UTF-8
or frontmatter that is no YAML (#356); `governance` lists every such record. A frontmatter that is no mapping stays a
`check` finding on a journey, process or ENB, and a FEAT, REQ, NEED, decision or debt with one is skipped.

Versioned FEATs (KIT-096): a FEAT with `## Versions` is one use case (one actor, one goal) for the project's life,
with one `### <version>` block per project version (check_spec.py checks the blocks' shape). Its last block is the
open one: `status`, `status --write`, `sync-status`, `validate` and `deliver` derive and write the FEAT's status from
that block's rows alone and keep the block's `Status:` line equal to it, and `validate` reads the block's `#### Closure`.
`check` adds, for each versioned FEAT, its `processes` step ranges (`PROC-nnn`, `PROC-nnn S<a>–S<b>` as a journey
citation expands, `PROC-nnn S<n>`, `PROC-nnn A<n>` or `A<a>–A<b>`), each block name against the profile's
`release.versioning` (`semver`: `0.3.0`, `0.3 greybox`; `milestone`: `M5`) and the anti-bucket rule on each open block:
a block row that a process step outside the declared steps cites, a Scope REQ that only such steps cite, or an ENB the
FEAT's `enablers` omits fails. `versions` reads the FEAT file's git history: a REQ in a block's Scope that the block's
first committed `planned` (or later) version did not hold, and a row its first committed version with rows at `planned`
or later did not hold, are C17 findings, unless a History line names the row and a defect or a REQ of that Scope, or
names the REQ or row and an approved decision naming the FEAT (accepted REQs count as Scope for rows). A spec without
a versioned FEAT checks and renders as before.

Duplicates (KIT-097): `similar` compares words after one normalization (casefold, claim tags and punctuation removed,
stop words dropped, order ignored) and prints one line per pair, then a summary line. Findings, exit 1: C21 a contract
id two ENBs provide; C24 a REQ in the Scope of two open blocks (a versioned FEAT's last block while not validated,
delivered or cancelled; a FEAT without `## Versions` takes no part). Candidates a reader judges, exit 0: C20
two REQs with the same actor, trigger and result (a statement "The system must <result>, when <trigger>, for
<actor>."), else the same statement words, else the same title words; C22 two processes with the same Trigger words and
an Actors line in common; C23 two FEATs with the same `- Use case:` words in Scope, or a process step both declare.
Retired REQs and processes and cancelled FEATs take no part. It reads only; `check` and the matrix are unchanged.

A test path's first segment names the clone it lives in: the spec's own repository (its directory name)
or a directory beside it — clones sit side by side on the machine that writes journeys — plus any
`--repo` names for clones CI does not check out. A path rooted at the spec's own repository must match
a file in it; other roots are format-checked only until the project's journey CI runs them. With
`sdd.components` (one repository, a folder per component; KIT-073) a path may also start with a component
name or a top-level path of the repository: a path in a component folder other than `.` needs only that
folder, since its row may write the test; any other path must match a file.

When a FEAT names its canonical `issue`, its task table owns the individual row states: sync-status preserves
them regardless of the shared issue's labels, closure or closing PRs, and derives only the FEAT aggregate status.
Rows record their own execution/merge evidence; an issue closing never proves that every row was delivered.
Without that field, legacy task issues still sync as below. An old `card` alone does not change that legacy mode.

sync-status (KIT-073) reads `sdd.github`: the backlog repository (default: the origin remote), the other
repositories whose PRs close its issues, its earlier names, and the blocked and progress labels. It lists
every issue and every PR once per repository through `gh api` (no per-issue request). A row's `Item` cell (KIT-068:
`#N`, or `OWNER/NAME#N` of the backlog or an earlier name) names its issue and wins over any title, so a renamed issue
keeps its row; a row without one falls back to the issues titled `[FEAT-nnn Tn]` or `[FEAT-nnn T1+T2]`. A `gh` failure
or a missing backlog repository exits 2, like a refused `sdd` block (KIT-080); a repository whose issues cannot be
listed freezes the rows that cite it, with a WARN and exit 0 (KIT-112). A member issue closed as not planned that a
bundle names in its title (`— bundled with FEAT-nnn Tn #N`) follows the bundle. A row is `done` once a
merged PR closes its issue; a closed issue then keeps the row (a warning) or, closed as not planned, makes it
`cancelled` (a `done` row stays), whatever labels it still carries; an open one is `blocked` with a blocked
label, `doing` with an open PR or a progress label, else `todo`. A `superseded` or `cancelled` row is never
rewritten. It never writes a FEAT's `validated` or `delivered`. --write also refreshes traceability.md, the
Status cell of each FEAT row in spec.md and, where their markers are, the `<!-- sync-status:begin -->` ...
`<!-- sync-status:end -->` block (in-progress FEATs) and the `<!-- sync-counts:begin -->` ...
`<!-- sync-counts:end -->` block (`N FEATs: n `status`, …`, proposed and cancelled FEATs named).

FEAT-only flow (KIT-100): FEAT files are `<sdd.id_prefix.feature>-*.md` (default FEAT). Under `sdd.flow: feat-only` a
FEAT has no REQ and no task rows and is its own item, so sync-status derives its status from its PR: the one its `pr`
field names (`#N` or `OWNER/NAME#N` of the backlog, an earlier name or a PR repository), else a PR whose body closes
its `issue`. An open PR moves a proposed or planned FEAT to `in-progress`, a merged one moves it to `delivered`, each
with the History line `- <date> pr: <status> (<repo>#N open|merged)`, which check_spec.py accepts as the delivery
record; a PR closed without a merge only warns. A delivered or cancelled FEAT, and a record whose status is not a FEAT
status (a project's older records), is never rewritten.

Run it after the frontmatter lint (`check_spec.py`), which this file is synced next to by
platforms/tools/sync-project.sh and which resolves the `sdd` block it reads. Upstreamed from a consumer
project's tools/spec-trace implementation (KIT-073 added sync-status, checklist and the index check).
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from fnmatch import fnmatchcase
from pathlib import Path
from typing import Iterable, Literal

import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check_spec  # noqa: E402  (the sdd parameters, resolved from .ai-kit.yaml)
from spec_records import (  # noqa: E402
    RecordPath, embedded_paths, project_document, projected_text, read_records, reuse_record_parses,
)

MATRIX = "traceability.md"

REQ_ID = re.compile(r"REQ-(?:F|NF)-\d{3,}")
TASK_REF = re.compile(r"FEAT-\d{3,} T\d+")
TASK_ROW = re.compile(r"^\| (T\d+) \|")
JOURNEY_FILE = re.compile(r"^(J-\d{2,})(?:-[a-z0-9-]+)?$")
JOURNEY_ID = re.compile(r"^J-\d{2,}$")
PROCESS_FILE = re.compile(r"^(PROC-\d{3,})(?:-[a-z0-9-]+)?$")
PROCESS_ID = re.compile(r"^PROC-\d{3,}$")
PROC_CITE = re.compile(r"PROC-\d{3,}(?:\s+[SAP]\d+(?:\s*[–-]\s*[SAP]\d+)?)?")  # what a step's action cell cites
PROC_RANGE = re.compile(r"^(PROC-\d{3,})(?: S(\d+)\s*[–-]\s*S(\d+))?$")  # the forms a citation may take
STEP_ID = re.compile(r"^[SAP]\d+$")
TEST_PATH = re.compile(r"^([A-Za-z0-9][A-Za-z0-9_.-]*)/\S+$")
BACKTICKED = re.compile(r"`([^`]+)`")
MANUAL = re.compile(r"manual:\s*(.+)$")
SEPARATORS = re.compile(r"<br>|[\s,·;—]+")
PR_REF = re.compile(r"^[\w.-]+#\d+$")
UNESCAPED_PIPE = re.compile(r"(?<!\\)\|")
CODE_SPAN = re.compile(r"(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)")
ROW_TOKEN = re.compile(CODE_SPAN.pattern + r"|\\.|\|")
STATUS_CLOSED = ("validated", "delivered")
STATUS_FROZEN = STATUS_CLOSED + ("cancelled",)
VALIDATE_FROM = ("clarified", "planned", "in-progress")
ROW_CLOSED = ("done", "superseded", "cancelled")  # superseded: replaced by another row; cancelled: a resync removed
# its work (KIT-068); both close like a done row
NEED_SETTLED = ("delivered", "rejected", "merged", "routed", "parked")
PENDING = "—"
JOURNEY_STATUS = ("proposed", "approved", "retired")
JOURNEY_FIELDS = ("id", "title", "status", "owner", "created", "updated")
PROCESS_FIELDS = ("id", "title", "status", "owner", "kind")
PROCESS_KINDS = ("product", "tech")
MAIN_COLUMNS = ("Rules", "Implemented by", "Proven by")
TEXT_SKIP = ("Step", "At", "Implemented by", "Rules", "Proven by")
STAGE = re.compile(r"\bstage ([A-Z][A-Za-z0-9-]*\d)\b")
INDEX_LINK = re.compile(r"\]\(([^)]+)\)")
ROW_FROZEN = ("superseded", "cancelled")  # sync-status never reopens a dropped row
ISSUE_TITLE = re.compile(r"^\[(FEAT-\d{3,}) (T\d+(?:\+T\d+)*)\]")
SYNC_BEGIN, SYNC_END = "<!-- sync-status:begin -->", "<!-- sync-status:end -->"
COUNTS_BEGIN, COUNTS_END = "<!-- sync-counts:begin -->", "<!-- sync-counts:end -->"
# feature.schema.json `status`, in lifecycle order; the counts line names the FEATs of the LISTED ones
FEAT_STATUSES = ("proposed", "clarified", "planned", "in-progress", "validated", "delivered", "cancelled")
COUNTS_LISTED = ("proposed", "cancelled")
REMOTE = re.compile(r"github\.com[:/]([\w.-]+/[\w.-]+?)(?:\.git)?/?$")
ENABLER_ID = re.compile(r"^ENB-\d{3,}$")  # KIT-095
CONTRACT_ID = re.compile(r"^[a-z0-9]+(?:[._-][a-z0-9]+)*$")  # enabler.schema.json providesApis items
CONTRACT_REF = re.compile(r"\b(ENB-\d{3,}):([a-z0-9]+(?:[._-][a-z0-9]+)*)")  # a Plan § Contract reference
CONTRACT_KINDS = ("api", "message", "event", "job", "file", "table", "content", "config")
EVENT_DIRECTIONS = ("publishes", "consumes")


@dataclass
class Step:
    journey: str      # the journey or process (PROC-nnn) the step belongs to
    id: str
    at: str | None = None
    rules: list[str] = field(default_factory=list)
    tasks: list[str] = field(default_factory=list)
    tests: list[str] = field(default_factory=list)
    manual: str | None = None
    runbook: bool = False  # a `kind: tech` step a person runs: `—` in Implemented by, a `manual:` Proven by (#360)
    action: str = ""
    cites: str | None = None  # the PROC-nnn a journey step cites; its rules, tasks and tests come from `expands`
    expands: list = field(default_factory=list)

    @property
    def ref(self):
        return f"{self.journey} {self.id}"


@dataclass
class Spec:
    root: Path        # the clone the spec lives in
    spec_dir: Path    # the spec directory itself (<root>/docs/spec in the usual layout)
    repos: set        # valid test-path roots: own clone name + sibling clones + --repo extras
    feats: dict = field(default_factory=dict)     # FEAT id -> {"path", "requirements", "tasks": {Tn: row}}
    reqs: dict = field(default_factory=dict)      # REQ id -> {"path", "features", "title", "status"}
    journeys: dict = field(default_factory=dict)  # J id -> {"path", "title", "status", "steps"}
    processes: dict = field(default_factory=dict)  # PROC id -> {"path", "title", "status", "kind", "steps"}
    open_needs: dict = field(default_factory=dict)  # J or PROC id -> ids of the open NEEDs whose `journeys` or
    # `processes` list it
    enablers: dict = field(default_factory=dict)  # ENB id -> load_enabler's record (KIT-095)
    enabler_links: dict = field(default_factory=dict)  # ENB id -> {"feature"|"decision"|"debt": [(id, status)]}
    enabler_errors: list = field(default_factory=list)  # the `errors` load_enablers added, which `enablers` fails too
    errors: list = field(default_factory=list)
    params: dict = field(default_factory=dict)      # the resolved `sdd` block of spec.md (check_spec.py)
    param_errors: list = field(default_factory=list)
    record_errors: list = field(default_factory=list)

    @property
    def steps(self):
        return [s for j in self.journeys.values() for s in j["steps"]]

    @property
    def process_steps(self):
        return [s for p in self.processes.values() for s in p["steps"]]

    @property
    def all_steps(self):
        """Journey steps, then process steps: the same list as `steps` in a spec without processes."""
        return self.steps + self.process_steps


def natural_key(text):
    return [int(part) if part.isdigit() else part for part in re.split(r"(\d+)", text)]


class SpecFileError(Exception):
    """A spec file no command can read (#356): main prints it as one `FAIL:` line and exits 1, never a traceback."""


def split_frontmatter(text):
    """Return (frontmatter dict, body) or (None, text) when the file has no closed frontmatter; SpecFileError on
    frontmatter that is no YAML."""
    lines = text.splitlines()
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        return None, text
    end = lines.index("---", 1)
    try:
        data = yaml.safe_load("\n".join(lines[1:end]))
    except yaml.YAMLError as e:
        raise SpecFileError(f"frontmatter is not valid YAML ({' '.join(str(e).split())})") from e
    return data or {}, "\n".join(lines[end + 1:])


def read_spec(spec, path):
    """(frontmatter, body) of a spec file, as split_frontmatter gives them; SpecFileError naming the file when it is
    not UTF-8, cannot be read or holds frontmatter that is no YAML (#356). A frontmatter that is no mapping comes back
    as it is: each caller reports or skips it as before."""
    where = path.relative_to(spec.root) if path.is_relative_to(spec.root) else path
    try:
        data, body = split_frontmatter(path.read_text(encoding="utf-8"))
    except UnicodeDecodeError as e:
        raise SpecFileError(f"{where}: not UTF-8 ({e.reason} at byte {e.start})") from e
    except OSError as e:
        raise SpecFileError(f"{where}: unreadable ({e.strerror or e})") from e
    except (SpecFileError, ValueError) as e:
        raise SpecFileError(f"{where}: {e}") from e
    return data, body


def task_rows(body):
    rows = {}
    for line in body.splitlines():
        m = TASK_ROW.match(line)
        if m:
            rows[m.group(1)] = line
    return rows


def row_parts(line: str) -> list[str]:
    """Split unescaped pipes outside code spans, keeping whitespace for table rewrites."""
    parts, start = [], 0
    for token in ROW_TOKEN.finditer(line):
        if token.group() == "|":
            parts.append(line[start:token.start()])
            start = token.end()
    return parts + [line[start:]]


def row_cells(line: str) -> list[str]:
    return [cell.strip() for cell in row_parts(line.strip())[1:-1]]


def status_column(body):
    """Return the index of the `Status` cell of the task table, or None when it has none."""
    for line in body.splitlines():
        if line.startswith("| ID |"):
            header = row_cells(line)
            if "Status" in header:
                return header.index("Status")
    return None


def task_items(body):
    """{Tn: Item cell} of the task table (KIT-068): the first `| ID |` table with an `Item` column, so an `| ID |`
    table without one above it (the acceptance table) is skipped; {} when no such table exists."""
    for line in body.splitlines():
        if line.startswith("| ID |"):
            header = row_cells(line)
            if "Item" not in header:
                continue
            column = header.index("Item")
            return {tid: cells[column] for tid, row in task_rows(body).items()
                    if len(cells := row_cells(row)) > column}
    return {}


def task_statuses(body):
    column = status_column(body)
    if column is None:
        return {}
    return {tid: cells[column] for tid, line in task_rows(body).items()
            if len(cells := row_cells(line)) > column}


def repo_root(spec_dir: Path) -> Path:
    """The clone the spec lives in: git's toplevel, else `x/docs/spec` -> `x`, else the spec's parent."""
    shown = subprocess.run(["git", "-C", str(spec_dir), "rev-parse", "--show-toplevel"],
                           capture_output=True, text=True)
    if shown.returncode == 0:
        return Path(shown.stdout.strip())
    if spec_dir.parent.name == "docs":
        return spec_dir.parent.parent
    return spec_dir.parent


def test_roots(root: Path, extra: Iterable[str]) -> set:
    """The names a `Proven by` path may be rooted at: this clone's directory name, every directory
    beside it (clones sit side by side on the machine that writes journeys) and the --repo extras."""
    roots = {root.name, *extra}
    try:
        roots |= {p.name for p in root.parent.iterdir() if p.is_dir() and not p.name.startswith(".")}
    except OSError:
        pass
    return roots


def schemas_dir() -> Path:
    """spec.schema.json beside this file (the synced copy) or in the kit's platforms/ci/schemas."""
    return next((d for d in (HERE / "schemas", HERE.parent / "schemas") if (d / "spec.schema.json").is_file()),
                HERE / "schemas")


PARAMS_REFUSED = "the profile's sdd section refused (profile.py resolve --section sdd)"


def load_params(spec_dir: Path) -> tuple:
    """The resolved `sdd` section and its errors: check_spec.load_params reads the profile, `.ai-kit.yaml` (KIT-087);
    ({}, [why]) without the schema."""
    folder = schemas_dir()
    if not (folder / "spec.schema.json").is_file():
        return {}, [f"no spec.schema.json beside {Path(__file__).name}"]
    return check_spec.load_params(spec_dir, folder)


@reuse_record_parses()
def load(spec_dir: Path, extra_repos: Iterable[str] = ()) -> Spec:
    spec_dir = spec_dir.resolve()
    root = repo_root(spec_dir)
    spec = Spec(root=root, spec_dir=spec_dir, repos=test_roots(root, extra_repos))
    spec.params, spec.param_errors = load_params(spec_dir)
    for path in sorted((spec_dir / "features").glob(feat_glob(spec))):  # KIT-100: sdd.id_prefix.feature
        path = RecordPath(path)
        data, body = read_spec(spec, path)
        if isinstance(data, dict) and data.get("id"):
            spec.feats[data["id"]] = {"path": path, "requirements": data.get("requirements") or [],
                                      "tasks": task_rows(body), "status": data.get("status"),
                                      "task_status": task_statuses(body), "task_item": task_items(body),
                                      "issue": data.get("issue") or "",
                                      "title": data.get("title", data["id"])}
            spec.feats[data["id"]].update(feat_versions(data, body))
    for path in record_paths(spec_dir, "requirements", "REQ-*.md"):
        data, _ = read_spec(spec, path)
        if isinstance(data, dict) and data.get("id"):
            spec.reqs[data["id"]] = {"path": path, "features": data.get("features") or [],
                                     "title": data.get("title", ""), "status": data.get("status")}
    load_open_needs(spec, spec_dir / "needs")
    for path in record_paths(spec_dir, "processes", "PROC-*.md"):
        load_process(spec, path)  # before the journeys, whose steps may cite a process
    for path in sorted((spec_dir / "journeys").glob("J-*.md"), key=lambda p: natural_key(p.name)):
        load_journey(spec, path)
    load_enablers(spec)
    check_record_duplicates(spec)
    return spec


RECORD_KINDS = {"requirements": "requirement", "decisions": "decision", "needs": "need",
                "processes": "process", "debts": "debt", "enablers": "enabler"}


def record_paths(spec_dir: Path, sub: str, pattern: str) -> list:
    """The same logical records regardless of their standalone or embedded storage."""
    folder = spec_dir / sub
    paths = check_spec.named_files(spec_dir, sub) if sub in check_spec.NAMED_FILES else \
        list(folder.glob(pattern) if sub == "needs" else folder.rglob(pattern))
    try:
        paths += embedded_paths(spec_dir, RECORD_KINDS[sub]) if sub in RECORD_KINDS else []
    except (ValueError, OSError) as error:
        raise SpecFileError(str(error)) from error
    if sub == "features":
        paths = [RecordPath(path) for path in paths]
    return sorted(paths, key=lambda path: natural_key(path.name))


def check_record_duplicates(spec: Spec) -> None:
    seen = {}
    for sub, pattern in (("features", feat_glob(spec)), ("requirements", "REQ-*.md"),
                         ("decisions", "*.md"), ("needs", "NEED-*.md"), ("debts", "*.md"),
                         ("processes", "PROC-*.md"), ("enablers", "ENB-*.md")):
        for path in record_paths(spec.spec_dir, sub, pattern):
            try:
                data, _ = read_spec(spec, path)
            except SpecFileError:
                continue  # the owning view reports unreadable standalone governance records
            rid = data.get("id") if isinstance(data, dict) else None
            if not rid:
                continue
            if rid in seen:
                error = f"{path}: duplicate id {rid} (also in {seen[rid]})"
                spec.errors.append(error)
                spec.record_errors.append(error)
            seen[rid] = path


def listed(data: dict, key: str) -> list:
    value = data.get(key) or []
    return [str(v) for v in (value if isinstance(value, list) else [value])]


def delivered_by_its_feats(spec: Spec, need: dict) -> bool:
    """A NEED whose listed FEATs are all delivered and cover every REQ it lists no longer holds a step's `—`, even
    before its own status moves to delivered (validate or deliver moves it, KIT-069; older NEEDs may lag)."""
    feats = listed(need, "features")
    if not feats or any(f not in spec.feats or not check_spec.feat_delivered_for(
            need, spec.feats[f]["status"], spec.feats[f]["requirements"], spec.feats[f].get("versions")) for f in feats):
        return False
    covered = {str(r) for f in feats for r in delivered_reqs(spec.feats[f])}
    return set(listed(need, "requirements")) <= covered


def load_open_needs(spec: Spec, needs_dir: Path) -> None:
    """Map each journey and process to the open NEEDs that list it; check_spec.py validates the NEED files."""
    for path in record_paths(needs_dir.parent, "needs", "NEED-*.md"):
        data, _ = read_spec(spec, path)
        if not isinstance(data, dict) or not data.get("id") or data.get("status") in NEED_SETTLED:
            continue
        if delivered_by_its_feats(spec, data):
            continue
        for key in ("journeys", "processes"):
            for jid in listed(data, key):
                spec.open_needs.setdefault(jid, []).append(str(data["id"]))


def load_journey(spec, path):
    where = path.relative_to(spec.root)
    data, body = read_spec(spec, path)
    if not isinstance(data, dict):
        spec.errors.append(f"{where}: frontmatter missing, not closed by --- or not a mapping")
        return
    for key in JOURNEY_FIELDS:
        if key not in data:
            spec.errors.append(f"{where}: required field missing: {key}")
    jid = str(data.get("id", ""))
    name = JOURNEY_FILE.match(path.stem)
    if not JOURNEY_ID.match(jid):
        spec.errors.append(f"{where}: id {jid!r} does not match J-NN")
        return
    if not name or name.group(1) != jid:
        spec.errors.append(f"{where}: id={jid} != file name prefix")
    if data.get("status") not in JOURNEY_STATUS:
        spec.errors.append(f"{where}: status={data.get('status')!r} not in {list(JOURNEY_STATUS)}")
    if jid in spec.journeys:
        spec.errors.append(f"{where}: duplicate id {jid}")
        return
    steps = parse_steps(spec, jid, body)
    goal = section(body, "Goal")
    spec.journeys[jid] = {"path": path, "title": data.get("title", ""), "status": data.get("status"),
                          "steps": steps, "preconditions": section(body, "Preconditions"),
                          "stage": next(iter(STAGE.findall(goal)), "")}


def load_process(spec, path):
    """A PROC-nnn file (KIT-090): frontmatter as check_spec.py reads it, then its step tables."""
    where = path.relative_to(spec.root)
    data, body = read_spec(spec, path)
    if not isinstance(data, dict):
        spec.errors.append(f"{where}: frontmatter missing, not closed by --- or not a mapping")
        return
    for key in PROCESS_FIELDS:
        if key not in data:
            spec.errors.append(f"{where}: required field missing: {key}")
    pid = str(data.get("id", ""))
    name = PROCESS_FILE.match(path.stem)
    if not PROCESS_ID.match(pid):
        spec.errors.append(f"{where}: id {pid!r} does not match PROC-nnn")
        return
    if not name or name.group(1) != pid:
        spec.errors.append(f"{where}: id={pid} != file name prefix")
    if data.get("status") not in JOURNEY_STATUS:
        spec.errors.append(f"{where}: status={data.get('status')!r} not in {list(JOURNEY_STATUS)}")
    if "kind" in data and data.get("kind") not in PROCESS_KINDS:
        spec.errors.append(f"{where}: kind={data.get('kind')!r} not in {list(PROCESS_KINDS)}")
    if pid in spec.processes:
        spec.errors.append(f"{where}: duplicate id {pid}")
        return
    spec.processes[pid] = {"path": path, "title": data.get("title", ""), "status": data.get("status"),
                           "kind": data.get("kind"), "steps": []}  # registered first: a step reads its kind
    spec.processes[pid]["steps"] = parse_steps(spec, pid, body)


def section(body, name):
    """The text under `## name` up to the next `## ` heading, stripped; empty when the section is absent."""
    lines, found = [], False
    for line in body.splitlines():
        if line.startswith("## "):
            if found:
                break
            found = line[3:].strip() == name
        elif found:
            lines.append(line)
    return "\n".join(lines).strip()


def markdown_tables(body):
    """Yield (header cells, rows of cells) for every markdown table in body."""
    block = []
    for line in body.splitlines() + [""]:
        if line.startswith("|"):
            block.append([cell.strip() for cell in line.strip().strip("|").split("|")])
        elif block:
            if len(block) >= 2:
                yield block[0], block[2:]
            block = []


def parse_steps(spec, jid, body):
    steps, seen = [], set()
    for header, rows in markdown_tables(body):
        if not header or header[0] != "Step":
            continue
        for cells in rows:
            row = dict(zip(header, cells))
            step = parse_step(spec, jid, row, header)
            if step is None:
                continue
            if step.id in seen:
                spec.errors.append(f"{jid} {step.id}: duplicate step id")
            seen.add(step.id)
            steps.append(step)
    main_ids = {s.id for s in steps if s.id.startswith("S")}
    for step in steps:
        if step.id.startswith("A") and step.at not in main_ids:
            spec.errors.append(f"{step.ref}: At={step.at!r} is not a main step (S<n>) of {jid}")
    if not main_ids:
        spec.errors.append(f"{jid}: no main step (S<n>) found in a Step table")
    return steps


def parse_step(spec, jid, row, header):
    sid = row.get("Step", "")
    if not STEP_ID.match(sid):
        spec.errors.append(f"{jid}: step id {sid!r} does not match S<n>, A<n> or P<n>")
        return None
    action = next((v for k, v in row.items() if k not in TEXT_SKIP), "")
    step = Step(journey=jid, id=sid, at=row.get("At") or None, action=action)
    cites = PROC_CITE.findall(action)
    if cites and PROCESS_ID.match(jid):
        spec.errors.append(f"{step.ref}: a process step cannot cite a process ({', '.join(cites)})")
    elif cites:
        return citing_step(spec, step, row, cites)
    if "Implemented by" not in header:
        spec.errors.append(f"{step.ref}: table has no 'Implemented by' column")
        return step
    step.tasks = only_ids(spec, step, "Implemented by", row["Implemented by"], TASK_REF)
    check_tasks(spec, step, step.tasks)
    missing = [c for c in MAIN_COLUMNS if c not in header]
    if sid.startswith("P") or missing:
        if not step.tasks:
            spec.errors.append(f"{step.ref}: Implemented by cites no task (FEAT-nnn Tn)")
        if missing and not sid.startswith("P"):
            spec.errors.append(f"{step.ref}: table lacks column(s) {missing}")
        return step
    step.rules = only_ids(spec, step, "Rules", row["Rules"], REQ_ID)
    for rid in step.rules:
        if rid not in spec.reqs:
            spec.errors.append(f"{step.ref}: Rules cites {rid}, which does not exist")
    cell = row["Implemented by"]
    step.runbook = runbook(spec, step, cell, row["Proven by"])
    if not step.tasks and not awaits(spec, step, cell) and not step.runbook:
        spec.errors.append(f"{step.ref}: Implemented by cites no task (FEAT-nnn Tn){why_due(spec, step, cell)}"
                           f"{runbook_hint(spec, step, cell)}")
    parse_tests(spec, step, row["Proven by"])
    return step


def citing_step(spec: Spec, step: Step, row: dict, cites: list) -> Step:
    """A journey step that cites a process holds `—` in its own link cells and takes the cited steps' links."""
    if step.id.startswith("P"):
        spec.errors.append(f"{step.ref}: a prerequisite cannot cite a process; it cites its task")
        return step
    if len(cites) > 1:
        spec.errors.append(f"{step.ref}: cites more than one process ({', '.join(cites)}); split the step")
        return step
    cite = re.sub(r"\s+", " ", cites[0])
    if any(row.get(column, "").strip() != PENDING for column in MAIN_COLUMNS):
        spec.errors.append(f"{step.ref}: a step that cites {cite.split()[0]} holds `{PENDING}` in Rules, Implemented by "
                           "and Proven by: the process's steps carry them")
    m = PROC_RANGE.match(cite)
    if not m:
        spec.errors.append(f"{step.ref}: cites {cite!r}: write PROC-nnn or PROC-nnn S<a>–S<b>")
        return step
    step.cites = m.group(1)
    process = spec.processes.get(step.cites)
    if process is None:
        spec.errors.append(f"{step.ref}: cites {step.cites}, which does not exist")
        return step
    steps = process["steps"]
    if m.group(2) is None:
        step.expands = list(steps)
    else:
        main = [s.id for s in steps if s.id.startswith("S")]
        ends = [f"S{m.group(2)}", f"S{m.group(3)}"]
        unknown = [e for e in ends if e not in main]
        if unknown:
            spec.errors.append(f"{step.ref}: {cite}: {unknown[0]} is not a main step of {step.cites}")
            return step
        first, last = main.index(ends[0]), main.index(ends[1])
        if first > last:
            spec.errors.append(f"{step.ref}: {cite}: the range runs backwards")
            return step
        chosen = set(main[first:last + 1])
        step.expands = [s for s in steps if s.id in chosen or (s.id.startswith("A") and s.at in chosen)]
    for attr in ("rules", "tasks", "tests"):
        setattr(step, attr, list(dict.fromkeys(v for s in step.expands for v in getattr(s, attr))))
    step.manual = "; ".join(s.manual for s in step.expands if s.manual) or None
    return step


def awaits(spec: Spec, step: Step, cell: str) -> bool:
    """A literal `—` waits for the FEAT, its tasks and tests while an open NEED lists the step's journey or process."""
    return cell.strip() == PENDING and bool(spec.open_needs.get(step.journey))


def tech_step(spec: Spec, step: Step) -> bool:
    return spec.processes.get(step.journey, {}).get("kind") == "tech"


def runbook(spec: Spec, step: Step, implemented: str, proven: str) -> bool:
    """A `kind: tech` process step a person runs, with no FEAT behind it (a manual runbook), holds `—` in Implemented
    by for good when its Proven by is a `manual:` check alone (#360); a product step or a tested one cites its task."""
    return (tech_step(spec, step) and implemented.strip() == PENDING
            and MANUAL.fullmatch(proven.strip()) is not None)


def runbook_hint(spec: Spec, step: Step, cell: str) -> str:
    if cell.strip() != PENDING or not tech_step(spec, step):
        return ""
    return "; or, in a `kind: tech` process, `—` with a Proven by of `manual:` alone (a step a person runs)"


def why_due(spec: Spec, step: Step, cell: str) -> str:
    """Why a `—` no longer waits; empty for any other cell, whose message stays as on main."""
    if cell.strip() != PENDING or spec.open_needs.get(step.journey):
        return ""
    noun = "process" if PROCESS_ID.match(step.journey) else "journey"
    return (f"; `{PENDING}` waits only while a NEED listing the {noun} is open: no open NEED lists {step.journey} "
            f"(a NEED whose listed FEATs are all delivered and cover every REQ it lists counts as settled)")


def only_ids(spec, step, column, cell, pattern):
    """Return the ids in cell; anything else in it is an error (journeys cite ids, never values)."""
    ids = pattern.findall(cell)
    rest = SEPARATORS.sub("", pattern.sub("", cell))
    if rest:
        spec.errors.append(f"{step.ref}: {column} holds more than ids: {cell!r}")
    return ids


def check_tasks(spec, step, refs):
    for ref in refs:
        fid, tid = ref.split(" ")
        if fid not in spec.feats:
            spec.errors.append(f"{step.ref}: {ref} names {fid}, which does not exist")
        elif tid not in spec.feats[fid]["tasks"]:
            spec.errors.append(f"{step.ref}: {ref} is not a row of the {fid} task table")


def parse_tests(spec: Spec, step: Step, cell: str) -> None:
    pending, due = awaits(spec, step, cell), why_due(spec, step, cell)
    manual = MANUAL.search(cell)
    if manual:
        step.manual = manual.group(1).strip()
        cell = cell[:manual.start()]
    paths = BACKTICKED.findall(cell)
    cell = BACKTICKED.sub("", cell)
    tasks = TASK_REF.findall(cell)
    rest = SEPARATORS.sub("", TASK_REF.sub("", cell))
    if rest:
        spec.errors.append(f"{step.ref}: Proven by holds text outside test refs and a trailing manual: {rest!r}")
    check_tasks(spec, step, tasks)
    for path in paths:
        if component_path_error(spec, step, path) is not None:
            continue
        m = TEST_PATH.match(path)
        if not m or m.group(1) not in spec.repos:
            spec.errors.append(f"{step.ref}: test path {path!r} is not rooted at a clone name "
                               f"({', '.join(sorted(spec.repos))}, or a --repo extra)")
        elif m.group(1) == spec.root.name and not any(spec.root.glob(path[len(m.group(1)) + 1:])):
            spec.errors.append(f"{step.ref}: test path {path!r} matches no file in this repository")
    step.tests = tasks + [f"`{p}`" for p in paths]
    if not step.tests and not step.manual and not pending:
        spec.errors.append(f"{step.ref}: Proven by cites no test{due}")


def component_path_error(spec: Spec, step: Step, path: str):
    """With `sdd.components`: None when the path is not this repository's (the clone-name rules decide), else ""
    when it is valid, or the error it records. A path starts with a component name (read as its folder) or a
    top-level entry of the repository; one in a component folder other than `.` needs only that folder (its row may
    write the test), any other must match a file."""
    components = spec.params.get("components") or {}
    if not components:
        return None
    head, sep, rest = path.partition("/")
    folder = components.get(head)
    normal = path if folder is None else (rest if folder == "." else f"{folder}{sep}{rest}")
    parts = normal.split("/")
    if folder is None and not (head and (spec.root / head).exists() and head != spec.root.name):
        return None
    folders = {f for f in components.values() if f != "."}
    if any(p in {"", ".", "..", ".git"} for p in parts) or re.search(r"\s", path) or \
            not (spec.root / parts[0]).exists():
        error = (f"{step.ref}: test path {path!r} is not rooted at a component ({', '.join(sorted(components))}) "
                 "or a top-level path of this repository")
    elif parts[0] not in folders and not any(spec.root.glob(normal)):
        error = f"{step.ref}: test path {path!r} matches no file in this repository"
    else:
        return ""
    spec.errors.append(error)
    return error


def baseline_held(spec_dir: Path, rule: str) -> dict:
    """{artifact: n} that check_spec.py's baseline.json holds for `rule`; {} without the file or for an entry
    check_spec.py refuses (it fails such a file itself)."""
    try:
        keys = json.loads((spec_dir / check_spec.BASELINE).read_text(encoding="utf-8"))["rules"][rule]
    except (OSError, ValueError, KeyError, TypeError):
        return {}
    if not isinstance(keys, dict):
        return {}
    return {k: n for k, n in keys.items() if isinstance(n, int) and not isinstance(n, bool) and n >= 1}


def symmetry_errors(spec):
    """The FEAT<->REQ links written on one side only, minus those check_spec.py's baseline holds under
    `link-one-sided` (#265): each finding is keyed by the artifact that lists the other, as check_spec.py keys it,
    and an artifact's findings are held while their count is at most the baseline's."""
    found = []
    for fid, feat in spec.feats.items():
        for rid in feat["requirements"]:
            if rid in spec.reqs and fid not in spec.reqs[rid]["features"]:
                found.append((check_spec.artifact_key(feat["path"]),
                              f"{fid} lists {rid} in requirements, but {rid} does not list {fid} in features"))
    for rid, req in spec.reqs.items():
        for fid in req["features"]:
            if fid in spec.feats and rid not in spec.feats[fid]["requirements"]:
                found.append((check_spec.artifact_key(req["path"]),
                              f"{rid} lists {fid} in features, but {fid} does not list {rid} in requirements"))
    held = baseline_held(spec.spec_dir, "link-one-sided")
    counts = {}
    for key, _ in found:
        counts[key] = counts.get(key, 0) + 1
    return [message for key, message in found if not (held.get(key) and counts[key] <= held[key])]


def tests_of(steps):
    refs = sorted({t for s in steps for t in s.tests}, key=natural_key)
    if any(s.manual for s in steps):
        refs.append("manual")
    return ", ".join(refs) or "—"


def step_list(steps):
    return ", ".join(s.ref for s in steps) or "—"


def render_matrix(spec):
    spec_dir = spec.spec_dir
    sources = "FEAT, REQ, journey and process files" if spec.processes else "FEAT, REQ and journey files"
    lines = [
        "# Traceability matrix",
        "",
        f"Generated by `spec_trace.py generate` from the {sources}.",
        "Never edit it by hand: `spec_trace.py check` fails when it is stale. These are reverse views",
        "only — the links are written once, in the journeys (journey → rule, task, test) and in FEAT/REQ",
        "frontmatter.",
        "",
        "## Journeys",
        "",
        "| Journey | Title | Status | Main steps | Alternative steps | Prerequisites | Rules cited |",
        "|---|---|---|---|---|---|---|",
    ]
    for jid, journey in spec.journeys.items():
        steps = journey["steps"]
        count = {k: sum(1 for s in steps if s.id.startswith(k)) for k in "SAP"}
        rules = len({r for s in steps for r in s.rules})
        link = journey["path"].relative_to(spec_dir).as_posix()
        lines.append(f"| [{jid}]({link}) | {journey['title']} | {journey['status']} | {count['S']} | "
                     f"{count['A']} | {count['P']} | {rules} |")
    lines += [
        "",
        "## Rules → journeys → tests",
        "",
        "One row per REQ. `—` in Journey steps: no journey proves the rule yet.",
        "",
        "| Rule | Title | FEATs | Journey steps | Tests at those steps |",
        "|---|---|---|---|---|",
    ]
    for rid in sorted(spec.reqs, key=natural_key):
        req = spec.reqs[rid]
        steps = [s for s in spec.steps if rid in s.rules]
        link = req["path"].relative_to(spec_dir).as_posix()
        feats = ", ".join(sorted(req["features"], key=natural_key)) or "—"
        lines.append(f"| [{rid}]({link}) | {req['title']} | {feats} | {step_list(steps)} | {tests_of(steps)} |")
    lines += [
        "",
        "## Tasks → journeys",
        "",
        "Every task a journey cites, in `Implemented by` or as a test task in `Proven by`.",
        "",
        "| Task | Journey steps |",
        "|---|---|",
    ]
    by_task = {}
    for step in spec.steps:
        for ref in step.tasks + [t for t in step.tests if not t.startswith("`")]:
            by_task.setdefault(ref, []).append(step)
    for ref in sorted(by_task, key=natural_key):
        lines.append(f"| {ref} | {step_list(by_task[ref])} |")
    if spec.processes:
        lines += process_views(spec)
    if spec.enablers:
        lines += enabler_views(spec)
    lines += link_views(spec)  # KIT-098: only with processes or enablers
    return "\n".join(lines) + "\n"


def process_views(spec):
    """The matrix sections a spec with processes adds (KIT-090): Processes, Rules → processes → tests and
    Tasks → processes, the view a review reads for the task of a code PR that serves a process."""
    lines = [
        "",
        "## Processes",
        "",
        "`Cited by`: the journey steps that cite the process, whole or a range of its steps.",
        "",
        "| Process | Title | Kind | Status | Main steps | Alternative steps | Rules cited | Cited by |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for pid, process in spec.processes.items():
        steps = process["steps"]
        count = {k: sum(1 for s in steps if s.id.startswith(k)) for k in "SA"}
        rules = len({r for s in steps for r in s.rules})
        link = process["path"].relative_to(spec.spec_dir).as_posix()
        cited = [s for s in spec.steps if s.cites == pid]
        lines.append(f"| [{pid}]({link}) | {process['title']} | {process['kind']} | {process['status']} | "
                     f"{count['S']} | {count['A']} | {rules} | {step_list(cited)} |")
    lines += [
        "",
        "## Rules → processes → tests",
        "",
        "Every REQ a process step cites.",
        "",
        "| Rule | Title | FEATs | Process steps | Tests at those steps |",
        "|---|---|---|---|---|",
    ]
    for rid in sorted({r for s in spec.process_steps for r in s.rules}, key=natural_key):
        steps = [s for s in spec.process_steps if rid in s.rules]
        req = spec.reqs.get(rid)
        if req is None:
            continue  # check reports the unknown id
        link = req["path"].relative_to(spec.spec_dir).as_posix()
        feats = ", ".join(sorted(req["features"], key=natural_key)) or "—"
        lines.append(f"| [{rid}]({link}) | {req['title']} | {feats} | {step_list(steps)} | {tests_of(steps)} |")
    lines += [
        "",
        "## Tasks → processes",
        "",
        "Every task a process cites, in `Implemented by` or as a test task in `Proven by`.",
        "",
        "| Task | Process steps |",
        "|---|---|",
    ]
    by_task = {}
    for step in spec.process_steps:
        for ref in step.tasks + [t for t in step.tests if not t.startswith("`")]:
            by_task.setdefault(ref, []).append(step)
    for ref in sorted(by_task, key=natural_key):
        lines.append(f"| {ref} | {step_list(by_task[ref])} |")
    return lines


def section_rows(body, name, first):
    """The rows, as {header: cell}, of every table under `## name` whose first header cell is `first`."""
    return [dict(zip(header, cells)) for header, rows in markdown_tables(section(body, name))
            if header and header[0] == first for cells in rows]


def rule_ids(spec, eid, table, cell, prefix):
    """The REQ ids of an ENB Rules cell (`—` or empty: none); text other than ids, an unknown id or an id of the other
    REQ type is an error."""
    tokens = [t for t in SEPARATORS.split(cell) if t]
    ids = [t for t in tokens if REQ_ID.fullmatch(t)]
    if len(ids) != len(tokens):
        spec.errors.append(f"{eid}: {table} Rules holds more than REQ ids: {cell!r}")
    for rid in ids:
        if not rid.startswith(prefix):
            spec.errors.append(f"{eid}: {table} cites {rid}; it holds {prefix[:-1]} ids only")
        elif rid not in spec.reqs:
            spec.errors.append(f"{eid}: {table} cites {rid}, which does not exist")
    return {rid for rid in ids if rid.startswith(prefix)}


def contract_rows(spec, eid, data, body, table, field_name):
    """{contract id: row} of one contract table, checked against its frontmatter list (the same ids both sides)."""
    rows = {}
    for row in section_rows(body, table, "Contract"):
        api = row.get("Contract", "")
        if not CONTRACT_ID.match(api):
            spec.errors.append(f"{eid}: {table} contract id {api!r} does not match {CONTRACT_ID.pattern}")
            continue
        if api in rows:
            spec.errors.append(f"{eid}: {table} lists {api} twice")
        if row.get("Kind") not in CONTRACT_KINDS:
            spec.errors.append(f"{eid}: {api} kind {row.get('Kind')!r} is not one of {', '.join(CONTRACT_KINDS)}")
        rows[api] = row
    declared = listed(data, field_name)
    for api in declared:
        if api not in rows:
            spec.errors.append(f"{eid}: {field_name} lists {api}, which no {table} row holds")
    for api in rows:
        if api not in declared:
            spec.errors.append(f"{eid}: {table} row {api} is missing from {field_name}")
    return rows


def load_enabler(spec, path):
    """An ENB-nnn file (KIT-095): its contract tables, events and the REQs its Aggregates and Qualities satisfy."""
    data, body = read_spec(spec, path)
    if not isinstance(data, dict):
        spec.errors.append(f"{path.relative_to(spec.root)}: frontmatter missing, not closed by --- or not a mapping")
        return
    eid = str(data.get("id", ""))
    if not ENABLER_ID.match(eid) or eid in spec.enablers:
        return  # check_spec.py reports the id and the duplicate
    provides = contract_rows(spec, eid, data, body, "Provided contracts", "providesApis")
    requires = contract_rows(spec, eid, data, body, "Required contracts", "consumesApis")
    satisfies = set()
    for row in section_rows(body, "Aggregates", "Aggregate"):
        satisfies |= rule_ids(spec, eid, "Aggregates", row.get("Rules", ""), "REQ-F-")
    for row in section_rows(body, "Qualities", "Quality"):
        satisfies |= rule_ids(spec, eid, "Qualities", row.get("Rules", ""), "REQ-NF-")
    for row in section_rows(body, "Events", "Event"):
        direction, api = row.get("Direction", ""), row.get("Contract", "")
        if direction not in EVENT_DIRECTIONS:
            spec.errors.append(f"{eid}: event {row.get('Event')} direction {direction!r} is not publishes or consumes")
        elif api not in ("", PENDING) and api not in (provides if direction == "publishes" else requires):
            table = "Provided" if direction == "publishes" else "Required"
            spec.errors.append(f"{eid}: event {row.get('Event')} {direction} {api}, which is not a {table} contract")
    catalog = [p for row in provides.values() for p in BACKTICKED.findall(row.get("Schema or file", ""))]
    spec.enablers[eid] = {"path": path, "title": data.get("title", ""), "status": data.get("status"),
                          "owner": data.get("owner", ""), "domain": data.get("domain") or PENDING,
                          "provides": provides, "requires": requires, "satisfies": satisfies, "catalog": catalog}


def load_enablers(spec):
    """enablers/ (KIT-095): every ENB, the provider of each required contract, and the FEATs, decisions and debts
    whose `enablers` names each ENB; nothing without the folder."""
    paths = record_paths(spec.spec_dir, "enablers", "ENB-*.md")
    if not paths:
        return
    first = len(spec.errors)
    for path in paths:
        load_enabler(spec, path)
    providers = {api: eid for eid, enabler in spec.enablers.items() for api in enabler["provides"]}
    for eid, enabler in spec.enablers.items():
        for api, row in enabler["requires"].items():
            source = row.get("From", "")
            if api in providers and source != providers[api]:
                spec.errors.append(f"{eid}: Required contract {api} is From {source}, but {providers[api]} provides it")
    spec.enabler_errors = spec.errors[first:]
    spec.enabler_links = {eid: {"feature": [], "decision": [], "debt": []} for eid in spec.enablers}
    for sub, kind in (("features", "feature"), ("decisions", "decision"), ("debts", "debt")):
        for path in record_paths(spec.spec_dir, sub, "*.md"):
            data, _ = read_spec(spec, path)
            if not isinstance(data, dict) or not data.get("id"):
                continue
            for eid in listed(data, "enablers"):
                if eid in spec.enabler_links:
                    spec.enabler_links[eid][kind].append((str(data["id"]), data.get("status")))


def enabler_views(spec):
    """The matrix sections a spec with enablers adds (KIT-095): Enablers, with each ENB's generated History (FEATs)
    and Decisions (decisions and debts), and Contracts, the catalog across ENBs."""
    lines = [
        "",
        "## Enablers",
        "",
        "`FEATs` (History), `Decisions` and `Debts`: the records whose `enablers` names the ENB.",
        "",
        "| Enabler | Title | Owner | Domain | Provides | Consumes | Satisfies | FEATs | Decisions | Debts |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for eid, enabler in spec.enablers.items():
        links = spec.enabler_links[eid]
        link = enabler["path"].relative_to(spec.spec_dir).as_posix()
        feats = ", ".join(f"{fid} ({status})" for fid, status in sorted(links["feature"], key=lambda f: natural_key(f[0])))
        lines.append(" ".join([
            f"| [{eid}]({link}) | {enabler['title']} | {enabler['owner']} | {enabler['domain']} |",
            f"{', '.join(sorted(enabler['provides'])) or PENDING} |",
            f"{', '.join(sorted(enabler['requires'])) or PENDING} |",
            f"{', '.join(sorted(enabler['satisfies'], key=natural_key)) or PENDING} |",
            f"{feats or PENDING} |",
            f"{', '.join(sorted((d for d, _ in links['decision']), key=natural_key)) or PENDING} |",
            f"{', '.join(sorted((d for d, _ in links['debt']), key=natural_key)) or PENDING} |"]))
    lines += [
        "",
        "## Contracts",
        "",
        "Every provided contract; `Consumed by`: the ENBs whose Required contracts list it.",
        "",
        "| Contract | Kind | Provided by | Consumed by | Accessed at | Schema or file | Version |",
        "|---|---|---|---|---|---|---|",
    ]
    rows = sorted((api, eid, row) for eid, enabler in spec.enablers.items() for api, row in enabler["provides"].items())
    for api, eid, row in rows:
        consumers = [other for other, enabler in spec.enablers.items() if api in enabler["requires"]]
        lines.append(f"| {api} | {row.get('Kind', '')} | {eid} | {', '.join(consumers) or PENDING} | "
                     f"{row.get('Accessed at', '')} | {row.get('Schema or file', '')} | {row.get('Version', '')} |")
    return lines


def plan_contract(body):
    """The text of a FEAT's `### Contract` Plan section, up to the next `### ` or `## ` heading."""
    lines, found = [], False
    for line in body.splitlines():
        if line.startswith(("## ", "### ")):
            if found:
                break
            found = line.strip() == "### Contract"
        elif found:
            lines.append(line)
    return "\n".join(lines)


def glob_segments(pattern):
    """The segments of a glob rooted at the repository (`.` segments dropped; a trailing `**` covers the files under
    it, as `dir/**/*` does), or None when it is empty, absolute, holds `..` or a backslash."""
    if not isinstance(pattern, str) or not pattern.strip() or pattern.startswith("/") or "\\" in pattern:
        return None
    parts = [p for p in pattern.split("/") if p not in ("", ".")]
    if not parts or ".." in parts:
        return None
    return parts + ["*"] if parts[-1] == "**" else parts


def catalog_patterns(spec, globs):
    """([(source, pattern)], [error]): sdd.row_checks.protocol.schemas and each sdd.migrations folder (KIT-087 P2b)
    as `<folder>/**/*`, then each --catalog glob; a pattern that is not rooted at the repository is an error, never a
    traceback."""
    protocol = (spec.params.get("row_checks") or {}).get("protocol") or {}
    folders = [("sdd.row_checks.protocol.schemas", protocol["schemas"])] if protocol.get("schemas") else []
    folders += [("sdd.migrations", folder) for folder in spec.params.get("migrations") or []]
    sources = []
    for source, folder in folders:
        ok = glob_segments(folder) is not None or folder == "."
        sources.append((source, f"{folder.rstrip('/')}/**/*" if ok else folder, folder))
    sources += [("--catalog", g, g) for g in globs]
    patterns, errors = [], []
    for source, pattern, given in sources:
        if glob_segments(pattern) is None:
            errors.append(f"{source} {given!r} must be a glob rooted at the repository (no leading /, no ..)")
        else:
            patterns.append(pattern)
    return patterns, errors


def match_segments(parts, segments):
    """True when the path segments match the glob segments; `**` matches zero or more segments."""
    if not segments:
        return not parts
    if segments[0] == "**":
        return any(match_segments(parts[i:], segments[1:]) for i in range(len(parts) + 1))
    return bool(parts) and fnmatchcase(parts[0], segments[0]) and match_segments(parts[1:], segments[1:])


def catalog_files(spec, patterns):
    """Repository paths the catalog must cover: every file a rooted pattern matches. The walk starts at the pattern's
    literal prefix and never enters a folder whose name starts with `.` (.git included)."""
    found = set()
    for pattern in patterns:
        segments = glob_segments(pattern)
        prefix = []
        for segment in segments[:-1]:
            if any(ch in segment for ch in "*?["):
                break
            prefix.append(segment)
        start = spec.root.joinpath(*prefix)
        if any(p.startswith(".") for p in prefix) or not start.is_dir():
            continue
        for folder, dirs, files in os.walk(start):
            dirs[:] = sorted(d for d in dirs if not d.startswith("."))
            rel = Path(folder).relative_to(spec.root).parts
            for name in files:
                if not name.startswith(".") and match_segments(list(rel) + [name], segments):
                    found.add("/".join(list(rel) + [name]))
    return sorted(found)


def covered(path, catalog):
    return any(fnmatchcase(path, p) or path == p or path.startswith(p.rstrip("/") + "/") for p in catalog)


def enabler_findings(spec, fid=None, patterns=()):
    """C18 and C19 (KIT-095) over the open FEATs, or the one `fid` names; each finding is `C<n> <severity>: text`."""
    scope = [fid] if fid else [f for f, feat in spec.feats.items() if feat["status"] not in STATUS_FROZEN]
    satisfied = {rid for enabler in spec.enablers.values() for rid in enabler["satisfies"]}
    # A retired REQ a FEAT still lists has no rule left to satisfy (#450)
    retired = {rid for rid, req in spec.reqs.items() if req["status"] == "retired"}
    findings = []
    for f in scope:
        for rid in spec.feats[f]["requirements"]:
            if rid not in satisfied and rid not in retired:
                findings.append(f"C18 high: {rid} ({f}) has no ENB that satisfies it in Aggregates or Qualities")
    in_scope = {r for f in scope for r in spec.feats[f]["requirements"]}
    for step in spec.process_steps:
        if not step.rules or any(r in satisfied for r in step.rules):
            continue
        if fid is None or in_scope & set(step.rules) or any(t.startswith(f"{fid} ") for t in step.tasks):
            findings.append(f"C18 high: {step.ref} cites {', '.join(step.rules)}, which no ENB satisfies")
    for f in scope:
        data, body = split_frontmatter(spec.feats[f]["path"].read_text(encoding="utf-8"))
        names = listed(data or {}, "enablers")
        for eid, api in dict.fromkeys(CONTRACT_REF.findall(plan_contract(body))):
            ref = f"{eid}:{api}"
            if eid not in spec.enablers:
                findings.append(f"C19 high: {f} Plan § Contract cites {ref}, which is not an existing enabler")
            elif api not in spec.enablers[eid]["provides"]:
                findings.append(f"C19 high: {f} Plan § Contract cites {ref}, which {eid} Provided contracts lacks")
            if eid not in names:
                findings.append(f"C19 high: {f} Plan § Contract cites {ref}, but {f} enablers does not list {eid}")
    consumed = {api for enabler in spec.enablers.values() for api in enabler["requires"]}
    for eid, enabler in spec.enablers.items():
        for api, row in enabler["provides"].items():
            if api not in consumed and row.get("Consumers", "").strip() in ("", PENDING):
                findings.append(f"C19 medium: {eid} {api} has no consumer and no public mark")
    catalog = [p for enabler in spec.enablers.values() for p in enabler["catalog"]]
    for path in catalog_files(spec, patterns):
        if not covered(path, catalog):
            findings.append(f"C19 high: {path} is in no ENB catalog (Schema or file)")
    return findings


def enablers_command(spec, fid, globs):
    """`spec_trace.py enablers`: print the C18 and C19 findings; exit 1 on any, 0 when clean or off."""
    if not spec.enablers and not (spec.spec_dir / "enablers").is_dir():
        print("enablers: off (no enablers/ folder; C18 and C19 apply once it exists)")
        return 0
    if fid and fid not in spec.feats:
        return report([f"{fid} does not exist in features/"], "")
    patterns, errors = catalog_patterns(spec, globs)
    if spec.param_errors or errors:
        return report([f"{PARAMS_REFUSED}: {error}" for error in spec.param_errors] + errors, "")
    findings = enabler_findings(spec, fid, patterns)
    for finding in findings:
        print(finding)
    for error in spec.enabler_errors:  # #356: an ENB table error `check` fails fails here too, so both agree
        print(f"FAIL: {error}", file=sys.stderr)
    if findings or spec.enabler_errors:
        return 1
    contracts = sum(len(e["provides"]) for e in spec.enablers.values())
    print(f"enablers: OK ({len(spec.enablers)} enablers, {contracts} contracts)")
    return 0


# KIT-096: the versioned FEAT, one use case (one actor, one goal) for the project's life with one `### <version>` block
# per project version under `## Versions` (check_spec.version_blocks reads them; check_spec.py checks their shape).
BLOCK_PLANNED = ("planned", "in-progress", "validated", "delivered")  # a block whose Scope and rows C17 freezes
ENABLER_REF = re.compile(r"\bENB-\d{3,}\b")
VERSION_NAME = {"semver": re.compile(r"^\d+\.\d+(?:\.\d+)?(?:[-+][0-9A-Za-z.-]+)?(?:\s|$)"),
                "milestone": re.compile(r"^M\d{1,2}(?:\s|$)")}


def feat_versions(data, body):
    """The FEAT record's KIT-096 fields: its version blocks (None without `## Versions`) and declared scope."""
    return {"versions": check_spec.version_blocks(body), "declared_processes": listed(data, "processes"),
            "declared_enablers": listed(data, "enablers")}


def open_block(feat):
    """The last version block, whose status is the FEAT's; None for a FEAT without `## Versions`."""
    blocks = feat.get("versions")
    return blocks[-1] if blocks else None


def block_view(feat):
    """The FEAT as its status derivation reads it: a versioned FEAT's rows are its last block's only."""
    block = open_block(feat)
    if block is None:
        return feat
    rows = set(block["rows"])
    return {**feat, "task_status": {t: s for t, s in feat["task_status"].items() if t in rows}}


def set_block_status(feat, status):
    """Rewrite the `Status:` line of a versioned FEAT's last block, beside the frontmatter `status`."""
    block = open_block(feat)
    if block is None or not status or block["status"] == status:
        return
    text = feat["path"].read_text(encoding="utf-8")
    blocks = check_spec.version_blocks(text)
    line = blocks[-1]["status_line"] if blocks else None
    if line is None:
        return  # check_spec.py fails a block without its Status line
    lines = text.split("\n")
    lines[line] = f"Status: {status}"
    feat["path"].write_text("\n".join(lines), encoding="utf-8")
    block["status"] = status


def delivered_reqs(feat):
    """The REQs a FEAT has delivered: its `requirements`, or a versioned FEAT's delivered blocks' Scope REQs."""
    if feat.get("versions"):
        return {r for b in feat["versions"] if b["status"] == "delivered" for r in REQ_ID.findall(b["scope"])}
    return feat["requirements"]


def planned_rows(feat):
    """(rows, what holds them) a Plan row count is compared with: the task table, or the open version block."""
    block = open_block(feat)
    if block is None:
        return len(feat["tasks"]), "the task table"
    return len(block["rows"]), f"the open version block {block['name']}"


UNMEASURED_RESULT = {"", "—", "–", "-", "tbd", "todo", "pending"}


def closure_paragraphs(lines: list[str]) -> list[str]:
    """Closure text as paragraphs: consecutive non-blank, non-table lines joined by one space (a wrapped line is one)."""
    paragraphs, current = [], []
    for line in lines:
        if line and not line.startswith("|"):
            current.append(line)
            continue
        paragraphs.append(" ".join(current))
        current = []
    paragraphs.append(" ".join(current))
    return [paragraph for paragraph in paragraphs if paragraph]


def measured_result(cell: str) -> bool:
    """A Result cell that records a measurement: not empty, a dash, a placeholder (plain or emphasized) or a target."""
    # A code sample can qualify a placeholder (`a|b` TBD); code-only measurements remain valid.
    prose = CODE_SPAN.sub("", cell).strip()
    result = (prose or cell).strip().strip("*_ ").lower()
    return result not in UNMEASURED_RESULT and not result.startswith("planned:")


def closure_acceptance_gaps(label: str, outcomes: list[str], results: list[str],
                            target: Literal["validated", "delivered"]) -> list[str]:
    """A storable returned record is not permission to advance a delivery's status."""
    gaps = []
    accepted = {"validated", "delivered"} if target == "delivered" else {"validated"}
    if len(outcomes) != 1 or outcomes[0] not in accepted:
        gaps.append(f"{label} closure: one accepting outcome is required before {target}; "
                    "returned or incompatible outcomes cannot advance status")
    if any(not measured_result(result) or result.strip("*_ ").lower().startswith("not run")
           for result in results):
        gaps.append(f"{label} closure: every check needs a measured result before {target}; "
                    "not run, placeholders and planned results block the transition")
    return gaps


def closure_shape_gaps(label: str, body: str, *,
                       target: Literal["validated", "delivered"] | None = None) -> list[str]:
    """Check stored-record shape; a transition also checks acceptance for its actual target."""
    lines = [line.strip() for line in re.sub(r"(?s)<!--.*?-->", "", body).splitlines()]
    outcome = re.compile(r"^(?:\[FACT\]\s*)?Main:\s*`?[0-9a-f]{7,40}`?\s*·\s*\d{4}-\d{2}-\d{2}\s*·"
                         r"(?:.*·)?\s*outcome\s+(validated\b|delivered\b|returned:)")
    gaps = []
    outcomes = [match.group(1) for paragraph in closure_paragraphs(lines) if (match := outcome.match(paragraph))]
    if not outcomes:
        gaps.append(f"{label} closure has no outcome line (Main: <sha> · <date> · … · outcome …): "
                    "sdd-review writes it before validate")
    results, check_table = [], False
    for index, line in enumerate(lines):
        if not (line.startswith("|") and line.endswith("|")):
            check_table = False
            continue
        cells = row_cells(line)
        if index + 1 < len(lines) and re.fullmatch(r"\|(?:\s*:?-+:?\s*\|)+", lines[index + 1]):
            check_table = [cell.lower() for cell in cells] == ["check", "command or measurement", "result"]
            continue
        if not check_table or len(cells) != 3 or all(re.fullmatch(r":?-+:?", cell) for cell in cells):
            continue
        results.append(cells[-1])
    if not any(measured_result(result) for result in results):
        gaps.append(f"{label} closure has no check row with a measured Result: sdd-review writes it before validate")
    if "validated" in outcomes and any(result.strip("*_ ").lower().startswith("not run") for result in results):
        gaps.append(f"{label} closure: `not run` blocks validated (closure-record.md)")
    if target is not None:
        gaps += closure_acceptance_gaps(label, outcomes, results, target)
    return gaps


def closure_record_gaps(fid: str, feat: dict, *,
                        target: Literal["validated", "delivered"] | None = None) -> list[str]:
    """The closure record sdd-review writes before validate: `## Closure`, or a versioned FEAT's block `#### Closure`."""
    block = open_block(feat)
    if block is None:
        text = re.sub(r"(?s)<!--.*?-->", "", feat["path"].read_text(encoding="utf-8"))
        match = re.search(r"(?ms)^## Closure[ \t]*$(.*?)(?=^## |\Z)", text)
        if not match or not match.group(1).strip():
            return [f"{fid} has no `## Closure` record: sdd-review writes it before validate"]
        return closure_shape_gaps(fid, match.group(1), target=target)
    label = f"{fid} {block['name']}"
    match = re.search(r"(?ms)^#### Closure[ \t]*$(.*?)(?=^#{1,6} |\Z)", block["text"])
    if not match or not match.group(1).strip():
        return [f"{label} has no `#### Closure` record in its version block: sdd-review writes it before validate"]
    return closure_shape_gaps(label, match.group(1), target=target)


def step_range(steps, first, last):
    """(step ids, problem) a FEAT `processes` item selects: every step without a range; main steps S<a>–S<b> in table
    order with the alternatives at them, as a journey citation expands; alternatives A<a>–A<b> in table order."""
    if first is None:
        return [s.id for s in steps], ""
    if first[0] != last[0]:
        return [], "both ends are main steps or both are alternatives"
    kind = [s.id for s in steps if s.id.startswith(first[0])]
    unknown = [end for end in (first, last) if end not in kind]
    if unknown:
        return [], f"{unknown[0]} is not a step of"
    a, b = kind.index(first), kind.index(last)
    if a > b:
        return [], "the range runs backwards"
    chosen = kind[a:b + 1]
    if first[0] == "S":
        chosen += [s.id for s in steps if s.id.startswith("A") and s.at in chosen]
    return chosen, ""


def declared_steps(spec, fid, feat):
    """({`PROC-nnn Sn`}, errors): the process steps a FEAT's `processes` declares, its use case's slice."""
    steps, errors = set(), []
    for item in feat["declared_processes"]:
        m = check_spec.FEAT_PROCESS.match(item)
        if not m:
            errors.append(f"{fid}: processes {item!r}: write PROC-nnn, PROC-nnn S<a>–S<b>, PROC-nnn S<n> or "
                          "PROC-nnn A<n>")
            continue
        pid = m.group(1)
        if pid not in spec.processes:
            errors.append(f"{fid}: processes {item}: {pid} does not exist")
            continue
        chosen, problem = step_range(spec.processes[pid]["steps"], m.group(2), m.group(3) or m.group(2))
        if problem:
            errors.append(f"{fid}: processes {item}: {problem}" + (f" {pid}" if problem.endswith(" of") else ""))
        steps |= {f"{pid} {sid}" for sid in chosen}
    return steps, errors


def bucket_errors(spec, fid, feat, block, declared):
    """The anti-bucket rule on an open block (KIT-096): its rows serve, and its Scope REQs are cited by, only process
    steps the FEAT declares, and it names only ENBs the FEAT's `enablers` lists."""
    label, rows, errors = f"{fid} {block['name']}", set(block["rows"]), []
    shown = ", ".join(feat["declared_processes"]) or "none"
    for step in spec.process_steps:
        built = [ref for ref in dict.fromkeys(step.tasks + [t for t in step.tests if TASK_REF.fullmatch(t)])
                 if ref.split()[0] == fid and ref.split()[1] in rows]
        if built and step.ref not in declared:
            errors.append(f"{label}: {', '.join(built)} serve{'s' if len(built) == 1 else ''} {step.ref}, outside the "
                          f"FEAT's processes ({shown}): one FEAT is one use case; declare the step or move the rows to "
                          "the FEAT whose use case it is")
    for rid in dict.fromkeys(REQ_ID.findall(block["scope"])):
        citing = [s for s in spec.process_steps if rid in s.rules]
        if citing and not any(s.ref in declared for s in citing):
            errors.append(f"{label}: Scope names {rid}, which only {step_list(citing)} "
                          f"cite{'s' if len(citing) == 1 else ''}, outside the FEAT's processes ({shown})")
    for eid in dict.fromkeys(ENABLER_REF.findall(block["text"])):
        if eid not in feat["declared_enablers"]:
            errors.append(f"{label} names {eid}, which the FEAT's enablers do not list: declare it or move the work to "
                          "the FEAT that changes it")
    return errors


def version_errors(spec):
    """`check` on the versioned FEATs: their `processes` steps, block names by the profile's release.versioning, and
    the anti-bucket rule on each open block; [] when no FEAT has `## Versions`, so such a spec checks as before."""
    versioned = {fid: feat for fid, feat in spec.feats.items() if feat.get("versions")}
    if not versioned:
        return []
    scheme = check_spec.load_release(spec.spec_dir, schemas_dir()).get("versioning", "semver")
    errors = []
    for fid in sorted(versioned, key=natural_key):
        feat = versioned[fid]
        declared, problems = declared_steps(spec, fid, feat)
        errors += problems
        for block in feat["versions"]:
            if scheme in VERSION_NAME and not VERSION_NAME[scheme].match(block["name"]):
                errors.append(f"{fid}: version block {block['name']!r} does not start with a {scheme} version "
                              f"(release.versioning: {scheme})")
            if block["status"] not in STATUS_FROZEN:
                errors += bucket_errors(spec, fid, feat, block, declared)
    return errors


def justified(history, tid, in_scope):
    """A History line names the row and a defect, or a REQ in the block's planned or accepted Scope (sdd-tasks resync)."""
    named = re.compile(rf"\b{tid}\b")
    return any(named.search(line) and (re.search(r"\bdefect\b", line, re.I) or set(REQ_ID.findall(line)) & in_scope)
               for line in history)


def accepting(spec, fid):
    """Ids of approved decisions naming this FEAT; loader errors stay on the spec, separate from C17 findings."""
    return {did for did, data, text, _ in governance_records(spec, "decisions", "*.md", spec.errors)
            if data.get("status") == "approved" and cites(text, fid)}


def accepted(history, item, approved):
    """A single History line names the item and an approved decision that names the FEAT."""
    return any(cites(line, item) and any(cites(line, did) for did in approved) for line in history)


def c17_findings(spec, fid, feat):
    """sdd-check C17 on one versioned FEAT, from git: a REQ in a block's Scope that its first committed `planned` (or
    later) version did not hold, and a row its first committed version with rows at `planned` or later did not hold,
    unless a History line justifies the row or names the REQ or row and an approved decision naming the FEAT
    (accepted REQs count as Scope for rows). Returns (findings, note); the note says why C17 did not run."""
    try:
        rel = feat["path"].relative_to(spec.root).as_posix()
    except ValueError:
        return [], f"C17 not run on {fid}: {feat['path']} is outside {spec.root}"
    log = git(spec.root, "log", "--format=%H", "--reverse", "--", rel)
    if log.returncode != 0:
        return [], f"C17 not run on {fid}: no git history for {rel} (git log failed)"
    commits = log.stdout.split()
    if not commits:
        return [], f"C17: {fid} has no commit yet, so no block reached planned before this change"
    scope_at, rows_at = {}, {}
    for sha in commits:
        for block in check_spec.version_blocks(file_at(spec.root, sha, feat["path"])) or []:
            if block["status"] not in BLOCK_PLANNED:
                continue
            scope_at.setdefault(block["name"], (sha[:7], set(REQ_ID.findall(block["scope"]))))
            if block["rows"]:
                rows_at.setdefault(block["name"], (sha[:7], set(block["rows"])))
    history = section(split_frontmatter(feat["path"].read_text(encoding="utf-8"))[1], "History").splitlines()
    approved = accepting(spec, fid)
    found = []
    for block in feat["versions"]:
        label = f"C17 high: {fid} {block['name']}"
        sha, planned = scope_at.get(block["name"], ("", None))
        accepted_reqs = set()
        for rid in dict.fromkeys(REQ_ID.findall(block["scope"])) if planned is not None else ():
            if accepted(history, rid, approved):
                accepted_reqs.add(rid)
            elif rid not in planned:
                found.append(f"{label}: {rid} joined the block's Scope after it reached planned ({sha}): a new or "
                             "amended REQ goes to the next version block, or a History line names it and an "
                             f"approved decision that names {fid}")
        cut, rows = rows_at.get(block["name"], ("", None))
        for tid in block["rows"] if rows is not None else ():
            if tid not in rows and not (justified(history, tid, (planned or set()) | accepted_reqs)
                                       or accepted(history, tid, approved)):
                found.append(f"{label}: {tid} was added after the block's rows were planned ({cut}) and no History "
                             "line names it as a defect fix or as work for a REQ in the block's Scope, or a History "
                             f"line names it and an approved decision that names {fid}")
    return found, ""


def process_feats(spec):
    """`PROC-nnn: FEAT-001 (S1–S2), FEAT-002 (S3–S4)`: the FEATs whose `processes` name each process (one process,
    N use cases)."""
    lines = []
    for pid in sorted(spec.processes, key=natural_key):
        named = []
        for fid in sorted(spec.feats, key=natural_key):
            parts = [item[len(pid):].strip() or "all" for item in spec.feats[fid].get("declared_processes", ())
                     if item == pid or item.startswith(pid + " ")]
            if parts:
                named.append(f"{fid} ({', '.join(parts)})")
        if named:
            lines.append(f"{pid}: {', '.join(named)}")
    return lines


def versions_command(spec, fid):
    """`spec_trace.py versions`: each version block's status and rows, the FEATs of each process, then the C17
    findings; exit 1 on a finding, 0 when clean, when C17 could not run (a note says why) or off."""
    if fid and fid not in spec.feats:
        return report([f"{fid} does not exist in features/"], "")
    feats = {f: feat for f, feat in spec.feats.items() if feat.get("versions") and fid in (None, f)}
    if not feats:
        print("versions: off (no FEAT has a `## Versions` block; C17 applies to version blocks)")
        return 0
    findings = []
    for f in sorted(feats, key=natural_key):
        for block in feats[f]["versions"]:
            rows = block["rows"]
            span = f" ({rows[0]}–{rows[-1]})" if len(rows) > 1 else f" ({rows[0]})" if rows else ""
            print(f"{f} {block['name']}: {block['status']}, {len(rows)} row{'' if len(rows) == 1 else 's'}{span}")
        found, note = c17_findings(spec, f, feats[f])
        findings += found
        if note:
            print(note)
    for line in process_feats(spec) + findings:
        print(line)
    return 1 if findings else 0


# KIT-097: the duplicate checks of sdd-check C20-C24. C21 and C24 are mechanical (a finding, exit 1); C20, C22 and C23
# are candidates a reader judges (exit 0). Words compare after one deterministic normalization (similar_words).
SIMILAR_STOP = frozenset(
    "a an the of to in on at for by with from into onto and or as is are be been being was were it its this that these "
    "those there their his her he she they them must should shall will would can could may might has have had do does "
    "when then than which who whom whose what where while if once each every any all some".split())
SIMILAR_TAG = re.compile(r"\[(?:FACT|HYPOTHESIS|DECISION|PROPOSAL)\]")
SIMILAR_PUNCT = re.compile(r"[^\w\s]|_")
PLACEHOLDER = re.compile(r"\[[A-Za-z][A-Za-z .…—/-]*\]")  # an unfilled template slot: "[observable behavior]"
STATEMENT_PARTS = re.compile(r"\bmust\b(?P<result>.+?),?\s+when\b(?P<trigger>.+?),\s*for\b(?P<actor>.+?)\.?\s*$",
                             re.I | re.S)
USE_CASE = re.compile(r"^-\s*Use case:\s*(.+)$", re.M)


def similar_words(text):
    """The normalized words of a text: casefolded, claim tags and punctuation removed, stop words dropped, order
    ignored (a frozenset, empty when nothing is left); a value YAML read as a number compares as its text."""
    text = SIMILAR_PUNCT.sub(" ", SIMILAR_TAG.sub(" ", "" if text is None else str(text)).casefold())
    return frozenset(w for w in text.split() if w not in SIMILAR_STOP)


def statement_parts(statement):
    """(actor, trigger, result) words of a REQ-F statement in the template's form "The system must <result>, when
    <trigger>, for <actor>."; None when it is not in that form or a part is empty."""
    m = STATEMENT_PARTS.search(" ".join((statement or "").split()))
    if not m:
        return None
    parts = tuple(similar_words(m.group(k)) for k in ("actor", "trigger", "result"))
    return parts if all(parts) else None


def similar_pairs(keys):
    """[(id, id)] of the ids whose key is equal, from {id: key}; ids without a key (falsy) take no part."""
    groups = {}
    for oid in sorted(keys, key=natural_key):
        if keys[oid]:
            groups.setdefault(keys[oid], []).append(oid)
    return sorted(((a, b) for ids in groups.values() for i, a in enumerate(ids) for b in ids[i + 1:]),
                  key=lambda p: (natural_key(p[0]), natural_key(p[1])))


def c20_candidates(spec):
    """C20: two REQs (not retired) with the same actor, trigger and result (a statement in the template's form), else
    the same statement words, else the same title words; one line per pair, the first reason that holds."""
    keys = {"same actor, trigger and result": {}, "same statement words": {}, "same title words": {}}
    for rid, req in spec.reqs.items():
        data, body = split_frontmatter(req["path"].read_text(encoding="utf-8"))
        if (data or {}).get("status") == "retired":
            continue
        statement = "\n".join(line for line in check_spec.blank_comments(section(body, "Statement")).splitlines()
                              if not line.lstrip().startswith("|"))
        if PLACEHOLDER.search(SIMILAR_TAG.sub(" ", statement)):
            statement = ""  # an unfilled template statement: only its title compares
        keys["same actor, trigger and result"][rid] = statement_parts(statement)
        keys["same statement words"][rid] = similar_words(statement)
        keys["same title words"][rid] = similar_words(req["title"])
    found, seen = [], set()
    for why, by_id in keys.items():
        for pair in similar_pairs(by_id):
            if pair not in seen:
                seen.add(pair)
                found.append((*pair, why))
    return [f"C20 candidate: {a} ~ {b}: {why}" for a, b, why in sorted(found, key=lambda f: (natural_key(f[0]),
                                                                                          natural_key(f[1])))]


def c22_candidates(spec):
    """C22: two processes (not retired) with the same trigger words and an actor in common."""
    triggers, actors = {}, {}
    for pid, proc in spec.processes.items():
        if proc["status"] == "retired":
            continue
        body = split_frontmatter(proc["path"].read_text(encoding="utf-8"))[1]
        triggers[pid] = similar_words(section(body, "Trigger"))
        actors[pid] = {similar_words(line.lstrip("-* ")) for line in section(body, "Actors").splitlines()} - {
            frozenset()}
    found = []
    for a, b in similar_pairs(triggers):
        shared = actors[a] & actors[b]
        if shared:
            names = sorted(" ".join(sorted(words)) for words in shared)
            found.append(f"C22 candidate: {a} ~ {b}: same trigger and actor ({', '.join(names)})")
    return found


def c23_candidates(spec):
    """C23: two FEATs (not cancelled) with the same use case words (one actor, one goal) or a process step both
    declare in `processes`."""
    feats = {fid: feat for fid, feat in spec.feats.items() if feat.get("status") != "cancelled"}
    goals, steps = {}, {}
    for fid, feat in feats.items():
        line = USE_CASE.search(section(split_frontmatter(feat["path"].read_text(encoding="utf-8"))[1], "Scope"))
        goals[fid] = similar_words(line.group(1)) if line else frozenset()
        steps[fid] = declared_steps(spec, fid, feat)[0]
    found = [(a, b, "same actor and goal") for a, b in similar_pairs(goals)]
    ids = sorted(feats, key=natural_key)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            shared = steps[a] & steps[b]
            if shared:
                found.append((a, b, "same steps " + ", ".join(sorted(shared, key=natural_key))))
    return [f"C23 candidate: {a} ~ {b}: {why}" for a, b, why in sorted(found, key=lambda f: (natural_key(f[0]),
                                                                                          natural_key(f[1])))]


def c21_findings(spec):
    """C21: one contract id that two ENBs provide (check_spec.py's enabler-contract fails it too)."""
    providers = {}
    for eid in sorted(spec.enablers, key=natural_key):
        for api in spec.enablers[eid]["provides"]:
            providers.setdefault(api, []).append(eid)
    return [f"C21 high: contract {api} is provided by {' and '.join(eids)}"
            for api, eids in sorted(providers.items()) if len(eids) > 1]


def c24_findings(spec):
    """C24: one REQ in the Scope of two open blocks, each a versioned FEAT's last block while not validated, delivered
    or cancelled. Blocks are KIT-096's: a FEAT without `## Versions` takes no part, since FEATs written before the
    use-case model share REQs by design."""
    holders = {}
    for fid in sorted(spec.feats, key=natural_key):
        block = open_block(spec.feats[fid])
        if block is None or block["status"] in STATUS_FROZEN:
            continue
        for rid in dict.fromkeys(REQ_ID.findall(block["scope"])):
            holders.setdefault(rid, []).append(f"{fid} {block['name']}")
    return [f"C24 high: {rid} is in the open blocks {', '.join(labels[:-1])} and {labels[-1]}"
            for rid, labels in sorted(holders.items(), key=lambda item: natural_key(item[0])) if len(labels) > 1]


def similar_command(spec):
    """`spec_trace.py similar`: the C21 and C24 findings, then the C20, C22 and C23 candidates, then a summary line;
    exit 1 on a finding, 0 with candidates only."""
    findings = c21_findings(spec) + c24_findings(spec)
    candidates = c20_candidates(spec) + c22_candidates(spec) + c23_candidates(spec)
    for line in findings + candidates:
        print(line)
    def counted(n, word):
        return f"{n} {word}{'' if n == 1 else 's'}"
    print(f"similar: {counted(len(findings), 'finding')} (C21, C24), {counted(len(candidates), 'candidate')} "
          f"(C20, C22, C23); {len(spec.reqs)} REQs, {len(spec.processes)} processes, {len(spec.feats)} FEATs, "
          f"{len(spec.enablers)} ENBs")
    return 1 if findings else 0


RUN_LINE = re.compile(r"^- (\d{4}-\d{2}-\d{2}): run\b", re.M)  # a tech process's History line for one run
DECISION_STATUSES = ("proposed", "approved", "rejected", "superseded")  # decision.schema.json `status`, in order


def add_governance_parser(sub):
    gov = sub.add_parser("governance", help="who decides, approves, owns and runs what, and sdd-check C25 (KIT-099)")
    gov.add_argument("spec", type=Path, nargs="?", help=SPEC_HELP)
    gov.add_argument("--feat", metavar="FEAT-NNN", help="C25 on one FEAT (default: every open FEAT)")


def governance_profile(spec):
    """The profile's `review`, `gates` and `evidence` sections (KIT-087) and their errors; ({}, []) without profile.py beside the
    kit, as in a project's synced copy, so the view then shows the `sdd` keys alone."""
    tool = HERE.parents[1] / "tools" / "profile.py"
    folder = schemas_dir()
    if not tool.is_file() or not (folder / "profile.schema.json").is_file():
        return {}, []
    module = check_spec.profile_module()
    root = check_spec.profile_root(spec.spec_dir)
    resolved, _, errors = module.resolve(root, ["spec_root", "review", "gates", "evidence"], spec_dir=spec.spec_dir,
                                         schemas_dir=folder)
    if root is not None and (root / resolved["spec_root"]).resolve() != spec.spec_dir:
        # Not this spec's profile: its errors are not applied. load_params (spec_trace.load) already printed them in
        # one `profile: note:` line, since profile.py validates the whole file, so they are not printed twice.
        resolved, _, errors = module.resolve(None, ["review", "gates", "evidence"], spec_dir=spec.spec_dir, schemas_dir=folder)
    return resolved, errors


def refused_section(error):
    """`the profile's <section> section refused (...)` for one resolve error, by the key it names (`review.`, `gates.`,
    `evidence.`;
    any other is the sdd section's, PARAMS_REFUSED)."""
    found = re.search(r"\b(review|gates|evidence)\.", error)
    if not found:
        return f"{PARAMS_REFUSED}: {error}"
    name = found.group(1)
    return f"the profile's {name} section refused (profile.py resolve --section {name}): {error}"


def task_table(text):
    """The rows of a FEAT file's task tables, the only place a task row pays a debt (C25): its `## Tasks` table, or
    every version block's `#### Tasks` (KIT-096), read through check_spec.task_sections."""
    return "\n".join(row for _, _, part in check_spec.task_sections(text) for row in task_rows(part).values())


def decider_names(text):
    """The roles a decision's free-text `deciders` names: its parts split at `,`, `;` and ` and `, without the
    parenthesised notes or a part that opens with no letter ("architect, product (owner, 2026-10-17)" -> both roles)."""
    plain = re.sub(r"\([^()]*\)", "", str(text or ""))
    return {part.strip() for part in re.split(r"[,;]| and ", plain) if part.strip()[:1].isalpha()}


GOVERNANCE_TEXT = ("title", "trigger", "severity", "kind", "deciders", "owner")  # the values the view prints


def text_errors(spec, path, data):
    """`<path>: <key> is <value>, not text` for each value the view prints that YAML read as a number, list or map
    (check_spec.py rejects these too; the view says so instead of a traceback, #360)."""
    where = path.relative_to(spec.spec_dir).as_posix()
    return [f"{where}: {key} is {data[key]!r}, not text; quote it" for key in GOVERNANCE_TEXT
            if data.get(key) is not None and not isinstance(data[key], str)]


def governance_records(spec, sub, pattern, errors):
    """(id, frontmatter, whole text, path) of each record under SPEC/sub whose frontmatter has an id; a frontmatter
    that does not parse, or a printed value that is not text, goes to errors instead."""
    out = []
    for path in record_paths(spec.spec_dir, sub, pattern):
        try:
            data, _ = read_spec(spec, path)  # #356: not UTF-8 or not YAML, one error per file
        except SpecFileError as error:
            errors.append(str(error))
            continue
        text = path.read_text(encoding="utf-8")
        if isinstance(data, dict) and data.get("id"):
            errors += text_errors(spec, path, data)
            out.append((str(data["id"]), data, text, path))
    return out


def governance_inputs(spec):
    """The decisions, debts and FEATs the view reads, plus the errors of those and of the processes' printed values."""
    errors = []
    records = {sub: governance_records(spec, sub, pattern, errors)
               for sub, pattern in (("decisions", "*.md"), ("debts", "DEBT-*.md"), ("features", "FEAT-*.md"))}
    for process in spec.processes.values():
        data, _ = split_frontmatter(process["path"].read_text(encoding="utf-8"))  # load() parsed it already
        errors += text_errors(spec, process["path"], data)
    return records, errors


def cites(text, rid):
    return re.search(rf"\b{re.escape(rid)}\b", text) is not None


def debt_payment(debt, data, feats, decisions):
    """A debt's Payment cell: its status, the FEATs whose Tasks rows cite it and, for an accepted one, the approved
    decisions that name it."""
    status = data.get("status") or PENDING
    citing = [fid for fid, text in feats.items() if cites(task_table(text), debt)]
    if status == "accepted":
        accepting = [did for did, d, text, _ in decisions if d.get("status") == "approved" and cites(text, debt)]
        return f"accepted by {', '.join(accepting)}" if accepting else "accepted; no approved decision names it"
    if citing:
        return f"{status}; {', '.join(citing)} plans it" if status == "open" else f"{status} by {', '.join(citing)}"
    return status


def tech_process_row(spec, pid, process):
    """A tech process's row: its first Trigger line (who runs it and when) and the latest `- YYYY-MM-DD: run` line."""
    data, body = split_frontmatter(process["path"].read_text(encoding="utf-8"))
    trigger = next((line[2:].strip() for line in section(body, "Trigger").splitlines() if line.startswith("- ")), "")
    trigger = re.sub(r"^\[[A-Z]+\]\s*", "", trigger)
    runs = sorted(RUN_LINE.findall(section(body, "History")))
    owner = str(data.get("owner") or PENDING)
    link = process["path"].relative_to(spec.spec_dir).as_posix()
    return (f"| [{pid}]({link}) | {cell(process['title'])} | {process['status']} | {cell(owner)} | {cell(trigger)} | "
            f"{runs[-1] if runs else 'never'} |")


def debt_findings(spec, debts, feats, decisions, fid=None):
    """C25: an open FEAT (or the one fid names) whose `enablers` names an ENB with an open debt, where no row of the
    FEAT's Tasks table cites the debt (pays it) and no approved decision the FEAT file cites names it (accepts it)."""
    approved = {did: text for did, d, text, _ in decisions if d.get("status") == "approved"}
    findings = []
    for feat_id, _, text, _ in feats:
        data, _ = split_frontmatter(text)
        if (fid and feat_id != fid) or (not fid and data.get("status") in STATUS_FROZEN):
            continue
        for eid in listed(data, "enablers"):
            for did, debt, _, _ in debts:
                if debt.get("status") != "open" or eid not in listed(debt, "enablers") or cites(task_table(text), did):
                    continue
                if any(cites(text, dec) and cites(body, did) for dec, body in approved.items()):
                    continue
                findings.append(f"- C25: {feat_id} touches {eid}, whose {did} is open (trigger: {debt.get('trigger')}"
                                f"): a task row pays it (cites {did}), or the FEAT cites an approved decision that "
                                "accepts it")
    return findings


def render_governance(spec, profile, records, fid=None):
    """The governance view (E § 14.2 item 4): every value comes from where it is kept; nothing here is a copy."""
    review, gates, sdd = profile.get("review") or {}, profile.get("gates") or {}, spec.params
    decisions, debts, feats = records["decisions"], records["debts"], records["features"]
    lines = ["# Governance", "",
             "Generated by `spec_trace.py governance` from the profile (`.ai-kit.yaml`), the "
             "decisions, debts, enablers and processes; never edited by hand.", "",
             "## Approvals", "", "| Key | Value |", "|---|---|"]
    keys = [("sdd.owner_approvals", ", ".join(sdd.get("owner_approvals") or []) or PENDING),
            ("evidence.visual_approval", (profile.get("evidence") or {}).get("visual_approval", "none")),
            ("sdd.commits_by", sdd.get("commits_by"))]
    if review:
        bars = review.get("bar_paths") or {}
        keys += [("review.rounds", review.get("rounds")),
                 ("review.independent_reviewer", str(review.get("independent_reviewer")).lower()),
                 ("review.bar_paths.full", ", ".join(bars.get("full") or []) or PENDING)]
    lines += [f"| {key} | {cell(str(value) if value is not None else '')} |" for key, value in keys]
    lines += ["", "## Protected paths", ""]
    paths = [(path, label, "sdd.protected_paths") for path, label in (sdd.get("protected_paths") or {}).items()]
    paths += [(glob, label, "gates.protected_paths")
              for label, globs in (gates.get("protected_paths") or {}).items() for glob in globs]
    lines += (["| Path | Label | Source |", "|---|---|---|"]
              + [f"| `{path}` | {label} | {source} |" for path, label, source in paths]) if paths else ["none"]
    lines += ["", "## Decisions by kind", ""]
    kinds = {}
    for _, data, _, _ in decisions:
        kinds.setdefault(str(data.get("kind") or PENDING), []).append(data)
    rows = [f"| {kind} | {cell(', '.join(sorted({n for d in group for n in decider_names(d.get('deciders'))})))} | "
            + " | ".join(str(sum(d.get("status") == s for d in group)) for s in DECISION_STATUSES) + " |"
            for kind, group in sorted(kinds.items())]
    lines += (["| Kind | Deciders | " + " | ".join(s.capitalize() for s in DECISION_STATUSES) + " |",
               "|---|---|---|---|---|---|"] + rows) if rows else ["none"]
    lines += ["", "## Owners", ""]
    owners = {}
    for eid, enabler in spec.enablers.items():
        owners.setdefault(str(enabler["owner"] or PENDING), ([], []))[0].append(eid)
    for pid, process in spec.processes.items():
        data, _ = split_frontmatter(process["path"].read_text(encoding="utf-8"))
        owners.setdefault(str(data.get("owner") or PENDING), ([], []))[1].append(f"{pid} ({process['kind']})")
    lines += (["| Owner | Enablers | Processes |", "|---|---|---|"]
              + [f"| {cell(owner)} | {', '.join(e) or PENDING} | {', '.join(p) or PENDING} |"
                 for owner, (e, p) in sorted(owners.items())]) if owners else ["none"]
    lines += ["", "## Tech processes", "", "`Trigger`: the first line of its Trigger section; `Last run`: its latest "
              "`- YYYY-MM-DD: run` History line.", ""]
    tech = [tech_process_row(spec, pid, p) for pid, p in spec.processes.items() if p["kind"] == "tech"]
    lines += (["| Process | Title | Status | Owner | Trigger | Last run |", "|---|---|---|---|---|---|"]
              + tech) if tech else ["none"]
    lines += ["", "## Debts", ""]
    texts = {feat_id: text for feat_id, _, text, _ in feats}
    rows = [f"| [{did}]({path.relative_to(spec.spec_dir).as_posix()}) | {cell(data.get('title'))} | "
            f"{data.get('severity') or PENDING} | {cell(data.get('trigger'))} | "
            f"{', '.join(listed(data, 'enablers')) or PENDING} | {debt_payment(did, data, texts, decisions)} |"
            for did, data, _, path in debts]
    lines += (["| Debt | Title | Severity | Trigger | Enablers | Payment |", "|---|---|---|---|---|---|"]
              + rows) if rows else ["none"]
    lines += ["", "## Debt payment (C25)", ""]
    if not spec.enablers and not (spec.spec_dir / "enablers").is_dir():
        lines.append("C25: off (no enablers/ folder; it applies once debts and FEATs name ENBs)")
    else:
        lines += debt_findings(spec, debts, feats, decisions, fid) or ["none"]
    return lines


def governance_command(spec, fid):
    """`spec_trace.py governance`: print the view; exit 0 whatever C25 finds (sdd-check judges each trigger), 1 on an
    unknown --feat, a refused profile or a record the view cannot read (one `FAIL:` line each, no view)."""
    if fid and fid not in spec.feats:
        return report([f"{fid} does not exist in features/"], "")
    profile, errors = governance_profile(spec)
    if spec.param_errors or errors:  # profile.py validates the whole file, so both lists may hold one error
        return report([refused_section(error) for error in dict.fromkeys(spec.param_errors + errors)], "")
    records, errors = governance_inputs(spec)
    if errors:
        return report(errors, "")
    print("\n".join(render_governance(spec, profile, records, fid)))
    return 0


# --------------------------------------------------------------------------- our pattern (KIT-098)
# sdd-constitution/references/pattern.md: SysML link names, DDD content, Backstage names for ENBs, SAFe work items.

BACKSTAGE_VERSION = "backstage.io/v1alpha1"
LIFECYCLE = {"proposed": "experimental", "approved": "production", "retired": "deprecated"}  # from ENB status
API_TYPES = {"api": "openapi", "message": "asyncapi", "event": "asyncapi"}  # every other contract kind: a Resource
DOMAIN_ANNOTATION = "agent-rules-kit/domain"  # a Backstage Component has no `domain`; the portal's System holds one
KIT_ROOT = HERE.parents[2]
BACKSTAGE_NAME = re.compile(r"^(?=.{1,63}$)[A-Za-z0-9]+(?:[-_.][A-Za-z0-9]+)*$")  # metadata.name


def ids(values):
    return ", ".join(sorted(values, key=natural_key)) or PENDING


def link_views(spec):
    """The Links (SysML) view: each link, written once elsewhere, named by its SysML relation. Only with processes or
    enablers, so a spec with neither renders its matrix as before."""
    if not (spec.processes or spec.enablers):
        return []
    refined, allocated = {}, {}
    for fid, feat in spec.feats.items():
        for rid in feat["requirements"]:
            refined.setdefault(str(rid), set()).add(fid)
    for eid, links in spec.enabler_links.items():
        for fid, _ in links["feature"]:
            allocated.setdefault(fid, set()).add(eid)
    lines = [
        "",
        "## Links (SysML)",
        "",
        "Each link by its SysML name (skill sdd-constitution, `pattern.md`): `derive`, the journey or process steps",
        "whose Rules cite the REQ; `refine`, the FEATs (use cases) whose `requirements` list it; `satisfy`, the ENBs whose",
        "Aggregates or Qualities cite it; `verify`, the tests at those steps; `allocate`, the ENBs a FEAT's `enablers`",
        "names.",
        "",
        "| Rule | derive (steps) | refine (FEATs) | satisfy (ENBs) | verify (tests) |",
        "|---|---|---|---|---|",
    ]
    for rid in sorted(spec.reqs, key=natural_key):
        steps = [s for s in spec.all_steps if rid in s.rules]
        satisfy = [eid for eid, enabler in spec.enablers.items() if rid in enabler["satisfies"]]
        lines.append(f"| {rid} | {step_list(steps)} | {ids(refined.get(rid, ()))} | {ids(satisfy)} | "
                     f"{tests_of(steps)} |")
    lines += ["", "| FEAT (use case) | refine (REQs) | allocate (ENBs) |", "|---|---|---|"]
    for fid in sorted(spec.feats, key=natural_key):
        reqs = [str(r) for r in spec.feats[fid]["requirements"]]
        lines.append(f"| {fid} | {ids(reqs)} | {ids(allocated.get(fid, ()))} |")
    return lines


def api_definition(spec, row, out_dir):
    """A `$text` reference, relative to the catalog file, when `Schema or file` names one existing file; else a stub of
    the row (Accessed at, Schema or file, Version), which Backstage shows as text, not as a parsed spec."""
    paths = BACKTICKED.findall(row.get("Schema or file", ""))
    if len(paths) == 1 and not any(ch in paths[0] for ch in "*?[") and glob_segments(paths[0]) is not None:
        target = spec.root / paths[0]
        if target.is_file():
            rel = os.path.relpath(os.path.realpath(target), out_dir)
            return {"$text": rel if rel.startswith("..") else f"./{rel}"}
    return "".join(f"{key}: {row.get(key, '')}\n" for key in ("Accessed at", "Schema or file", "Version"))


def catalog_entities(spec, out_dir):
    """The Backstage entities of the ENBs: a Component per ENB, an API per api, message or event contract and a
    Resource per other contract, in ENB then table order."""
    docs = []
    for eid, enabler in spec.enablers.items():
        data, _ = split_frontmatter(enabler["path"].read_text(encoding="utf-8"))
        lifecycle = LIFECYCLE.get(enabler["status"], "experimental")
        system = {"system": str(data["system"])} if data.get("system") else {}
        owner = {"owner": str(enabler["owner"]), **system}
        metadata = {"name": eid, "title": str(enabler["title"])}
        if data.get("domain"):
            metadata["annotations"] = {DOMAIN_ANNOTATION: str(data["domain"])}
        provides = [api for api, row in enabler["provides"].items() if row.get("Kind") in API_TYPES]
        consumes = [api for api, row in enabler["requires"].items() if row.get("Kind") in API_TYPES]
        depends = [f"component:{e}" for e in listed(data, "dependsOn")]
        depends += [f"resource:{api}" for api, row in enabler["requires"].items() if row.get("Kind") not in API_TYPES]
        fields = {"type": "service", "lifecycle": lifecycle, **owner}
        for key, values in (("providesApis", provides), ("consumesApis", consumes), ("dependsOn", depends)):
            if values:
                fields[key] = values
        docs.append({"apiVersion": BACKSTAGE_VERSION, "kind": "Component", "metadata": metadata, "spec": fields})
        for api, row in enabler["provides"].items():
            about = {"name": api, "description": f"{row.get('Kind')} contract of {eid}"}
            if row.get("Kind") in API_TYPES:
                definition = api_definition(spec, row, out_dir)
                docs.append({"apiVersion": BACKSTAGE_VERSION, "kind": "API", "metadata": about, "spec": {
                    "type": API_TYPES[row["Kind"]], "lifecycle": lifecycle, **owner, "definition": definition}})
            else:
                docs.append({"apiVersion": BACKSTAGE_VERSION, "kind": "Resource", "metadata": about, "spec": {
                    "type": row.get("Kind"), **owner, "dependencyOf": [f"component:{eid}"]}})
    return docs


def inside_kit(path):
    """True when path resolves inside the kit checkout this script runs from; a synced copy has no kit around it."""
    if not (KIT_ROOT / "plugins" / "guardrails").is_dir():
        return False
    try:
        Path(os.path.realpath(path)).relative_to(os.path.realpath(KIT_ROOT))
    except ValueError:
        return False
    return True


def catalog_command(spec, out, force):
    """`spec_trace.py catalog`: write the ENBs as Backstage catalog-info.yaml to `out`; off, exit 0, without enablers/."""
    if not spec.enablers and not (spec.spec_dir / "enablers").is_dir():
        print("catalog: off (no enablers/ folder; nothing to export)")
        return 0
    errors = list(spec.errors) + [f"{eid}: owner is empty" for eid, e in spec.enablers.items() if not e["owner"]]
    if Path(out).is_symlink():
        errors.append(f"{out} is a symbolic link; name a regular file")
    elif inside_kit(out):
        errors.append(f"{out} is inside the kit checkout; name a path in the project or the portal's repository")
    elif Path(out).exists() and not force:
        errors.append(f"{out} exists; pass --force to overwrite it")
    docs = catalog_entities(spec, os.path.realpath(Path(out).absolute().parent))
    errors += [f"{doc['metadata']['name']} is not a valid Backstage name (1 to 63 letters or digits joined by -, _ "
               "or .)" for doc in docs if not BACKSTAGE_NAME.match(doc["metadata"]["name"])]
    if errors:
        return report(errors, "")
    header = "# Generated by spec_trace.py catalog from the spec's enablers/ (KIT-098); never edit by hand.\n"
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(header + yaml.safe_dump_all(docs, sort_keys=False, allow_unicode=True, explicit_start=True),
                         encoding="utf-8")
    print(f"catalog: wrote {out} ({len(docs)} entities from {len(spec.enablers)} enablers)")
    return 0


def diagram_command(spec, pid):
    """`spec_trace.py diagram`: a Mermaid flowchart of one process's main and alternative steps, to stdout."""
    process = spec.processes.get(pid or "")
    if process is None:
        return report([f"{pid}: unknown process in processes/"], "")
    steps = [s for s in process["steps"] if not s.id.startswith("P")]
    main = [s for s in steps if s.id.startswith("S")]
    lines = ["```mermaid", "flowchart TD"]
    lines += ['  {0}["{0} {1}"]'.format(s.id, s.action.replace('"', "#quot;")) for s in steps]
    lines += [f"  {a.id} --> {b.id}" for a, b in zip(main, main[1:])]
    lines += [f"  {s.at} -.-> {s.id}" for s in steps if s.id.startswith("A")]
    print("\n".join(lines + ["```"]))
    return 0


def journeys_on(spec) -> bool:
    """`sdd.journeys`; absent = on when the spec has a journeys/ folder."""
    value = spec.params.get("journeys")
    return value if isinstance(value, bool) else (spec.spec_dir / "journeys").is_dir()


def check(spec):
    errors = spec.errors + symmetry_errors(spec)
    errors += version_errors(spec)
    if spec.params.get("spec_index"):
        errors += index_errors(spec)
    matrix = spec.spec_dir / MATRIX
    # The matrix is required with journeys or processes and kept fresh once it exists; a project with none needs none.
    # Under `sdd.matrix: artifact` (KIT-121) it is not committed, so check never reads it.
    if not matrix_artifact(spec) and (journeys_on(spec) or spec.processes or spec.enablers or
            (spec.spec_dir / "processes").is_dir() or (spec.spec_dir / "enablers").is_dir()
            or matrix.exists()) and (
            not matrix.exists() or matrix.read_text(encoding="utf-8") != render_matrix(spec)):
        errors.append(f"{matrix} is stale or missing: run spec_trace.py generate on the spec directory")
    return errors


def index_errors(spec):
    """`sdd.spec_index`: every functional and non-functional REQ file and every journey file has a linked table row in
    spec.md, and each such link points to an existing file. Paths are relative to the spec directory."""
    index = spec.spec_dir / "spec.md"
    if not index.exists():
        return ["spec.md is missing"]
    base = spec.spec_dir.resolve()
    indexed, errors = set(), []
    embedded = {str(req["path"].relative_to(base)): req["path"] for req in spec.reqs.values()
                if isinstance(req["path"], RecordPath) and req["path"].record_id}
    indexed_records = set()
    for line in index.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|"):
            continue
        for match in INDEX_LINK.finditer(line):
            address = match.group(1)
            if address in embedded:
                indexed_records.add(address)
                continue
            target, _, anchor = address.partition("#")
            if target.startswith("features/") and REQ_ID.fullmatch(anchor.upper()):
                errors.append(f"spec.md: link points to missing record {address}")
                continue
            if not target or "://" in target:
                continue
            path = (index.parent / target).resolve()
            try:
                rel = path.relative_to(base).as_posix()
            except ValueError:
                continue
            if not re.match(r"^(requirements/functional/REQ-F-|requirements/non-functional/REQ-NF-|journeys/J-)"
                            r".*\.md$", rel):
                continue
            if path.is_file():
                indexed.add(path)
            else:
                errors.append(f"spec.md: link points to missing file {rel}")
    candidates = [*(base / "requirements" / "functional").glob("REQ-F-*.md"),
                  *(base / "requirements" / "non-functional").glob("REQ-NF-*.md"), *(base / "journeys").glob("J-*.md")]
    errors += [f"{path.relative_to(base).as_posix()} has no row in spec.md"
               for path in sorted(candidates) if path.resolve() not in indexed]
    errors += [f"{address} has no row in spec.md" for address in embedded if address not in indexed_records]
    return errors


def open_rows(feat):
    """`Tn state` for each row that is not closed."""
    return [f"{tid} {state}" for tid, state in feat["task_status"].items() if state not in ROW_CLOSED]


ROW_STARTED = ("doing", "done")  # a row whose work has begun (KIT-068 states): it moves the FEAT to in-progress


def started_rows(feat):
    """`Tn state` for each row whose work has begun."""
    return [f"{tid} {state}" for tid, state in feat["task_status"].items() if state in ROW_STARTED]


def derived_status(feat):
    """Return the status the task rows imply (in-progress at most), or the current one when they imply none: a
    `doing` or `done` row means the work has begun. A validated FEAT with an open row (a refused release filed one)
    goes back to in-progress, so sdd-review runs again."""
    feat = block_view(feat)
    if feat["status"] == "validated" and open_rows(feat):
        return "in-progress"
    if feat["status"] in STATUS_FROZEN or not started_rows(feat):
        return feat["status"]
    return "in-progress"


def status_errors(spec):
    errors = [f"{fid}: status={feat['status']!r} but its task rows imply {derived_status(feat)!r}: "
              "run spec_trace.py status --write"
              for fid, feat in spec.feats.items() if derived_status(feat) != feat["status"]]
    errors += [f"{fid}: status={feat['status']!r} but {tid} is {state!r}: sdd-review closes a FEAT only when "
               "every row is done"
               for fid, feat in spec.feats.items() if feat["status"] in STATUS_CLOSED
               for tid, state in feat["task_status"].items() if state not in ROW_CLOSED]
    return errors


def set_status(path, new, today):
    """Rewrite the frontmatter `status` and `updated` of a FEAT or NEED file. `updated` becomes `today` in every file
    this rewrites, as in `rewrite_frontmatter`: a FEAT already dated `today` (one created the same day) shows no
    diff on that line, which is why a run over FEATs of different ages looks uneven in `git log -p`."""
    text = path.read_text(encoding="utf-8")
    head, sep, rest = text.partition("\n---\n")
    head = re.sub(r"(?m)^status:.*$", f"status: {new}", head, count=1)
    if re.search(r"(?m)^updated:", head):
        head = re.sub(r"(?m)^updated:.*$", f'updated: "{today}"', head, count=1)
    else:
        head = re.sub(r"(?m)^(status:.*)$", rf'\1\nupdated: "{today}"', head, count=1)
    path.write_text(head + sep + rest, encoding="utf-8")


def append_history(path, entry):
    """Append `entry` after the last line of the file's `## History` list (a new section when it has none)."""
    lines = path.read_text(encoding="utf-8").split("\n")
    start = next((i for i, line in enumerate(lines) if line == "## History"), None)
    if start is None:
        lines += ["", "## History", "", entry]
    else:
        end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
        last = max((i for i in range(start, end) if lines[i].startswith("- ")), default=start + 1)
        while last + 1 < end and lines[last + 1].startswith((" ", "\t")) and lines[last + 1].strip():
            last += 1  # past the bullet's continuation lines, so the new line never splits it
        lines.insert(last + 1, entry)
    path.write_text("\n".join(lines), encoding="utf-8")


def rewrite_status(spec, today):
    """Rewrite `status` and `updated` of every FEAT whose rows imply another status; return the ids."""
    changed = []
    for fid, feat in spec.feats.items():
        feat = block_view(feat)
        new = derived_status(feat)
        if new == feat["status"]:
            continue
        set_status(feat["path"], new, today)
        set_block_status(feat, new)
        if feat["status"] == "validated":
            append_history(feat["path"], f"- {today} status: validated -> in-progress (reopened: "
                                         f"{', '.join(open_rows(feat))})")
        else:
            append_history(feat["path"], f"- {today} status: {feat['status']} -> in-progress "
                                         f"({', '.join(started_rows(feat))})")
        changed.append(f"{fid}: {feat['status']} -> {new}")
    return changed


TRACKED = "—"  # KIT-121: the Status cell of a row whose state its GitHub issue holds


def github_rows(spec):
    """`sdd.row_status: github` (KIT-121): a row that has an issue reads its state from GitHub, never from its cell,
    and no tool writes a row state to the repository."""
    return (spec.params or {}).get("row_status") == "github"


def matrix_artifact(spec):
    """`sdd.matrix: artifact` (KIT-121): traceability.md is generated where it is read and never committed."""
    return (spec.params or {}).get("matrix") == "artifact"


def release_mode(spec):
    """The project's `sdd.release` (KIT-067) from the resolved profile (KIT-087 P4: not spec.md), `merge` when
    absent, so a kind preset reaches it too."""
    mode = (spec.params or {}).get("release")
    return mode if mode in ("merge", "manual") else "merge"


def load_needs(spec_dir):
    """Every NEED file, settled or open: NEED id -> (path, frontmatter)."""
    needs = {}
    for path in record_paths(spec_dir, "needs", "NEED-*.md"):
        data, _ = split_frontmatter(path.read_text(encoding="utf-8"))
        if isinstance(data, dict) and data.get("id"):
            needs[str(data["id"])] = (path, data)
    return needs


CLOSURE_LINE = re.compile(r"^- \d{4}-\d{2}-\d{2} (sdd-review|sdd-release): (validated|delivered)\b", re.M)
LEGACY_DELIVERED = re.compile(r"^- \d{4}-\d{2}-\d{2} delivered before sdd-review\b", re.M)


def has_history_line(path, status):
    """True when the FEAT's History holds the line check_spec.py requires for `status` (rule feature-closure)."""
    match = re.search(r"(?ms)^## History[ \t]*$(.*?)(?=^## |\Z)", path.read_text(encoding="utf-8"))
    history = match.group(1) if match else ""
    marks = {m.groups() for m in CLOSURE_LINE.finditer(history)}
    if status == "validated":
        return ("sdd-review", "validated") in marks
    return bool(marks & {("sdd-release", "delivered"), ("sdd-review", "delivered")} or LEGACY_DELIVERED.search(history))


def closure_gaps(spec, fid, needs):
    """What keeps sdd-review from closing the FEAT: open rows, no closure record, unfilled journey steps."""
    feat = spec.feats[fid]
    gaps = [] if feat["task_status"] else [f"{fid} has no task row with a Status cell"]
    gaps += [f"{fid} {tid} is {state}: every row is done before sdd-review"
             for tid, state in feat["task_status"].items() if state not in ROW_CLOSED]
    target = "delivered" if release_mode(spec) == "merge" else "validated"
    gaps += closure_record_gaps(fid, feat, target=target)
    for nid, (_, need) in needs.items():
        if fid not in listed(need, "features"):
            continue
        seen = set()

        def unfilled(step, via):
            missing = [c for c, ok in (("Implemented by", step.tasks or step.runbook),
                                       ("Proven by", step.tests or step.manual))
                       if not ok]
            if missing and not step.id.startswith("P") and step.ref not in seen:
                seen.add(step.ref)
                gaps.append(f"{step.ref}: {' and '.join(missing)} still `{PENDING}`; {nid}, which lists {fid}, "
                            f"lists {via}")

        for jid in listed(need, "journeys"):
            journey = spec.journeys.get(jid)
            if journey is None:
                gaps.append(f"{nid} lists {jid}, which has no journey file")
                continue
            for step in journey["steps"]:
                if step.cites:  # a step that cites a process is filled when the steps it expands to are
                    for cited in step.expands:
                        unfilled(cited, f"{jid} ({step.ref} cites it)")
                else:
                    unfilled(step, jid)
        for pid in listed(need, "processes"):
            process = spec.processes.get(pid)
            if process is None:
                gaps.append(f"{nid} lists {pid}, which has no process file")
                continue
            for step in process["steps"]:
                unfilled(step, pid)
    return gaps


def deliver_needs(spec, fid, step, today, needs):
    """Move each open NEED that lists fid, and whose FEATs are now all delivered and cover its REQs, to delivered."""
    spec.feats[fid]["status"] = "delivered"
    moved = []
    for nid, (path, need) in needs.items():
        if fid in listed(need, "features") and need.get("status") not in NEED_SETTLED \
                and delivered_by_its_feats(spec, need):
            set_status(path, "delivered", today)
            append_history(path, f"- {today} {step}: delivered ({', '.join(listed(need, 'features'))})")
            moved.append(f"{nid}: {need.get('status')} -> delivered")
    return moved


def validate(spec, fid, ref, today, check_only):
    """sdd-review's status move; returns the exit code."""
    feat = spec.feats.get(fid)
    if feat is None:
        raise SystemExit(f"{fid} is not a FEAT in {spec.spec_dir}")
    mode = release_mode(spec)
    target = "delivered" if mode == "merge" else "validated"
    already = feat["status"] == target
    if already and has_history_line(feat["path"], target):
        print(f"{fid} is already {target}")
        return 0
    if not already and feat["status"] not in VALIDATE_FROM:
        return report([f"{fid} is {feat['status']}: sdd-review validates a FEAT that is "
                       f"{', '.join(VALIDATE_FROM)}"], "")
    needs = load_needs(spec.spec_dir)
    gaps = closure_gaps(spec, fid, needs)
    if gaps or check_only:
        return report(gaps, f"{fid}: ready to validate ({target} under release: {mode})")
    suffix = " (release: merge)" if target == "delivered" else ""
    if already:
        append_history(feat["path"], f"- {today} sdd-review: {target} at {ref}{suffix}")
        print(f"{fid}: already {target} without its History line; added it (sdd-review at {ref})")
        return 0
    set_status(feat["path"], target, today)
    set_block_status(feat, target)
    append_history(feat["path"], f"- {today} sdd-review: {target} at {ref}{suffix}")
    print(f"{fid}: {feat['status']} -> {target} (sdd-review at {ref}, release: {mode})")
    for line in deliver_needs(spec, fid, "sdd-review", today, needs) if target == "delivered" else []:
        print(line)
    return 0


NUMBER_WORDS = {"two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
                "eleven": 11, "twelve": 12}
ROW_COUNT = re.compile(r"\b(\d+|" + "|".join(NUMBER_WORDS) + r")\s+(?:task\s+)?rows\b", re.I)
CONDITIONAL = re.compile(r"\b(until|once)\s+(?:(FEAT-\d{3,})\s+)?(T\d+)\b", re.I)


def sections(body):
    """{heading: text} of a markdown body split on `## ` headings, HTML comments removed."""
    out, current = {}, None
    for line in re.sub(r"(?s)<!--.*?-->", "", body).splitlines():
        if line.startswith("## "):
            current = line[3:].strip()
            out[current] = []
        elif current is not None:
            out[current].append(line)
    return {k: "\n".join(v) for k, v in out.items()}


def proving_tokens(path):
    """The tests a REQ's `Proving test` line names: backticked names reduced to their stem, else task refs."""
    text = path.read_text(encoding="utf-8")
    match = re.search(r"(?ms)^- Proving test:(.*?)(?=^- |^#|\Z)", text)
    if not match:
        return []
    spans = BACKTICKED.findall(match.group(1))
    if spans:
        return [Path(span.split()[0]).name.split(".")[0] for span in spans if span.split()]
    return TASK_REF.findall(match.group(1))


SENTENCE_END = re.compile(r"[.!?;)\]`'\"»]\s*$")  # a colon introduces the bullet's continuation, so it ends nothing


# The one-line History bullets this tool writes: complete as written, though some end on a sha, a version or a row id.
TOOL_LINE = re.compile(r"^- \d{4}-\d{2}-\d{2} (sdd-review: (validated|delivered) at \S+( \(release: merge\))?"
                       r"|sdd-release: delivered in \S+|done: T\d+( \([^()]*\))?|delivered before sdd-review"
                       r"|status: validated -> in-progress \(reopened: [^()]*\)|[\w-]+: delivered \([^()]*\))\s*$")


def complete(line):
    return bool(SENTENCE_END.search(line) or TOOL_LINE.match(line))


def history_splits(fid, history):
    """A History bullet that stops mid-sentence, then one or more complete bullets (each ends a sentence or is a line
    this tool writes), then an indented line: those bullets were inserted inside the first one (the calibration's
    FEAT-097; consumer FEAT-004 and FEAT-021 hold several). An incomplete bullet before the indented line owns it, so a
    one-line bullet merely left unterminated is not flagged (consumer FEAT-030 at d23561cba)."""
    lines, found = history.splitlines(), []
    for i, first in enumerate(lines):
        if not first.startswith("- ") or complete(first):
            continue
        j = i + 1
        while j < len(lines) and lines[j].startswith("- ") and complete(lines[j]):
            j += 1
        n = j - i - 1
        if n and j < len(lines) and lines[j].startswith((" ", "\t")) and lines[j].strip():
            found.append(f"{fid}: History bullet '{first[:48].strip()}…' is split by "
                         f"{'the line' if n == 1 else f'{n} lines'} inserted after it ('{lines[i + 1][:48].strip()}…'): "
                         f"move {'that line' if n == 1 else 'them'} below the bullet's last line")
    return found


def lint_feat(spec, fid):
    """Stale markers and trace gaps on one FEAT."""
    feat = spec.feats[fid]
    _, body = split_frontmatter(feat["path"].read_text(encoding="utf-8"))
    secs, found = sections(body), []
    for title, text in secs.items():
        for line in text.splitlines():
            if "Not verified" in line:
                found.append(f"{fid}: 'Not verified' left in {title}: {line.strip()}")
    if re.search(r"\bpending\b", secs.get("Audit", ""), re.I):
        found.append(f"{fid}: Audit still says Pending")
    found += [f"{fid}: [PROPOSAL] in Scope: {line.strip()}" for line in secs.get("Scope", "").splitlines()
              if "[PROPOSAL]" in line]
    found += [f"{fid}: [HYPOTHESIS] in Open questions: {line.strip()}"
              for line in secs.get("Open questions", "").splitlines() if "[HYPOTHESIS]" in line]
    found += history_splits(fid, secs.get("History", ""))
    found += [f"{fid}: [HYPOTHESIS] in done row {tid}" for tid, row in feat["tasks"].items()
              if "[HYPOTHESIS]" in row and feat["task_status"].get(tid) in ROW_CLOSED]
    for title, text in secs.items():
        if title == "History":
            continue
        for m in CONDITIONAL.finditer(text):
            other = spec.feats.get(m.group(2) or fid, {})
            state = other.get("task_status", {}).get(m.group(3))
            if state in ROW_CLOSED:
                found.append(f"{fid}: '{m.group(1)} {m.group(3)}' but {m.group(3)} is {state} ({title}): rewrite it as "
                             "the current fact or delete it")
    for m in ROW_COUNT.finditer(secs.get("Plan", "")):
        said = int(m.group(1)) if m.group(1).isdigit() else NUMBER_WORDS[m.group(1).lower()]
        counted, where = planned_rows(feat)
        if said != counted:
            found.append(f"{fid}: Plan says {said} rows, {where} has {counted}")
    if spec.journeys or spec.processes:
        for rid in feat["requirements"]:
            if rid not in spec.reqs or spec.reqs[rid].get("status") == "retired":
                continue  # a retired REQ (its rule and tests removed by a decision) has no proving test to trace
            cell = tests_of([s for s in spec.all_steps if rid in s.rules])
            for token in proving_tokens(spec.reqs[rid]["path"]):
                if cell == "—":
                    found.append(f"{rid}: its trace row lists no test (proving test {token}, {fid})")
                    break
                if token not in cell:
                    found.append(f"{rid}: proving test {token} is not in its trace row ({cell})")
    return found


def lint(spec, fid):
    """The closure lint on fid, or on every validated or delivered FEAT; returns the exit code."""
    if fid and fid not in spec.feats:
        raise SystemExit(f"{fid} is not a FEAT in {spec.spec_dir}")
    targets = [fid] if fid else [f for f, feat in spec.feats.items() if feat["status"] in STATUS_CLOSED]
    found = [line for target in targets for line in lint_feat(spec, target)]
    return report(found, f"spec-trace lint: OK ({len(targets)} FEATs)")


def deliver(spec, fid, ref, today):
    """sdd-release's status move; returns the exit code."""
    feat = spec.feats.get(fid)
    if feat is None:
        raise SystemExit(f"{fid} is not a FEAT in {spec.spec_dir}")
    if feat["status"] == "delivered":
        print(f"{fid} is already delivered")
        return 0
    if feat["status"] != "validated":
        return report([f"{fid} is {feat['status']}: sdd-review validates it first (spec_trace.py validate)"], "")
    set_status(feat["path"], "delivered", today)
    set_block_status(feat, "delivered")
    append_history(feat["path"], f"- {today} sdd-release: delivered in {ref}")
    print(f"{fid}: validated -> delivered (sdd-release in {ref})")
    for line in deliver_needs(spec, fid, "sdd-release", today, load_needs(spec.spec_dir)):
        print(line)
    return 0


def mark_done(spec, fid, tid, pr, today):
    """Set the Status cell of a task row to `done` and append a History line; return a message."""
    feat = spec.feats.get(fid)
    if feat is None or tid not in feat["tasks"]:
        raise SystemExit(f"{fid} {tid} is not a task row of a FEAT in {spec.spec_dir}")
    if github_rows(spec):
        raise SystemExit(f"{fid} {tid}: sdd.row_status is github (KIT-121): a row is done when its issue is closed "
                         "or its PR merged, and nothing marks it in the repository")
    text = feat["path"].read_text(encoding="utf-8")
    _, body = split_frontmatter(text)
    column = status_column(body)
    if column is None:
        raise SystemExit(f"{fid} has no Status column in its task table")
    if feat["task_status"].get(tid) == "done":
        return f"{fid} {tid} is already done"
    old = feat["tasks"][tid]
    pieces = row_parts(old)
    pieces[column + 1] = " done "
    feat["path"].write_text(text.replace(old, "|".join(pieces), 1), encoding="utf-8")
    append_history(feat["path"], f"- {today} done: {tid}" + (f" ({pr})" if pr else ""))
    return f"{fid} {tid} -> done"


def git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, check=False)


def file_at(root, rev, path):
    source = path.source if isinstance(path, RecordPath) else path
    shown = git(root, "show", f"{rev}:{source.relative_to(root).as_posix()}")
    if shown.returncode != 0:
        return ""
    if isinstance(path, RecordPath):
        records = read_records(source, shown.stdout)
        if path.record_id:
            return next((projected_text(record, shown.stdout) for record in records if record.id == path.record_id), "")
        return project_document(shown.stdout, records)
    return shown.stdout


@reuse_record_parses()
def changes(spec, base, head):
    """Return [(label, steps)] for every REQ, FEAT task row, FEAT text or journey the diff changes."""
    try:
        spec_rel = spec.spec_dir.relative_to(spec.root).as_posix()
    except ValueError:
        spec_rel = "."
    diff = git(spec.root, "diff", "--name-only", f"{base}...{head}", "--", spec_rel)
    if diff.returncode != 0:
        raise SystemExit(f"git diff failed: {diff.stderr.strip()}")
    found = []
    for name in diff.stdout.split():
        path = spec.root / name
        stem = path.stem
        if REQ_ID.fullmatch(stem):
            found.append((f"{stem} edited", [s for s in spec.all_steps if stem in s.rules]))
        elif re.fullmatch(feat_id_pattern(spec), stem):
            found += feat_changes(spec, base, head, stem, path)
            found += embedded_changes(spec, base, head, path)
        elif JOURNEY_FILE.match(stem):
            jid = JOURNEY_FILE.match(stem).group(1)
            found.append((f"{jid} edited", spec.journeys.get(jid, {}).get("steps", [])))
        elif PROCESS_FILE.match(stem):
            pid = PROCESS_FILE.match(stem).group(1)
            found.append((f"{pid} edited", spec.processes.get(pid, {}).get("steps", [])
                          + [s for s in spec.steps if s.cites == pid]))
    return found


def embedded_changes(spec: Spec, base: str, head: str, path: Path) -> list:
    snapshots = [{record.id: record for record in read_records(path, file_at(spec.root, rev, path))}
                 for rev in (base, head)]
    old, new = snapshots
    found = []
    for rid in sorted(set(old) | set(new), key=natural_key):
        before, after = old.get(rid), new.get(rid)
        if before and after and before.data == after.data and before.body == after.body:
            continue
        record = after or before
        if record.kind == "requirement":
            found.append((f"{rid} edited", [step for step in spec.all_steps if rid in step.rules]))
        elif record.kind == "process":
            found.append((f"{rid} edited", spec.processes.get(rid, {}).get("steps", []) +
                          [step for step in spec.steps if step.cites == rid]))
    return found


def feat_changes(spec, base, head, fid, path):
    path = RecordPath(path)
    old_data, old_body = split_frontmatter(file_at(spec.root, base, path))
    new_data, new_body = split_frontmatter(file_at(spec.root, head, path))
    old_rows, new_rows = task_rows(old_body), task_rows(new_body)
    found = []
    for tid in sorted(set(old_rows) | set(new_rows), key=natural_key):
        if old_rows.get(tid) != new_rows.get(tid):
            ref = f"{fid} {tid}"
            found.append((f"{ref} row edited", [s for s in spec.all_steps if ref in s.tasks or ref in s.tests]))
    outside = [line for line in old_body.splitlines() if not TASK_ROW.match(line)]
    if outside != [line for line in new_body.splitlines() if not TASK_ROW.match(line)] or \
            (old_data or {}).get("requirements") != (new_data or {}).get("requirements"):
        steps = [s for s in spec.all_steps if any(t.startswith(fid + " ") for t in s.tasks + s.tests)]
        found.append((f"{fid} text outside the task table", steps))
    return found


def render_impact(found):
    lines = ["## Spec impact", ""]
    if not found:
        return "\n".join(lines + ["No REQ, FEAT or journey file changed in this diff.", ""])
    lines += [
        "Each change below names the journey steps the reviewer re-checks and the tests that prove them.",
        "",
        "| Change | Journey steps | Tests at those steps |",
        "|---|---|---|",
    ]
    lines += [f"| {label} | {step_list(steps)} | {tests_of(steps)} |" for label, steps in found if steps]
    orphans = [label for label, steps in found if not steps]
    if orphans:
        lines += ["", "No journey cites: " + "; ".join(orphans) + " — no journey proves these changes yet."]
    return "\n".join(lines) + "\n"


def task_status(spec, ref):
    fid, tid = ref.split(" ")
    return spec.feats.get(fid, {}).get("task_status", {}).get(tid, "unknown")


def cell(text):
    return (text or "—").replace("|", "\\|").replace("\n", "<br>")


def render_checklist(spec, jid):
    j = spec.journeys[jid]
    rel = j["path"].relative_to(spec.root).as_posix()
    lines = [f"# {jid} — {j['title']}", "",
             f"Generated from `{rel}` by `spec_trace.py checklist`; steps are not hand-edited.", ""]
    if j["stage"]:
        lines += [f"Stage: {j['stage']}", ""]
    lines += ["## Preconditions", "", j["preconditions"], "", "## Steps", "",
              "| Step | At | Do and expect | Rules | Automated proof | Manual check | "
              "Evidence (date, build, version, result) |", "|---|---|---|---|---|---|---|"]
    for s in j["steps"]:
        if s.id.startswith("P"):
            continue
        lines += checklist_rows(spec, s)
    lines += ["", "## Prerequisites", "", "| Step | Needs | Task | Status |", "|---|---|---|---|"]
    for s in (s for s in j["steps"] if s.id.startswith("P")):
        lines.append("| " + " | ".join([s.id, cell(s.action), cell("<br>".join(s.tasks)),
                                        cell("<br>".join(task_status(spec, t) for t in s.tasks))]) + " |")
    return "\n".join(lines) + "\n"


def checklist_rows(spec, step):
    """A step's checklist row; a step that cites a process (KIT-092) is followed by one row per cited step, which
    carries the rules and proofs, so the smoke walks and records each step of the process."""
    def row(sid, at, s):
        rules = "<br>".join(f"{r} — {spec.reqs[r]['title']}" for r in s.rules)
        return "| " + " | ".join([sid, cell(at), cell(s.action), cell(rules), cell("<br>".join(s.tests)),
                                  cell(s.manual), ""]) + " |"
    if not step.cites:
        return [row(step.id, step.at, step)]
    rows = ["| " + " | ".join([step.id, cell(step.at), cell(step.action), "—", "—", "—", "—"]) + " |"]
    for s in step.expands:
        rows.append(row(f"{step.id} › {s.ref}", f"{step.cites} {s.at}" if s.at else step.at, s))
    return rows


def cited_process_errors(spec, journey):
    """The errors of the processes a journey's steps cite: their steps are rows of its checklist (KIT-092)."""
    errors = []
    for pid in dict.fromkeys(s.cites for s in journey["steps"] if s.cites in spec.processes):
        rel = spec.processes[pid]["path"].relative_to(spec.root).as_posix()
        errors += [e for e in spec.errors if e.startswith((f"{pid} ", f"{pid}:", rel))]
    return errors


def checklist(spec, ids, out, force):
    """One checklist per approved journey, in id order; any error of those journeys fails before writing."""
    ids = sorted(set(ids), key=natural_key)
    errors = []
    for jid in ids:
        j = spec.journeys.get(jid)
        if j is None:
            errors.append(f"{jid}: unknown journey")
            continue
        if j["status"] != "approved":
            errors.append(f"{jid}: status is {j['status']!r}, only approved journeys have a checklist")
        rel = j["path"].relative_to(spec.root).as_posix()
        errors += [e for e in spec.errors if e.startswith((f"{jid} ", f"{jid}:", rel))]
        errors += cited_process_errors(spec, j)
    if not errors and out and Path(out).exists() and not force:
        errors.append(f"{out} exists; pass --force to overwrite it")
    if errors:
        return report(errors, "")
    text = "\n".join(render_checklist(spec, jid) for jid in ids)
    if out:
        Path(out).write_text(text, encoding="utf-8")
    else:
        print(text, end="")
    return 0


# --------------------------------------------------------------------------- sync-status (KIT-073)


def origin_repo(root: Path):
    shown = git(root, "remote", "get-url", "origin")
    m = REMOTE.search(shown.stdout.strip()) if shown.returncode == 0 else None
    return m.group(1) if m else None


def github_settings(spec_dir: Path, repo: str | None = None) -> dict:
    """`sdd.github` resolved: the backlog repository (`repo`, else the origin remote), the PR repositories, earlier
    names and labels."""
    params, _ = load_params(Path(spec_dir).resolve())
    settings = dict(params.get("github") or {})
    settings["repo"] = repo or settings.get("repo") or origin_repo(repo_root(Path(spec_dir).resolve()))
    for key, default in (("pr_repos", []), ("aliases", []), ("blocked_labels", ["blocked"]),
                         ("progress_labels", ["status:in-progress"])):
        settings[key] = list(settings.get(key) or default)
    return settings


def run_gh(*args):
    """One `gh api` REST call (GraphQL and `--paginate` fail through some proxies)."""
    return subprocess.run(["gh", "api", *args], capture_output=True, text=True)


class SyncError(RuntimeError):
    """sync-status cannot run: a `gh` call failed or no backlog repository is known. main() exits 2 (#267)."""


def gh_json(query, gh=run_gh):
    res = gh(query)
    if res.returncode != 0:
        raise SyncError(f"gh api {query} failed: {res.stderr.strip()}")
    try:
        return json.loads(res.stdout)
    except ValueError as error:
        raise SyncError(f"gh api {query} returned no JSON: {error}")


def gh_paged(query, gh=run_gh):
    """All pages of a REST list, `&page=N` by hand until an empty page."""
    sep = "&" if "?" in query else "?"
    out, page = [], 1
    while True:
        chunk = gh_json(f"{query}{sep}per_page=100&page={page}", gh)
        if not chunk:
            return out
        out += chunk
        page += 1


def bundle_members(issue: dict) -> list:
    """The primary row and the members a ` — bundled with ` title suffix records, in that order: `FEAT-nnn Tn #N`
    members, or bare `#N` numbers for a bundle with no rows."""
    title = issue.get("title") or ""
    own = re.match(r"^\[(FEAT-\d{3,}) (T\d+)\]", title)
    _, sep, suffix = title.partition(" — bundled with ")
    if not sep:
        return []
    if re.fullmatch(r"#\d+(?:, #\d+)*", suffix):
        head = (own[1], own[2], int(issue["number"])) if own else (None, None, int(issue["number"]))
        refs = [head] + [(None, None, int(n)) for n in re.findall(r"#(\d+)", suffix)]
        return refs if len({n for _, _, n in refs}) == len(refs) else []
    if not own or not re.fullmatch(r"FEAT-\d{3,} T\d+ #\d+(?:, FEAT-\d{3,} T\d+ #\d+)*", suffix):
        return []
    members = re.findall(r"\b(FEAT-\d{3,}) (T\d+) #(\d+)\b", suffix)
    refs = [(own[1], own[2], int(issue["number"]))] + [(f, tid, int(n)) for f, tid, n in members]
    return refs if len({n for _, _, n in refs}) == len(refs) else []


def issue_sections(body):
    out, current = {}, None
    for line in (body or "").splitlines():
        m = re.match(r"^##\s+(.+?)\s*$", line)
        if m:
            current = m.group(1)
            out[current] = []
        elif current is not None:
            out[current].append(line)
    return {k: "\n".join(v).strip() for k, v in out.items()}


def bundle_redirects(issues: list) -> dict:
    """A member closed as not planned follows its bundle when its title names the member row and its `## Repository`
    section equals the bundle's; never an unrelated closed issue."""
    by_number = {i["number"]: i for i in issues}
    out = {}
    for primary in issues:
        for feat, tid, n in bundle_members(primary)[1:]:
            member = by_number.get(n, {})
            reason = member.get("stateReason", member.get("state_reason", "")) or ""
            named = feat is None or (member.get("title") or "").startswith(f"[{feat} {tid}]")
            if (member.get("state", "").lower() == "closed" and reason.lower() == "not_planned" and named
                    and issue_sections(member.get("body")).get("Repository") ==
                    issue_sections(primary.get("body")).get("Repository")):
                out[n] = primary
    return out


def task_issues(repo, gh=run_gh):
    """(`{'FEAT-NNN Tn': [record, ...]}` by issue title, `{number: record}` for every issue), each record
    {number, state, reason, labels[, bundle]}: a fix round may keep the title, so a row can have several issues; a
    row's Item cell reads the second map."""
    found, by_number = {}, {}
    items = [i for i in gh_paged(f"repos/{repo}/issues?state=all", gh) if "pull_request" not in i]
    redirects = bundle_redirects(items)
    for item in items:
        primary = redirects.get(item["number"])
        effective = primary or item
        record = {"number": item["number"], "state": effective["state"],
                  "reason": (effective.get("state_reason") or effective.get("stateReason") or "").lower(),
                  "labels": [lb["name"] for lb in effective.get("labels") or []]}
        if primary:
            record["bundle"] = primary["number"]
        by_number[item["number"]] = record
        m = ISSUE_TITLE.match(item.get("title") or "")
        if m:
            for tid in m.group(2).split("+"):
                found.setdefault(f"{m.group(1)} {tid}", []).append(record)
    return found, by_number


def repo_key(name):
    """GitHub repository names are case-insensitive, so two spellings of one repository share this key. Only
    comparisons and dictionary keys use it: the spec's own text is never rewritten (KIT-112 follow-up, #413)."""
    return name.lower()


def known_repos(settings):
    """`{repo_key: spelling}` of the repositories the profile names, the backlog first: a cell that names one of them
    in another case is read under the profile's spelling."""
    known = {}
    for name in [settings["repo"], *settings["pr_repos"]]:
        if name:
            known.setdefault(repo_key(name), name)
    return known


def item_issue(cell, settings):
    """`(repository, number)` of the issue a row's Item cell names, else None (`—`, a TASK file): a bare `#N` is read
    in the backlog repository (`sdd.github.repo`), `OWNER/NAME#N` in that repository, and an earlier name of the
    backlog (`sdd.github.aliases`) in the backlog (KIT-112). Names compare without case: a repository the profile
    names comes back in the profile's spelling, any other as the cell writes it."""
    m = re.fullmatch(r"([\w.-]+/[\w.-]+)?#(\d+)", (cell or "").strip())
    if not m:
        return None
    named = m.group(1)
    if not named or repo_key(named) in {repo_key(a) for a in settings["aliases"]}:
        return settings["repo"], int(m.group(2))
    return known_repos(settings).get(repo_key(named), named), int(m.group(2))


def merge_issues(group):
    """One view of a row's issues: any open issue means open, and only open issues lend their labels (a closed
    issue's stale `blocked` says nothing about the open one); closed as not planned only when every one is."""
    closed = [i for i in group if i["state"] != "open"]
    return {"number": group[0]["number"], "labels": sorted({lb for i in group if i["state"] == "open"
                                                            for lb in i["labels"]}),
            "state": "open" if len(closed) < len(group) else "closed",
            "reason": "not_planned" if closed and all(i["reason"] == "not_planned" for i in closed) else ""}


def closing_prs(settings, gh=run_gh, by_issue=False):
    """The PRs that close issues, from one paged `pulls?state=all` listing per repository (the backlog and
    `pr_repos`): `{issue number: [{ref, state, merged}]}` for the backlog repository, or with `by_issue`
    `{(repo_key(repository), number): [...]}` for every repository (KIT-112; the repository in lower case, since
    names compare without case). A PR body's `Closes OWNER/NAME#N` names that repository (an earlier name of the
    backlog names the backlog) and a bare `Closes #N` names the PR's own repository, as GitHub reads it. A repository
    whose pull requests `gh` cannot list stops the run with a `SyncError` that names it: any row may be closed by a PR
    there, so without the list a row cannot be told from one that has no PR."""
    repo = settings["repo"]
    pr_repos = list(known_repos(settings).values())  # the backlog, then each PR repository once
    aliases = {repo_key(a) for a in settings["aliases"]}
    full = re.compile(r"Closes\s+([\w.-]+/[\w.-]+)#(\d+)\b")
    short = re.compile(r"Closes\s+#(\d+)\b")

    def list_pulls(name):
        try:
            return gh_paged(f"repos/{name}/pulls?state=all", gh)
        except SyncError as error:
            if repo_key(name) == repo_key(repo):
                raise  # the backlog's own failure (a bad token, no network) reads as it always did
            raise SyncError(f"{name}: pull requests not read ({error}); a row closed by a PR there cannot be told "
                            f"from one with none, so the run stops. Give the token read access to {name}, or "
                            "remove it from sdd.github.pr_repos") from error

    with ThreadPoolExecutor(max_workers=len(pr_repos)) as pool:
        listings = list(pool.map(list_pulls, pr_repos))
    out = {}
    for pr_repo, pulls in zip(pr_repos, listings):
        for pr in pulls:
            body = pr.get("body") or ""
            keys = {(repo_key(repo if repo_key(named) in aliases else named), int(n))
                    for named, n in full.findall(body)}
            keys |= {(repo_key(pr_repo), int(n)) for n in short.findall(body)}
            for key in keys:
                out.setdefault(key, []).append({"ref": f"{pr_repo.split('/')[-1]}#{pr['number']}",
                                                "state": pr.get("state"), "merged": pr.get("merged_at") is not None})
    if by_issue:
        return out
    return {number: prs for (name, number), prs in out.items() if name == repo_key(repo)}


def derive_task_status(current, issue, prs, settings):
    """(new status, refs or reasons, warn?): the GitHub state of one row; the first match wins."""
    if current in ROW_FROZEN:
        return current, [], False
    if issue is None:
        return current, ["no issue"], False
    merged = sorted({p["ref"] for p in prs if p["merged"]}, key=natural_key)
    if merged:
        return "done", merged, False
    if issue["state"] == "closed":  # before any label: a closed issue may keep a stale blocked or progress label
        if issue["reason"] == "not_planned" and current == "done":  # a recorded delivery outranks a stray issue
            return current, ["closed as not planned, but the row is done"], True
        if issue["reason"] == "not_planned":
            return "cancelled", ["closed as not planned"], False
        return current, ["closed without a merged PR"], True
    labels = set(issue["labels"])
    blocked = labels & set(settings["blocked_labels"])
    if blocked:
        return "blocked", [f"label:{lb}" for lb in sorted(blocked)], False
    open_prs = sorted({p["ref"] for p in prs if p["state"] == "open"}, key=natural_key)
    progress = labels & set(settings["progress_labels"])
    if open_prs or progress:
        return "doing", open_prs or [f"label:{lb}" for lb in sorted(progress)], False
    return "todo", [], False


def derive_github_row(cell, issue, prs, settings):
    """(state, refs or reasons, warn?) of one row under `sdd.row_status: github` (KIT-121). The cell decides only for
    a cancelled or superseded row (an owner decision) and for a row with no issue (`—` there reads as todo). With an
    issue: a merged closing PR or a closed issue is done, a not-planned close cancelled, a blocked label blocked, an
    open PR or a progress label doing, else todo."""
    if cell in ROW_FROZEN:
        return cell, [], False
    if issue is None:
        return ("todo" if cell in (TRACKED, "-", "–", "") else cell), ["no issue"], cell == TRACKED
    new, via, _ = derive_task_status("todo", issue, prs, settings)
    if issue["state"] == "closed" and issue["reason"] != "not_planned":
        return "done", via or [f"#{issue['number']} closed"], False
    return new, via, False


def row_repositories(spec, settings):
    """The repositories, other than the backlog, that the Item cells of the rows `sync_status` reads name, sorted."""
    named = {}
    for feat in spec.feats.values():
        if feat.get("issue"):
            continue
        for tid in feat["task_status"]:
            ref = item_issue(feat.get("task_item", {}).get(tid), settings)
            if ref and repo_key(ref[0]) != repo_key(settings["repo"]):
                named.setdefault(repo_key(ref[0]), ref[0])  # one repository once, whatever the case of each cell
    return sorted(named.values())


UNREAD_ROWS_SHOWN = 5


def unread_warning(name, error, rows):
    """The WARN for a repository whose issues `gh` could not list: the repository, the reason, the rows (with the
    issue each cites) that therefore keep their status, and what to change."""
    shown = ", ".join(f"{key} ({cited})" for key, cited in rows[:UNREAD_ROWS_SHOWN])
    if len(rows) > UNREAD_ROWS_SHOWN:
        shown += f", and {len(rows) - UNREAD_ROWS_SHOWN} more"
    effect = "1 row keeps its current status and is" if len(rows) == 1 else f"{len(rows)} rows keep their current status and are"
    return (f"WARN {name}: issues not read ({error}); {effect} not synced: {shown}. Give the token read access to "
            f"{name}, or correct those Item cells.")


def sync_status(spec, settings, write, today, gh=run_gh):
    """Each row's Status and each FEAT's status from GitHub; with `write`, written to the files. A row's Item cell is
    read in its own repository (KIT-112): the backlog's issues are listed once, and so is each other repository the
    rows name, whatever the case of its name. A repository whose issues cannot be listed is reported with a WARN and
    the rows that cite it keep their status: they neither fall back to the title (a backlog issue titled like the row
    could move it to a wrong state) nor stop the run, since only those rows are in doubt. The backlog, or a PR
    repository whose pulls cannot be listed (`closing_prs`), stops the run: any row may depend on them. Under
    `sdd.row_status: github` (KIT-121) the row states are read, never written: only FEAT status moves."""
    lines, changed, closing = derive_rows(spec, settings, gh)
    pr_feat_status(spec, settings, closing, lines, today, gh)  # KIT-100: a feat-only FEAT follows its PR
    if not write:
        print("\n".join(lines) or "sync-status: everything already derived")
        return 0
    written = apply_sync(spec, changed, today)
    print("\n".join(lines))
    print(f"sync-status: wrote {written} file(s)")
    return 0


def derive_rows(spec, settings, gh=run_gh):
    """(lines, changed rows by FEAT, closing PRs): each row's state from GitHub, set in `task_status`, and each FEAT's
    derived status in `sync_status`. Under `sdd.row_status: github` (KIT-121) a row's new state is not a change to
    write, and only the FEAT moves are listed."""
    tracked = github_rows(spec)
    repo = settings["repo"]
    if not repo:
        raise SyncError("no backlog repository: set sdd.github.repo, pass --backlog or add an origin remote on GitHub")
    others = row_repositories(spec, settings)
    lines, listed = [], {}

    def list_issues(name):
        try:
            return task_issues(name, gh)
        except SyncError as error:
            if name == repo:
                raise
            return error

    with ThreadPoolExecutor(max_workers=1 + len(others)) as pool:
        jobs = {repo_key(name): pool.submit(list_issues, name) for name in [repo, *others]}
        closing = closing_prs(settings, gh, by_issue=True)
        for key, job in jobs.items():
            listed[key] = job.result()
    issues, by_number = listed[repo_key(repo)]
    unread = {}  # repo_key -> [(row key, cited issue)] of the rows left alone
    changed = {}
    for fid in sorted(spec.feats, key=natural_key):
        feat = spec.feats[fid]
        # One shared issue cannot prove the state of any individual task.
        synced_rows = {} if feat.get("issue") else feat["task_status"]
        for tid in sorted(synced_rows, key=natural_key):
            key = f"{fid} {tid}"
            ref = item_issue(feat.get("task_item", {}).get(tid), settings)
            there = listed.get(repo_key(ref[0])) if ref else None
            if isinstance(there, SyncError):
                unread.setdefault(repo_key(ref[0]), []).append((key, f"{ref[0]}#{ref[1]}"))
                continue
            if there is not None and ref[1] in there[1]:
                group, in_repo = [there[1][ref[1]]], ref[0]
            else:
                group, in_repo = issues.get(key, []), repo
            if len(group) > 1:
                lines.append(f"WARN {key}: task issues " + ", ".join(f"#{i['number']}" for i in group)
                             + " — evidence merged")
            issue = merge_issues(group) if group else None
            prs = [p for i in group for n in {i["number"], i.get("bundle", i["number"])}
                   for p in closing.get((repo_key(in_repo), n), [])]
            current = feat["task_status"][tid]
            if tracked:
                new, via, warn = derive_github_row(current, issue, prs, settings)
                if warn:
                    lines.append(f"WARN {key}: its Status cell is {TRACKED} but no issue was found")
                feat["task_status"][tid] = new
                continue
            new, via, warn = derive_task_status(current, issue, prs, settings)
            if warn:
                lines.append(f"WARN {key}: {in_repo.split('/')[-1]}#{issue['number']} {via[0]}")
            elif via == ["no issue"]:
                lines.append(f"{key}: {current} (no issue)")
            if new != current:
                feat["task_status"][tid] = new
                changed.setdefault(fid, []).append((tid, current, new, via))
                lines.append(f"{key}: {current} -> {new}" + (f" ({', '.join(via)})" if via else ""))
        new_status = derived_status(feat)
        if new_status != feat["status"]:
            lines.append(f"{fid}: {feat['status']} -> {new_status}")
            feat["sync_status"] = new_status
    lines[:0] = [unread_warning(next(n for n in others if repo_key(n) == key), listed[key], rows)
                 for key, rows in sorted(unread.items())]
    return lines, changed, closing


def clear_row_status(spec, settings, write, gh=run_gh):
    """KIT-121, once when a project moves to `sdd.row_status: github`: `—` in the Status cell of every row that has an
    issue (its Item cell names one, or a backlog issue carries its `[FEAT-NNN Tn]` title), unless the cell says
    cancelled or superseded, an owner decision GitHub does not hold. A FEAT with a canonical `issue` keeps its cells:
    one shared issue proves no row. Rows with no issue keep their word. Returns the exit code."""
    issues, by_number = task_issues(settings["repo"], gh)
    total, files = 0, 0
    for fid in sorted(spec.feats, key=natural_key):
        feat = spec.feats[fid]
        if feat.get("issue"):
            continue
        text = feat["path"].read_text(encoding="utf-8")
        header = task_header(split_frontmatter(text)[1])
        if not header or "Status" not in header:
            continue
        column, cleared = header.index("Status"), []
        for tid, line in feat["tasks"].items():
            state = feat["task_status"].get(tid)
            if state in ROW_FROZEN or state in (TRACKED, None):
                continue
            ref = item_issue(feat.get("task_item", {}).get(tid), settings)
            known = (ref and repo_key(ref[0]) == repo_key(settings["repo"]) and ref[1] in by_number) \
                or f"{fid} {tid}" in issues
            if not known or len(row_cells(line)) != len(header):
                continue
            pieces = row_parts(line)
            pieces[column + 1] = f" {TRACKED} "
            text = text.replace(line, "|".join(pieces), 1)
            cleared.append(tid)
        if cleared:
            total += len(cleared)
            files += 1
            if write:
                feat["path"].write_text(text, encoding="utf-8")
    verb = "cleared" if write else "would clear"
    print(f"clear-row-status: {verb} {total} Status cell(s) in {files} FEAT file(s)")
    return 0


# FEAT-only flow (KIT-100): the FEAT is its own item, and its status follows its PR.
FEAT_ONLY = "feat-only"
ITEM_FIELD = re.compile(r"^(?:([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+))?#([0-9]+)$")  # check_spec.py ITEM_REF, ASCII only
PR_OPENS = ("proposed", "clarified", "planned")  # an open PR moves these to in-progress
PR_DELIVERS = PR_OPENS + ("in-progress",)  # a merged PR moves these to delivered; any other status stays


def feat_glob(spec):
    """The FEAT file pattern: `<sdd.id_prefix.feature>-*.md`, `FEAT-*.md` by default."""
    prefix = (spec.params.get("id_prefix") or {}).get("feature")
    return f"{prefix if isinstance(prefix, str) and prefix else 'FEAT'}-*.md"


def feat_id_pattern(spec: Spec) -> str:
    """The FEAT id pattern, using the same configured prefix and default as feat_glob."""
    prefix = (spec.params.get("id_prefix") or {}).get("feature")
    prefix = prefix if isinstance(prefix, str) and prefix else "FEAT"
    return rf"{re.escape(prefix)}-\d{{3,}}"


def feat_prs(data, settings, closing, gh):
    """(PRs as [{ref, state, merged}], warning): the PR the FEAT's `pr` field names, else those whose body closes its
    `issue`; ([], None) when it names neither. A field that is not `#N` or `OWNER/NAME#N` in ASCII digits, or a ref
    outside the backlog, its earlier names and PR repositories, gives ([], why) and never reaches `gh`."""
    allowed = {repo_key(r) for r in (settings["repo"], *settings["aliases"], *settings["pr_repos"])}
    for field in ("pr", "issue"):
        text = str(data.get(field) or "").strip()
        if not text:
            continue
        item = ITEM_FIELD.match(text)
        if item is None:
            return [], f"{field} {text!r} is not #N or OWNER/NAME#N; status not synced"
        repo = item.group(1) or settings["repo"]
        if repo_key(repo) not in (allowed if field == "pr" else {repo_key(r) for r in
                                                                  (settings["repo"], *settings["aliases"])}):
            return [], f"{repo.split('/')[-1]}#{item.group(2)} is outside the backlog repositories; status not synced"
        repo = known_repos(settings).get(repo_key(repo), repo)  # the profile's spelling, whatever the field wrote
        if field == "issue":
            return closing.get((repo_key(settings["repo"]), int(item.group(2))), []), None
        found = gh_json(f"repos/{repo}/pulls/{item.group(2)}", gh)
        return [{"ref": f"{repo.split('/')[-1]}#{item.group(2)}", "state": found.get("state"),
                 "merged": found.get("merged_at") is not None}], None
    return None, None


def pr_feat_status(spec, settings, closing, lines, today, gh=run_gh):
    """Under sdd.flow: feat-only, each open FEAT's status from its PR: a merged PR delivers it, an open one makes it
    in-progress; the move and its History line wait in the FEAT record for apply_sync."""
    if spec.params.get("flow") != FEAT_ONLY:
        return
    for fid in sorted(spec.feats, key=natural_key):
        feat = spec.feats[fid]
        if feat["status"] not in PR_DELIVERS or feat["task_status"]:
            continue
        prs, why = feat_prs(split_frontmatter(feat["path"].read_text(encoding="utf-8"))[0] or {}, settings, closing, gh)
        if why:
            lines.append(f"WARN {fid}: {why}")
            continue
        if prs is None:
            lines.append(f"{fid}: {feat['status']} (no PR)")
            continue
        merged = sorted((p["ref"] for p in prs if p["merged"]), key=natural_key)
        opened = sorted((p["ref"] for p in prs if p["state"] == "open"), key=natural_key)
        if merged:
            new, via = "delivered", f"{merged[0]} merged"
        elif opened and feat["status"] in PR_OPENS:
            new, via = "in-progress", f"{opened[0]} open"
        else:
            lines += [f"WARN {fid}: {p['ref']} closed without a merge" for p in prs if p["state"] != "open"]
            continue
        lines.append(f"{fid}: {feat['status']} -> {new} ({via})")
        feat["sync_status"], feat["sync_history"] = new, f"- {today} pr: {new} ({via})"

def task_header(body):
    """The cells of the task-table header (the `| ID |` table with a `Status` column), or None."""
    for line in body.splitlines():
        if line.startswith("| ID |"):
            header = row_cells(line)
            if "Status" in header:
                return header
    return None


def rewrite_frontmatter(text, status, today):
    """Set `status` (unless None) and `updated` in the raw frontmatter, never a YAML round trip. One rule for every FEAT
    `sync-status --write` writes: `updated` is set to `today` whatever it held (an older date or `today` already; with no
    line it is added after `status` when `status` is set). A FEAT created the same day therefore shows no `updated` diff, as
    KIT-107 to KIT-113 showed none in #411 against KIT-102 to KIT-106 (#413)."""
    head, sep, rest = text.partition("\n---\n")
    if status:
        head = re.sub(r"(?m)^status:.*$", f"status: {status}", head, count=1)
    if re.search(r"(?m)^updated:", head):
        head = re.sub(r"(?m)^updated:.*$", f'updated: "{today}"', head, count=1)
    elif status:
        head = re.sub(r"(?m)^(status:.*)$", rf'\1\nupdated: "{today}"', head, count=1)
    return head + sep + rest


def apply_sync(spec, changed, today):
    """Write the derived status into the FEAT files, traceability.md and spec.md; return the file count."""
    written = 0
    fids = set(changed) | {f for f, ft in spec.feats.items() if "sync_status" in ft}
    for fid in sorted(fids, key=natural_key):
        feat = spec.feats[fid]
        text = feat["path"].read_text(encoding="utf-8")
        header = task_header(split_frontmatter(text)[1])
        for tid, old, new, via in changed.get(fid, []):
            line = feat["tasks"][tid]
            if len(row_cells(line)) != len(header):
                raise SystemExit(f"{fid} {tid}: row has not the header's cell count; refusing to write")
            pieces = row_parts(line)
            pieces[header.index("Status") + 1] = f" {new} "
            text = text.replace(line, "|".join(pieces), 1)
        new_status = feat.get("sync_status")
        if new_status and new_status != feat["status"]:
            feat["status"] = new_status
        feat["path"].write_text(rewrite_frontmatter(text, new_status, today), encoding="utf-8")
        set_block_status(feat, new_status)
        if fid in changed:
            detail = "; ".join(f"{tid} {old} -> {new}" + (f" via {', '.join(via)}" if via else "")
                               for tid, old, new, via in changed[fid])
            append_history(feat["path"], f"- {today} sync: status derived from GitHub ({detail}).")
        if feat.get("sync_history"):
            append_history(feat["path"], feat["sync_history"])
        written += 1
    matrix = spec.spec_dir / MATRIX
    if not matrix_artifact(spec) and (spec.journeys or spec.processes or matrix.exists()):
        # Load-time copies such as enabler_links are stale after the writes.
        rendered = render_matrix(load(spec.spec_dir))
        if not matrix.exists() or matrix.read_text(encoding="utf-8") != rendered:
            matrix.write_text(rendered, encoding="utf-8")
            written += 1
    return written + (1 if sync_index(spec, today) else 0)


def id_ranges(ids):
    """['FEAT-005', 'FEAT-006', 'FEAT-007', 'FEAT-009'] -> ['FEAT-005–FEAT-007', 'FEAT-009']: a run of three or more
    consecutive numbers collapses to a range."""
    out, run = [], []

    def flush():
        out.extend([f"{run[0]}–{run[-1]}"] if len(run) > 2 else run)

    for fid in sorted(ids, key=natural_key):
        number = int(re.sub(r"\D", "", fid) or 0)
        if run and number != int(re.sub(r"\D", "", run[-1]) or 0) + 1:
            flush()
            run = []
        run.append(fid)
    if run:
        flush()
    return out


def counts_line(spec):
    """`N FEATs: n `status`, …` in lifecycle order, zero counts left out, the proposed and cancelled FEATs named."""
    by_status = {}
    for fid in sorted(spec.feats, key=natural_key):
        by_status.setdefault(str(spec.feats[fid]["status"]), []).append(fid)
    order = list(FEAT_STATUSES) + sorted(s for s in by_status if s not in FEAT_STATUSES)
    parts = [f"{len(by_status[s])} `{s}`" + (f" ({', '.join(id_ranges(by_status[s]))})" if s in COUNTS_LISTED else "")
             for s in order if s in by_status]
    total = len(spec.feats)
    return f"{total} FEAT{'' if total == 1 else 's'}" + (": " + ", ".join(parts) if parts else "") + "."


def sync_index(spec, today):
    """spec.md: the Status cell of each FEAT row (a table row linking features/FEAT-nnn under a header with a Status
    column), the sync-status block (the in-progress FEATs with their done rows) and the sync-counts block (the FEAT
    counts per status, `counts_line`); a block is written only where its markers are."""
    path = spec.spec_dir / "spec.md"
    if not path.exists():
        return False
    original = path.read_text(encoding="utf-8")
    lines, column = original.split("\n"), None
    for i, line in enumerate(lines):
        if not line.startswith("|"):
            column = None
            continue
        cells = row_cells(line)
        if "Status" in cells and column is None:
            column = cells.index("Status")
            continue
        m = re.match(rf"^\[({feat_id_pattern(spec)})\]\(features/", cells[0]) if cells else None
        if column is None or not m or m.group(1) not in spec.feats or len(cells) <= column:
            continue
        status = spec.feats[m.group(1)]["status"]
        if cells[column] != status:
            pieces = row_parts(line)
            pieces[column + 1] = f" {status} "
            lines[i] = "|".join(pieces)
    text = "\n".join(lines)
    if SYNC_BEGIN in text and SYNC_END in text:
        listing = []
        for fid in sorted(spec.feats, key=natural_key):
            feat = spec.feats[fid]
            if feat["status"] == "in-progress" and github_rows(spec):
                listing.append(f"- {fid} {feat['title']}")  # KIT-121: row counts would move with every merge
            elif feat["status"] == "in-progress":
                done = sum(1 for s in feat["task_status"].values() if s == "done")
                listing.append(f"- {fid} {feat['title']} ({done}/{len(feat['task_status'])} done)")
        block = SYNC_BEGIN + "\n" + ("\n".join(listing) or "- none") + "\n" + SYNC_END
        text = re.sub(re.escape(SYNC_BEGIN) + ".*?" + re.escape(SYNC_END), lambda _: block, text, count=1,
                      flags=re.DOTALL)
    if COUNTS_BEGIN in text and COUNTS_END in text:
        block = COUNTS_BEGIN + "\n" + counts_line(spec) + "\n" + COUNTS_END
        text = re.sub(re.escape(COUNTS_BEGIN) + ".*?" + re.escape(COUNTS_END), lambda _: block, text, count=1,
                      flags=re.DOTALL)
    if text == original:
        return False
    path.write_text(rewrite_frontmatter(text, None, today), encoding="utf-8")
    return True


def report(errors, ok_message):
    for error in errors:
        print(f"FAIL: {error}", file=sys.stderr)
    if errors:
        return 1
    print(ok_message)
    return 0


DEFAULT_SPEC = Path("docs/spec")
SPEC_HELP = "the spec directory (default: docs/spec under the working directory)"


def main(argv=None):
    """The command line; a spec file no command can read is one `FAIL:` line and exit 1, like report (#356)."""
    try:
        return run_command(argv)
    except SpecFileError as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1


def run_command(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--repo", action="append", default=[], metavar="NAME",
                        help="extra clone name a `Proven by` test path may be rooted at "
                             "(repeatable; for clones CI does not check out)")
    parser.add_argument("--date", default=None, help="date for History and `updated` (default: today)")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("check", "generate"):
        sub.add_parser(name).add_argument("spec", type=Path, nargs="?", help=SPEC_HELP)
    status = sub.add_parser("status")
    status.add_argument("spec", type=Path, nargs="?", help=SPEC_HELP)
    status.add_argument("--write", action="store_true")
    impact = sub.add_parser("impact")
    impact.add_argument("spec", type=Path, nargs="?", help=SPEC_HELP)
    impact.add_argument("base")
    impact.add_argument("head")
    done = sub.add_parser("mark-done")
    done.add_argument("spec", type=Path, nargs="?", help=SPEC_HELP)
    done.add_argument("feat")
    done.add_argument("task")
    done.add_argument("--pr", help="merged task PR as <repo>#<n>")
    closing = sub.add_parser("validate")
    closing.add_argument("spec", type=Path, nargs="?", help=SPEC_HELP)
    closing.add_argument("feat")
    closing.add_argument("--at", required=True, help="the main commit sdd-review ran the closure on")
    closing.add_argument("--check", action="store_true", help="report the gaps only; write nothing")
    release = sub.add_parser("deliver")
    release.add_argument("spec", type=Path, nargs="?", help=SPEC_HELP)
    release.add_argument("feat")
    release.add_argument("--in", dest="version", required=True, help="the release that delivered it")
    linting = sub.add_parser("lint")
    linting.add_argument("spec", type=Path, nargs="?", help=SPEC_HELP)
    linting.add_argument("feat", nargs="?", help="the FEAT to lint (default: every validated or delivered one)")
    clear = sub.add_parser("clear-row-status", help="`—` in the Status cell of each row with an issue (KIT-121)")
    clear.add_argument("spec", type=Path, nargs="?", help=SPEC_HELP)
    clear.add_argument("--write", action="store_true")
    clear.add_argument("--backlog", metavar="OWNER/NAME", help="the backlog repository (default: sdd.github.repo, "
                                                                "else the origin remote)")
    sync = sub.add_parser("sync-status", help="row and FEAT status from GitHub (sdd.tracker: github)")
    sync.add_argument("spec", type=Path, nargs="?", help=SPEC_HELP)
    sync.add_argument("--write", action="store_true")
    sync.add_argument("--backlog", metavar="OWNER/NAME", help="the backlog repository (default: sdd.github.repo, "
                                                               "else the origin remote)")
    add_governance_parser(sub)
    enb = sub.add_parser("enablers", help="sdd-check C18 and C19 over the ENBs (KIT-095)")
    enb.add_argument("spec", type=Path, nargs="?", help=SPEC_HELP)
    enb.add_argument("--feat", metavar="FEAT-NNN", help="one FEAT's scope (default: every open FEAT)")
    enb.add_argument("--catalog", action="append", default=[], metavar="GLOB",
                     help="files the catalog must cover, rooted at the repository (repeatable; a migration folder)")
    ver = sub.add_parser("versions", help="version blocks and sdd-check C17 (KIT-096)")
    ver.add_argument("spec", type=Path, nargs="?", help=SPEC_HELP)
    ver.add_argument("--feat", metavar="FEAT-NNN", help="one FEAT (default: every FEAT with `## Versions`)")
    sub.add_parser("similar", help="duplicate findings and candidates of sdd-check C20-C24 (KIT-097)").add_argument(
        "spec", type=Path, nargs="?", help=SPEC_HELP)
    cat = sub.add_parser("catalog", help="the ENBs as Backstage catalog-info.yaml (KIT-098)")
    cat.add_argument("spec", type=Path, nargs="?", help=SPEC_HELP)
    cat.add_argument("--out", required=True, help="the catalog-info.yaml to write (never inside the kit)")
    cat.add_argument("--force", action="store_true", help="overwrite --out when it exists")
    mmd = sub.add_parser("diagram", help="a Mermaid flowchart of one process's steps, to stdout (KIT-098)")
    mmd.add_argument("spec", type=Path, nargs="?", help=SPEC_HELP)
    mmd.add_argument("process", nargs="?", metavar="PROC-NNN")
    chk = sub.add_parser("checklist", help="owner checklist of approved journeys, to stdout")
    chk.add_argument("spec", type=Path, nargs="?", help=SPEC_HELP)
    chk.add_argument("journeys", nargs="*", metavar="J-NN")
    chk.add_argument("--out", help="write the checklist to FILE instead of stdout")
    chk.add_argument("--force", action="store_true", help="overwrite --out when it exists")
    args = parser.parse_args(argv)
    today = args.date or datetime.date.today().isoformat()
    if args.spec is not None and re.fullmatch(r"J-\d{2,}", str(args.spec)) and args.command == "checklist":
        args.journeys, args.spec = [str(args.spec), *args.journeys], None
    if args.spec is not None and re.fullmatch(r"[A-Z][A-Z0-9]*-\d{3,}", str(args.spec)) and args.command == "lint":
        args.feat, args.spec = str(args.spec), None
    if args.spec is not None and PROCESS_ID.match(str(args.spec)) and args.command == "diagram":
        args.process, args.spec = str(args.spec), None
    spec_dir = args.spec or DEFAULT_SPEC
    if not spec_dir.is_dir():
        return report([f"spec dir does not exist: {spec_dir}"], "")

    spec = load(spec_dir, args.repo)
    if spec.record_errors:
        return report(spec.record_errors, "")
    matrix = spec.spec_dir / MATRIX
    summary = f"spec-trace: OK ({len(spec.journeys)} journeys, {len(spec.steps)} steps, {len(spec.reqs)} REQs)"
    if spec.processes:
        summary = (f"spec-trace: OK ({len(spec.journeys)} journeys, {len(spec.processes)} processes, "
                   f"{len(spec.all_steps)} steps, {len(spec.reqs)} REQs)")
    if args.command == "generate":
        matrix.write_text(render_matrix(spec), encoding="utf-8")
        return report(spec.errors + symmetry_errors(spec), f"wrote {matrix}; " + summary)
    if args.command == "mark-done":
        if args.pr and not PR_REF.match(args.pr):
            raise SystemExit(f"--pr {args.pr!r} is not <repo>#<n>")
        print(mark_done(spec, args.feat, args.task, args.pr, today))
        return 0
    if args.command == "status" and github_rows(spec):
        if args.write:
            print("FAIL: sdd.row_status is github (KIT-121): row states live on GitHub; run sync-status --write to "
                  "move FEAT status", file=sys.stderr)
            return 2
        print(f"spec-trace status: OK ({len(spec.feats)} FEATs; rows read on GitHub, sdd.row_status: github)")
        return 0
    if args.command == "clear-row-status":
        if not github_rows(spec):
            print("FAIL: clear-row-status needs sdd.row_status: github (KIT-121)", file=sys.stderr)
            return 2
        try:
            return clear_row_status(spec, github_settings(spec.spec_dir, args.backlog), args.write)
        except SyncError as error:
            print(f"FAIL: clear-row-status: {error}", file=sys.stderr)
            return 2
    if github_rows(spec) and args.command in ("validate", "lint", "checklist"):
        try:  # KIT-121: these read row states, which live on GitHub
            derive_rows(spec, github_settings(spec.spec_dir))
        except SyncError as error:
            print(f"FAIL: {args.command}: row states not read from GitHub: {error}", file=sys.stderr)
            return 2
    if args.command == "status":
        if args.write:
            changed = rewrite_status(spec, today)
            print("\n".join(changed) or "spec-trace status: nothing to rewrite")
            return 0
        return report(status_errors(spec), f"spec-trace status: OK ({len(spec.feats)} FEATs)")
    if args.command == "sync-status":
        if spec.param_errors:
            print(f"FAIL: {PARAMS_REFUSED}: " + "; ".join(spec.param_errors), file=sys.stderr)
            return 2
        if spec.params.get("tracker", "github") != "github":
            print(f"FAIL: sync-status reads GitHub issues, and sdd.tracker is {spec.params.get('tracker')}: task "
                  "status lives in the TASK files", file=sys.stderr)
            return 2
        try:
            return sync_status(spec, github_settings(spec.spec_dir, args.backlog), args.write, today)
        except SyncError as error:
            print(f"FAIL: sync-status: {error}", file=sys.stderr)
            return 2
    if args.command == "checklist":
        if not args.journeys:
            return report(["checklist needs one or more journey ids (J-NN)"], "")
        return checklist(spec, args.journeys, args.out, args.force)
    if args.command == "validate":
        return validate(spec, args.feat, args.at, today, args.check)
    if args.command == "deliver":
        return deliver(spec, args.feat, args.version, today)
    if args.command == "lint":
        return lint(spec, args.feat)
    if args.command == "enablers":
        return enablers_command(spec, args.feat, args.catalog)
    if args.command == "versions":
        return versions_command(spec, args.feat)
    if args.command == "similar":
        return similar_command(spec)
    if args.command == "governance":
        return governance_command(spec, args.feat)
    if args.command == "catalog":
        return catalog_command(spec, args.out, args.force)
    if args.command == "diagram":
        return diagram_command(spec, args.process)
    if args.command == "impact":
        print(render_impact(changes(spec, args.base, args.head)), end="")
        return 0
    return report(check(spec), summary)


if __name__ == "__main__":
    sys.exit(main())
