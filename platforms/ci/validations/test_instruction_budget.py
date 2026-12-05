"""Instruction budgets reject growth even on one line, and measure unique inputs."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

LAYER = "integration"
COVERS = ("platforms/tools/instruction_budget.py", "platforms/ci/instruction-budgets.json")
SCRIPT = Path(__file__).resolve().parents[2] / "tools/instruction_budget.py"


class InstructionBudgetTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.name = "plugins/example/skills/demo/SKILL.md"
        target = self.root / self.name
        target.parent.mkdir(parents=True)
        target.write_text("ábc\n", encoding="utf-8")
        self.config = {"version": 1, "files": {self.name: 4},
                       "workflows": {"demo": {"paths": [self.name, self.name], "max_chars": 4}}}

    def run_budget(self) -> subprocess.CompletedProcess[str]:
        config = self.root / "budget.json"
        config.write_text(json.dumps(self.config), encoding="utf-8")
        return subprocess.run([sys.executable, str(SCRIPT), "--root", str(self.root),
                               "--config", str(config), "--json"], capture_output=True,
                              text=True, check=False)

    def test_boundary_unicode_and_unique_workflow(self) -> None:
        result = self.run_budget()
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        data = json.loads(result.stdout)
        self.assertEqual(data["workflows"]["demo"]["chars"], 4)
        self.assertEqual(data["total_chars"], 4)

    def test_single_line_growth_is_rejected(self) -> None:
        (self.root / self.name).write_text("ábcde", encoding="utf-8")
        result = self.run_budget()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("exceeds", result.stdout)
        self.assertIn("workflow demo", result.stdout)

    def test_new_unbudgeted_and_stale_files_fail(self) -> None:
        self.config["files"] = {self.name.replace("demo", "old"): 4}
        result = self.run_budget()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("unbudgeted", result.stdout)
        self.assertIn("stale", result.stdout)

    def test_workflow_cannot_hide_missing_path(self) -> None:
        self.config["workflows"]["demo"]["paths"] = ["plugins/missing/AGENTS.md"]
        result = self.run_budget()
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("unknown workflow path", result.stderr)

    def test_invalid_limits_fail(self) -> None:
        for value in [-1, True, "4"]:
            with self.subTest(value=value):
                self.config["files"][self.name] = value
                result = self.run_budget()
                self.assertEqual(result.returncode, 2, result.stdout)
                self.assertIn("nonnegative integer", result.stderr)

    def test_outside_path_is_refused(self) -> None:
        self.config["files"] = {"../outside.md": 4}
        result = self.run_budget()
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("relative instruction path", result.stderr)

    def test_symlink_instruction_is_refused(self) -> None:
        (self.root / self.name).unlink()
        (self.root / "external.md").write_text("data", encoding="utf-8")
        (self.root / self.name).symlink_to(self.root / "external.md")
        result = self.run_budget()
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("symbolic link", result.stderr)

    def test_empty_inventory_cannot_pass(self) -> None:
        (self.root / self.name).unlink()
        self.config = {"version": 1, "files": {}, "workflows": {}}
        result = self.run_budget()
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("empty", result.stderr)
