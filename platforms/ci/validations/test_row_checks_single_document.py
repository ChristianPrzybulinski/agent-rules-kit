"""Row checks preserve task and contract boundaries in canonical FEAT documents."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_row_checks import HEADER, PROFILE, ROWS, feat_text, make_repo, row_line, run
from test_row_checks_enablers import enabler, row
from test_spec_single_document import embedded

LAYER = "integration"
COVERS = ("platforms/ci/validations/row_checks.py", "platforms/ci/validations/spec_records.py")


class SingleDocumentRows(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        profile = PROFILE.replace('components: {project: ".", backend: server, frontend: client}', 'components: {}')
        self.spec = make_repo(self.root, rows=[ROWS[0]], profile=profile)
        self.feature = self.spec / "features/FEAT-900.md"

    def check(self) -> tuple:
        return run("check", "--spec", str(self.spec), "--strict", "FEAT-900")

    def write_catalogs(self, files: str, *, retired: bool = False) -> None:
        consumer = enabler("ENB-021", "Profile", ["client/features/profile/**"])
        provider = enabler("ENB-029", "Trainer", ["client/features/trainer/**"],
                           provided=[("hall_of_fame_get", "client")],
                           status="retired" if retired else "approved")
        self.feature.write_text(feat_text("FEAT-900", [row(files)]) + "\n## Catalog\n" +
                                embedded(consumer.replace("# ENB-021 — Profile", "# ENB-021"), "enabler"),
                                encoding="utf-8")
        (self.spec / "features/FEAT-901.md").write_text(feat_text("FEAT-901", []) + "\n## Catalog\n" +
                            embedded(provider.replace("# ENB-029 — Trainer", "# ENB-029"), "enabler"),
                            encoding="utf-8")

    def test_embedded_task_example_does_not_replace_parent_task_table(self) -> None:
        child = ("## Rules\n\n### REQ-F-001\n```spec-record\nrecord: requirement\nid: REQ-F-001\n```\n"
                 "#### Example\n\n```markdown\n## Tasks\n\n" + HEADER + "\n" +
                 row_line("T99", "Example only", "`missing/path`", "not a proof", "—", "todo") + "\n```\n\n")
        original = self.feature.read_text(encoding="utf-8")
        self.feature.write_text(original.replace("## Tasks", child + "## Tasks", 1), encoding="utf-8")
        code, out, err = self.check()
        self.assertEqual(code, 0, out + err)
        self.assertIn("row-checks: 1 rows, 0 fail, 0 warn", out)
        self.assertNotIn("T99", out)

    def test_embedded_catalog_requires_both_physical_feature_paths(self) -> None:
        self.write_catalogs("`client/features/profile/**`, `client/tests/profile/**`")
        code, out, err = self.check()
        self.assertEqual(code, 1, out + err)
        self.assertIn("lacks docs/spec/features/FEAT-900.md:", out)
        self.assertIn("lacks docs/spec/features/FEAT-901.md:", out)
        self.assertEqual(out.count("[n]"), 2, out)
        self.assertNotIn("#enb-", out)

    def test_actual_feature_paths_cover_embedded_catalog_edits(self) -> None:
        files = ("`client/features/profile/**`, `client/tests/profile/**`, "
                 "`docs/spec/features/FEAT-900.md`, `docs/spec/features/FEAT-901.md`")
        self.write_catalogs(files)
        code, out, err = self.check()
        self.assertEqual(code, 0, out + err)
        self.assertIn("1 rows, 0 fail, 0 warn", out)

    def test_retired_embedded_provider_does_not_require_catalog_edits(self) -> None:
        self.write_catalogs("`client/features/profile/**`, `client/tests/profile/**`", retired=True)
        code, out, err = self.check()
        self.assertEqual(code, 0, out + err)
        self.assertNotIn("[n]", out)

    def test_malformed_embedded_record_is_a_usage_error_not_a_clean_check(self) -> None:
        original = self.feature.read_text(encoding="utf-8")
        self.feature.write_text(original + "\n## Broken\n```spec-record\nrecord: enabler\n", encoding="utf-8")
        code, out, err = self.check()
        self.assertEqual(code, 2, out + err)
        self.assertIn("spec-record", err)
        self.assertNotIn("Traceback", err)
        self.assertNotIn("0 fail", out)


if __name__ == "__main__":
    unittest.main()
