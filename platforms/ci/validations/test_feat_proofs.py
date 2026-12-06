"""FEAT proof execution distinguishes commands from evidence and incomplete selections."""
from pathlib import Path

from test_review_checks import ToolCase

LAYER = "integration"
COVERS = ("platforms/tools/review_checks.py", "platforms/ci/validations/row_checks.py",
          "platforms/ci/validations/spec_records.py", "platforms/ci/validations/proof_clauses.py")

TABLE = "| ID | Task | Files | Proof of completion | Status |\n|---|---|---|---|---|\n"


class FeatProofSelectionTest(ToolCase):
    def setUp(self) -> None:
        super().setUp()
        self.feat = Path(self.tmp.name) / "FEAT-001.md"
        self.repo.write("prove.py", 'from pathlib import Path\nPath("executed").write_text("yes")\n')

    def proofs(self, body: str, *extra: str) -> tuple[int, str]:
        self.feat.write_text(body, encoding="utf-8")
        return self.run_tool("feat-proofs", "--feat", str(self.feat), "--run", "--allow", "python3",
                             "--cwd", str(self.repo.root), *extra)

    def row(self, proof: str, state: str = "done", tid: str = "T1") -> str:
        return f"| {tid} | prove behavior | `prove.py` | {proof} | {state} |\n"

    def test_missing_empty_or_malformed_table_fails(self) -> None:
        cases = ("# FEAT-001\n", "## Tasks\n\n" + TABLE,
                 "## Tasks\n\n| ID | Task | Status |\n|---|---|---|\n| T1 | x | done |\n")
        for body in cases:
            with self.subTest(body=body):
                code, out = self.proofs(body)
                self.assertEqual(code, 1, out)
                self.assertIn("no task rows with a Proof column", out)
                self.assertNotIn("every proof", out)

    def test_unknown_selector_fails_before_any_selected_command_runs(self) -> None:
        code, out = self.proofs("## Tasks\n\n" + TABLE + self.row("`python3 prove.py`"),
                                "--rows", "T1", "T99")
        self.assertEqual(code, 1, out)
        self.assertIn("unknown task rows: T99", out)
        self.assertFalse((self.repo.root / "executed").exists())

    def test_manual_and_evidence_are_pending_without_executing_their_code_spans(self) -> None:
        for proof in ("manual: inspect `prove.py`", "manual inspection", "manual: run `python3 prove.py`",
                      "evidence: screen `shop-haircut` states `open`, `closed`",
                      "evidence: motion `walk-cycle`"):
            with self.subTest(proof=proof):
                code, out = self.proofs("## Tasks\n\n" + TABLE + self.row(proof))
                self.assertEqual(code, 3, out)
                self.assertIn("PENDING", out)
                self.assertIn("approval", out)
                self.assertIn("0 commands run", out)
                self.assertNotIn("not in allowlist", out)
                self.assertNotIn("every proof", out)
                self.assertFalse((self.repo.root / "executed").exists())

    def test_mixed_proof_runs_command_but_keeps_capture_pending(self) -> None:
        proof = "`python3 prove.py`; evidence: screen `shop-haircut` states `open`"
        code, out = self.proofs("## Tasks\n\n" + TABLE + self.row(proof))
        self.assertEqual(code, 3, out)
        self.assertEqual((self.repo.root / "executed").read_text(encoding="utf-8"), "yes")
        self.assertIn("1 commands run", out)
        self.assertIn("1 pending", out)
        self.assertNotIn("not in allowlist", out)

    def test_failed_or_disallowed_command_blocks_even_with_pending_evidence(self) -> None:
        self.repo.write("fail.py", "raise SystemExit(1)\n")
        for command, message in (("python3 fail.py", "exit 1"), ("touch executed", "not in allowlist")):
            with self.subTest(command=command):
                code, out = self.proofs("## Tasks\n\n" + TABLE + self.row(
                    f"`{command}`; evidence: screen `shop-haircut`"))
                self.assertEqual(code, 1, out)
                self.assertIn(message, out)
                self.assertFalse((self.repo.root / "executed").exists())

    def test_empty_malformed_or_unclassified_clause_fails(self) -> None:
        for proof in ("", "—", "looks good", "`python3 prove.py", "evidence: screen shop-haircut",
                      "evidence: motion `walk-cycle` states `open`"):
            with self.subTest(proof=proof):
                code, out = self.proofs("## Tasks\n\n" + TABLE + self.row(proof))
                self.assertEqual(code, 1, out)
                self.assertNotIn("every proof", out)
                self.assertFalse((self.repo.root / "executed").exists())

    def test_cancelled_rows_are_skipped_without_claiming_commands_ran(self) -> None:
        body = "## Tasks\n\n" + TABLE + self.row("`touch executed`", "cancelled")
        code, out = self.proofs(body)
        self.assertEqual(code, 0, out)
        self.assertIn("0 commands run", out)
        self.assertIn("1 skipped", out)
        self.assertNotIn("every proof", out)
        self.assertFalse((self.repo.root / "executed").exists())

    def test_commands_across_version_blocks_run_and_embedded_artifact_tables_do_not(self) -> None:
        embedded = '''## REQ-F-001

```spec-record
record: requirement
id: REQ-F-001
```

### Tasks

''' + TABLE + self.row("`touch executed`", tid="T99")
        body = (embedded + "\n## Versions\n\n### 0.1\n\n#### Tasks\n\n" + TABLE +
                self.row("`python3 prove.py`") + "\n### 0.2\n\n#### Tasks\n\n" + TABLE +
                self.row("`python3 prove.py`", tid="T2"))
        code, out = self.proofs(body)
        self.assertEqual(code, 0, out)
        self.assertIn("2 commands run", out)
        self.assertNotIn("T99", out)
        self.assertEqual((self.repo.root / "executed").read_text(encoding="utf-8"), "yes")

    def test_semicolon_inside_command_and_escaped_pipe_are_preserved(self) -> None:
        proof = '`python3 -c "import pathlib; pathlib.Path(\'executed\').write_text(\'a\\|b\')"`'
        code, out = self.proofs("## Tasks\n\n" + TABLE + self.row(proof))
        self.assertEqual(code, 0, out)
        self.assertIn("1 commands run", out)
        self.assertEqual((self.repo.root / "executed").read_text(encoding="utf-8"), "a|b")

    def test_lint_reports_no_execution(self) -> None:
        self.feat.write_text("## Tasks\n\n" + TABLE + self.row("`python3 prove.py`"), encoding="utf-8")
        code, out = self.run_tool("feat-proofs", "--feat", str(self.feat))
        self.assertEqual(code, 0, out)
        self.assertIn("1 commands linted (not run)", out)
        self.assertFalse((self.repo.root / "executed").exists())
