"""Read-only migration audit conserves source records before deletion."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_check_spec import FEAT, REQ
from test_spec_single_document import embedded

LAYER = "integration"
COVERS = ("platforms/ci/validations/spec_migrate.py", "platforms/ci/validations/spec_records.py")
SCRIPT = Path(__file__).with_name("spec_migrate.py")


class MigrationAuditTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.spec = self.root / "spec"
        self.feature = self.spec / "features/FEAT-001.md"
        self.requirement = self.spec / "requirements/REQ-F-001.md"
        for path in (self.feature, self.requirement):
            path.parent.mkdir(parents=True, exist_ok=True)
        self.feature.write_text(FEAT.format(fid="FEAT-001", reqs="REQ-F-001") + "\n## Scope\n\nNever publish a private value.\n", encoding="utf-8")
        self.requirement.write_text(REQ.format(rid="REQ-F-001", feats="FEAT-001").replace("type: functional", "type: functional\nstatus: approved") + "\n## Statement\n\nNever reveal a private value.\n", encoding="utf-8")
        self.candidate = self.root / "candidate.md"
        self.candidate.write_text(self.feature.read_text(encoding="utf-8") + "\n## Requirements\n" + embedded(self.requirement.read_text(encoding="utf-8"), "requirement"), encoding="utf-8")
        self.original = {p: p.read_bytes() for p in (self.feature, self.requirement)}

    def run_audit(self, source: str = "requirements/REQ-F-001.md") -> subprocess.CompletedProcess:
        result = subprocess.run([sys.executable, "-B", str(SCRIPT), str(self.spec), "features/FEAT-001.md", str(self.candidate), source], capture_output=True, text=True, check=False, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
        for path, content in self.original.items():
            self.assertEqual(path.read_bytes(), content, "audit changed an original")
        return result

    def test_lossless_move_is_audited_without_writing_sources(self) -> None:
        result = self.run_audit()
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["status"], "preserved")
        self.assertEqual(report["records"][0]["target"], "features/FEAT-001.md#req-f-001")
        self.assertEqual(report["records"][0]["id"], "REQ-F-001")
        self.assertEqual(len(report["records"][0]["sha256"]), 64)

    def test_lost_rule_or_changed_status_fails(self) -> None:
        original = self.candidate.read_text(encoding="utf-8")
        for old, new in (("Never reveal a private value.", "Reveal a private value."), ("status: approved", "status: retired")):
            with self.subTest(change=new):
                self.candidate.write_text(original.replace(old, new), encoding="utf-8")
                result = self.run_audit()
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn("REQ-F-001", result.stderr)

    def test_missing_or_duplicate_record_fails(self) -> None:
        original = self.candidate.read_text(encoding="utf-8")
        for content in (self.feature.read_text(encoding="utf-8"), original + embedded(self.requirement.read_text(encoding="utf-8"), "requirement")):
            self.candidate.write_text(content, encoding="utf-8")
            result = self.run_audit()
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertIn("REQ-F-001", result.stderr)

    def test_removed_parent_content_fails(self) -> None:
        text = self.candidate.read_text(encoding="utf-8")
        self.candidate.write_text(text.replace("title:", "removed_title:", 1), encoding="utf-8")
        self.assertEqual(self.run_audit().returncode, 1)

    def test_original_parent_hidden_in_comment_does_not_mask_changed_rule(self) -> None:
        original_body = self.feature.read_text(encoding="utf-8").split("---", 2)[2]
        text = self.candidate.read_text(encoding="utf-8").replace("Never publish a private value.", "Publish a private value.", 1)
        self.candidate.write_text(text + "\n## Historical text\n\n<!--\n" + original_body + "\n-->\n", encoding="utf-8")
        result = self.run_audit()
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("FEAT-001: parent content changed", result.stderr)

    def test_source_outside_spec_is_refused(self) -> None:
        outside = self.root / "outside.md"
        outside.write_text(self.requirement.read_text(encoding="utf-8"), encoding="utf-8")
        result = self.run_audit("../outside.md")
        self.assertEqual(result.returncode, 1)
        self.assertIn("outside", result.stderr)

    def test_kind_change_fails_even_when_metadata_and_body_are_same(self) -> None:
        text = self.candidate.read_text(encoding="utf-8")
        self.candidate.write_text(text.replace("record: requirement", "record: decision"), encoding="utf-8")
        result = self.run_audit()
        self.assertEqual(result.returncode, 1)
        self.assertIn("kind", result.stderr)


if __name__ == "__main__":
    unittest.main()
