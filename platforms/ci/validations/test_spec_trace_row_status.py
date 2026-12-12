"""KIT-121: `sdd.row_status: github` (a row's state lives on its issue, nothing writes it to the repository) and
`sdd.matrix: artifact` (traceability.md is generated where it is read, never committed). `gh` is mocked."""
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

LAYER = "integration"  # KIT-077 layer (platforms/tools/run_tests.py): starts processes (git, temp repos)
COVERS = ("platforms/ci/validations/spec_trace.py", "platforms/ci/validations/row_checks.py")

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import row_checks  # noqa: E402
import spec_trace as trace  # noqa: E402
from test_spec_trace_sync_status import (CLIENT, FEAT11, ISSUES, PULLS, REPO, SERVER, SPEC_MD, TODAY, canned,  # noqa: E402
                                         feat_rows, issue, pull, write)

GITHUB_MD = SPEC_MD.replace("  tracker: github\n", "  tracker: github\n  row_status: github\n  matrix: artifact\n")


class RowStatusGithubTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.spec = self.root / "docs/spec"
        self.spec_md = write(self.root, "docs/spec/spec.md", GITHUB_MD)
        (self.spec / "journeys").mkdir()  # journeys on: the matrix would be required under `matrix: repo`
        self.path1 = write(self.root, "docs/spec/features/FEAT-001.md", FEAT11.format(
            fid="FEAT-001", title="First fixture", status="planned",
            rows=feat_rows(("T1", "first", "—"), ("T2", "second", "—"), ("T3", "third", "cancelled"),
                           ("T4", "fourth", "done"), ("T5", "fifth", "todo"))))
        self.path2 = write(self.root, "docs/spec/features/FEAT-002.md", FEAT11.format(
            fid="FEAT-002", title="Second fixture", status="planned", rows=feat_rows(("T1", "only", "todo"))))

    def routes(self, issues, pulls=None):
        routes = {ISSUES: {1: issues}}
        for repo in (REPO, CLIENT, SERVER):
            listed = [dict(pr, number=n) for (r, n), pr in (pulls or {}).items() if r == repo]
            routes[PULLS.format(repo=repo)] = {1: listed}
        return canned(routes)

    def text(self, path):
        return path.read_text(encoding="utf-8")

    def run_cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = trace.run_command([*argv[:1], str(self.spec), *argv[1:]])
        return code, out.getvalue(), err.getvalue()

    def derived(self, gh):
        spec = trace.load(self.spec)
        lines, changed, _ = trace.derive_rows(spec, trace.github_settings(self.spec), gh)
        return spec, lines, changed

    def test_row_states_come_from_github_and_are_never_changes_to_write(self):
        gh = self.routes([issue(1, "[FEAT-001 T1] first", "open", ["status:in-progress"]),
                          issue(2, "[FEAT-001 T2] second", "closed", reason="completed"),
                          issue(3, "[FEAT-001 T3] third", "closed", reason="completed")],
                         {(CLIENT, 90): pull("open", False, f"Closes {REPO}#1")})
        spec, lines, changed = self.derived(gh)
        states = spec.feats["FEAT-001"]["task_status"]
        self.assertEqual(states, {"T1": "doing", "T2": "done", "T3": "cancelled", "T4": "done", "T5": "todo"})
        self.assertEqual(changed, {})
        self.assertIn("FEAT-001: planned -> in-progress", lines)

    def test_sync_status_write_moves_only_the_feat(self):
        before = self.text(self.path1)
        gh = self.routes([issue(2, "[FEAT-001 T2] second", "closed", reason="completed")])
        spec = trace.load(self.spec)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(trace.sync_status(spec, trace.github_settings(self.spec), True, TODAY, gh), 0)
        after = self.text(self.path1)
        self.assertIn("status: in-progress", after)
        table = lambda text: [line for line in text.splitlines() if line.startswith("| T")]  # noqa: E731
        self.assertEqual(table(after), table(before))
        self.assertFalse((self.spec / trace.MATRIX).exists())
        self.assertIn("- FEAT-001 First fixture\n", self.text(self.spec_md))
        self.assertNotIn("done)", self.text(self.spec_md))

    def test_a_tracked_cell_without_an_issue_warns_and_reads_todo(self):
        spec, lines, _ = self.derived(self.routes([]))
        self.assertEqual(spec.feats["FEAT-001"]["task_status"]["T1"], "todo")
        self.assertIn("WARN FEAT-001 T1: its Status cell is — but no issue was found", lines)

    def test_mark_done_and_status_write_are_refused(self):
        with self.assertRaises(SystemExit) as raised:
            trace.mark_done(trace.load(self.spec), "FEAT-002", "T1", None, TODAY)
        self.assertIn("sdd.row_status is github", str(raised.exception))
        self.assertIn("todo", self.text(self.path2))
        code, _, err = self.run_cli("status", "--write")
        self.assertEqual(code, 2)
        self.assertIn("sync-status --write", err)
        code, out, _ = self.run_cli("status")
        self.assertEqual(code, 0)
        self.assertIn("rows read on GitHub", out)

    def test_check_reads_no_matrix_under_artifact(self):
        code, _, err = self.run_cli("check")
        self.assertEqual(code, 0, err)
        self.assertNotIn("traceability.md", err)

    def test_check_still_wants_the_matrix_under_repo(self):
        write(self.root, "docs/spec/spec.md", GITHUB_MD.replace("  matrix: artifact\n", ""))
        code, _, err = self.run_cli("check")
        self.assertEqual(code, 1)
        self.assertIn("traceability.md is stale or missing", err)

    def test_clear_row_status_blanks_rows_with_an_issue_only(self):
        gh = self.routes([issue(3, "[FEAT-001 T3] third", "closed", reason="not_planned"),
                          issue(4, "[FEAT-001 T4] fourth", "closed"), issue(9, "[FEAT-002 T1] only")])
        spec = trace.load(self.spec)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            trace.clear_row_status(spec, trace.github_settings(self.spec), False, gh)
        self.assertIn("would clear 2 Status cell(s) in 2 FEAT file(s)", out.getvalue())
        self.assertIn("| fourth | `a/**` | ci green | CA-1 | — | done |", self.text(self.path1))
        with contextlib.redirect_stdout(io.StringIO()):
            trace.clear_row_status(trace.load(self.spec), trace.github_settings(self.spec), True, gh)
        states = trace.load(self.spec).feats
        self.assertEqual(states["FEAT-001"]["task_status"],
                         {"T1": "—", "T2": "—", "T3": "cancelled", "T4": "—", "T5": "todo"})
        self.assertEqual(states["FEAT-002"]["task_status"], {"T1": "—"})

    def test_clear_row_status_needs_the_github_mode(self):
        write(self.root, "docs/spec/spec.md", SPEC_MD)
        code, _, err = self.run_cli("clear-row-status")
        self.assertEqual(code, 2)
        self.assertIn("needs sdd.row_status: github", err)


class RowChecksTrackedCellTest(unittest.TestCase):
    HEADER = list(row_checks.COLUMNS)

    def row(self, status, row_status):
        cells = ["T1", "task", "`a/**`", "ci green", "CA-1", "—", status, "Low", "small", "0", "#5"]
        cfg = row_checks.Config(root=Path("."), spec_dir=Path("docs/spec"), params={"row_status": row_status})
        return row_checks.Row("FEAT-001", 1, cells, self.HEADER, cfg=cfg)

    def test_the_tracked_cell_passes_only_under_github(self):
        self.assertEqual(row_checks.rule_a(self.row("—", "github")), [])
        findings = row_checks.rule_a(self.row("—", "table"))
        self.assertEqual(len(findings), 1)
        self.assertIn("'—' must be one of todo|doing|blocked|done|cancelled", findings[0].message)

    def test_a_tracked_row_is_settled(self):
        self.assertIn(self.row("—", "github").status, row_checks.SETTLED)


if __name__ == "__main__":
    unittest.main()
