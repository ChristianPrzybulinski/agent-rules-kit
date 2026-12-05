"""init-spec.sh: the spec.md template follows the profile's project.kind (KIT-089, KIT-100)."""
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

LAYER = "integration"  # KIT-077 layer (platforms/tools/run_tests.py): starts processes (scripts, git, temp repos)
COVERS = ("platforms/kits/sdd/init-spec.sh", "plugins/guardrails/templates/spec-index-*.md",
          "platforms/tools/profile.py")

KIT = Path(__file__).resolve().parents[3]
SCRIPT = KIT / "platforms" / "kits" / "sdd" / "init-spec.sh"
TEMPLATES = KIT / "plugins" / "guardrails" / "templates"


class InitSpecTemplateTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name)
        (self.repo / "AGENTS.md").write_text("# x\n")

    def tearDown(self):
        self.tmp.cleanup()

    def init(self, kind=None, split=False):
        if kind:
            (self.repo / ".ai-kit.yaml").write_text(f"project:\n  kind: {kind}\n")
        if split:
            with (self.repo / ".ai-kit.yaml").open("a", encoding="utf-8") as profile:
                profile.write("sdd: {documents: split}\n")
        env = {k: v for k, v in os.environ.items() if k != "CI"}
        result = subprocess.run(["bash", str(SCRIPT), str(self.repo)], capture_output=True, text=True,
                                errors="replace", check=False, env=env)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result

    def spec(self):
        return (self.repo / "docs" / "spec" / "spec.md").read_text(encoding="utf-8")

    def test_game_kind_copies_the_game_template(self):
        result = self.init("game", split=True)
        self.assertEqual(self.spec(), (TEMPLATES / "spec-index-game.md").read_text(encoding="utf-8"))
        self.assertIn("from spec-index-game.md (project.kind: game)", result.stdout)

    def test_other_kinds_copy_the_business_template(self):
        for kind in (None, "business"):
            with self.subTest(kind=kind):
                (self.repo / "docs" / "spec" / "spec.md").unlink(missing_ok=True)
                if (self.repo / ".ai-kit.yaml").exists():
                    (self.repo / ".ai-kit.yaml").unlink()
                self.init(kind, split=True)
                self.assertEqual(self.spec(), (TEMPLATES / "spec-index-business.md").read_text(encoding="utf-8"))

    def test_tooling_kind_copies_the_tooling_template_and_only_its_folders(self):
        """Explicit split keeps the legacy tooling overview and folders."""
        result = self.init("tooling", split=True)
        self.assertEqual(self.spec(), (TEMPLATES / "spec-index-tooling.md").read_text(encoding="utf-8"))
        self.assertIn("from spec-index-tooling.md (project.kind: tooling)", result.stdout)
        spec = self.repo / "docs" / "spec"
        self.assertEqual(sorted(p.name for p in spec.iterdir() if p.is_dir()), ["debts", "decisions", "features"])

    def test_the_folders_follow_explicit_document_and_flow_settings(self):
        """Fresh feat-only uses one FEAT folder; explicit full keeps its legacy folders."""
        lite, full = ["features"], ["debts", "decisions", "features", "needs", "requirements"]
        for profile, folders in (("project:\n  kind: business\nsdd:\n  flow: feat-only\n", lite),
                                 ("project:\n  kind: tooling\nsdd:\n  flow: full\n", full)):
            with self.subTest(profile=profile):
                spec = self.repo / "docs" / "spec"
                if spec.exists():
                    shutil.rmtree(spec)
                (self.repo / ".ai-kit.yaml").write_text(profile)
                self.init()
                self.assertEqual(sorted(p.name for p in spec.iterdir() if p.is_dir()), folders)

    def test_the_tooling_spec_resolves_to_the_tooling_preset(self):
        """The spec init writes for kind tooling leaves every sdd key at the preset (#348 review note)."""
        self.init("tooling")
        resolved = subprocess.run(["python3", str(KIT / "platforms" / "tools" / "profile.py"), "resolve", "--json",
                                   "--section", "sdd", str(self.repo)], capture_output=True, text=True, check=False)
        self.assertEqual(resolved.returncode, 0, resolved.stderr)
        sdd = json.loads(resolved.stdout)
        schema = json.loads((KIT / "platforms" / "ci" / "schemas" / "profile.schema.json").read_text())
        preset = schema["properties"]["project"]["properties"]["kind"]["x-presets"]["tooling"]["sdd"]
        self.assertEqual({key: sdd[key] for key in preset}, preset)
        self.assertNotIn("from legacy", resolved.stderr)

    def resolved(self) -> dict:
        result = subprocess.run(["python3", "-B", str(KIT / "platforms/tools/profile.py"), "resolve", "--json",
                                 str(self.repo)], capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_fresh_projects_explicitly_choose_single_document_defaults(self) -> None:
        for kind in ("business", "game", "tooling"):
            with self.subTest(kind=kind):
                spec = self.repo / "docs/spec"
                if spec.exists():
                    shutil.rmtree(spec)
                self.init(kind)
                sdd = self.resolved()["sdd"]
                self.assertEqual({key: sdd[key] for key in ("documents", "flow", "needs", "journeys")},
                                 {"documents": "single", "flow": "feat-only", "needs": False, "journeys": False})
                self.assertNotIn("### Needs", self.spec())
                self.assertNotIn("### Functional requirements", self.spec())
                self.assertNotIn("then frozen as history", self.spec())
                self.assertIn("## Features", self.spec())
                self.assertFalse(sdd["task_table"])
                self.assertEqual(sdd["pr_unit"], "feat")
                self.assertEqual(sorted(p.name for p in spec.iterdir() if p.is_dir()), ["features"])
                before = (self.repo / ".ai-kit.yaml").read_text(encoding="utf-8")
                self.init()
                self.assertEqual((self.repo / ".ai-kit.yaml").read_text(encoding="utf-8"), before)

    def test_legacy_spec_and_explicit_split_or_full_keep_their_profiles(self) -> None:
        for given in ("sdd: {flow: full}\n", "sdd: {documents: split}\n", "project: {kind: game}\n"):
            with self.subTest(given=given):
                spec = self.repo / "docs/spec"
                if spec.exists():
                    shutil.rmtree(spec)
                if given.startswith("project"):
                    (spec / "requirements").mkdir(parents=True)
                    (spec / "requirements/REQ-F-001.md").write_text("# Existing record\n", encoding="utf-8")
                (self.repo / ".ai-kit.yaml").write_text(given, encoding="utf-8")
                self.init()
                self.assertEqual((self.repo / ".ai-kit.yaml").read_text(encoding="utf-8"), given)
                self.assertEqual(self.resolved()["sdd"]["documents"], "split")
                self.assertEqual(self.resolved()["sdd"]["flow"], "full")

    def test_existing_profile_values_comments_and_custom_root_survive_initialization(self) -> None:
        given = "# Project configuration\nproject: {kind: game}\nspec_root: specifications\nstacks: {'.': docs}\nsdd:\n    tracker: none # local\n    needs: true\nx-owner: retained\n"
        (self.repo / ".ai-kit.yaml").write_text(given, encoding="utf-8")
        self.init()
        profile = (self.repo / ".ai-kit.yaml").read_text(encoding="utf-8")
        for line in given.splitlines():
            self.assertIn(line, profile)
        self.assertEqual(self.resolved()["sdd"]["tracker"], "none")
        self.assertEqual(self.resolved()["sdd"]["flow"], "full")
        self.assertTrue(self.resolved()["sdd"]["needs"])
        self.assertTrue((self.repo / "specifications/features").is_dir())
        self.assertTrue((self.repo / "specifications/spec.md").is_file())
        self.assertFalse((self.repo / "docs/spec").exists())

    def test_fresh_inline_profile_preserves_private_values_and_explicit_options(self) -> None:
        (self.repo / ".ai-kit.yaml").write_text(
            "sdd: {tracker: none, journeys: true, x-local: retained}\nx-owner: kept\n", encoding="utf-8")
        self.init()
        sdd = self.resolved()["sdd"]
        self.assertEqual((sdd["documents"], sdd["tracker"], sdd["journeys"]), ("single", "none", True))
        self.assertTrue((self.repo / "docs/spec/journeys").is_dir())
        raw = (self.repo / ".ai-kit.yaml").read_text(encoding="utf-8")
        self.assertIn("x-local: 'retained'", raw)
        self.assertIn("x-owner: kept", raw)

    def test_explicit_task_orchestration_uses_full_flow_in_single_document(self) -> None:
        (self.repo / ".ai-kit.yaml").write_text("sdd: {task_table: true, pr_unit: task}\n", encoding="utf-8")
        self.init()
        sdd = self.resolved()["sdd"]
        self.assertEqual((sdd["documents"], sdd["flow"], sdd["task_table"], sdd["pr_unit"]), ("single", "full", True, "task"))

    def test_tooling_offline_delivery_keeps_task_rows(self) -> None:
        (self.repo / ".ai-kit.yaml").write_text("project: {kind: tooling}\nsdd: {tracker: none}\n", encoding="utf-8")
        self.init()
        sdd = self.resolved()["sdd"]
        self.assertEqual(sdd["flow"], "full")
        self.assertTrue(sdd["task_table"])

    def test_missing_agents_stops_before_writing_profile_or_spec(self) -> None:
        (self.repo / "AGENTS.md").unlink()
        result = subprocess.run(["bash", str(SCRIPT), str(self.repo)], capture_output=True, text=True, check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.repo / ".ai-kit.yaml").exists())
        self.assertFalse((self.repo / "docs/spec").exists())

    def test_an_invalid_kind_stops_before_any_copy(self):
        (self.repo / ".ai-kit.yaml").write_text("project:\n  kind: arcade\n")
        result = subprocess.run(["bash", str(SCRIPT), str(self.repo)], capture_output=True, text=True,
                                errors="replace", check=False)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertFalse((self.repo / "docs" / "spec" / "spec.md").exists())

    def test_an_existing_spec_is_never_overwritten(self):
        (self.repo / "docs" / "spec").mkdir(parents=True)
        (self.repo / "docs" / "spec" / "spec.md").write_text("---\nproject: x\n---\n# x\n")
        self.init("game")
        self.assertEqual(self.spec(), "---\nproject: x\n---\n# x\n")


if __name__ == "__main__":
    unittest.main()
