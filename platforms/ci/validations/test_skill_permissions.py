"""Skill preapproval contract from the pinned Claude/Codex probes in issue #482.

Native execution is an explicit probe, not a silently skipped CI test:
python3 platforms/tools/probe_skill_permissions.py --client claude --output <new-directory>
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import jsonschema
import yaml

LAYER = "contract"
KIT = Path(__file__).resolve().parents[3]
SCHEMA = KIT / "platforms/ci/schemas/skill.schema.json"
sys.path.insert(0, str(KIT / "platforms/tools"))
import probe_skill_permissions as native_probe  # noqa: E402


def skill_data(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8").split("---", 2)[1])


class SkillPermissionContractTest(unittest.TestCase):
    def test_all_skills_preserve_their_logical_tools_with_claude_names(self) -> None:
        files = sorted((KIT / "plugins/guardrails/skills").glob("*/SKILL.md"))
        self.assertEqual(len(files), 18)
        readonly = {"investigate", "parallelize", "review", "security"}
        for path in files:
            with self.subTest(skill=path.parent.name):
                expected = {"Read", "Edit", "Grep", "Glob", "Bash", "exec"}
                if path.parent.name == "sdd-check":
                    expected = {"Read", "Grep", "Glob"}
                elif path.parent.name == "sdd-tasks":
                    expected = {"Read", "Edit", "Bash", "exec"}
                elif path.parent.name in readonly:
                    expected.remove("Edit")
                self.assertEqual(set(skill_data(path)["allowed-tools"]), expected)

    def test_schema_accepts_native_names_and_rejects_lowercase_claude_names(self) -> None:
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        data = skill_data(KIT / "plugins/guardrails/skills/session/SKILL.md")
        for tools in (["Read", "Grep", "Glob"], ["Edit", "Bash", "exec"], ["mcp__fixture__read"]):
            with self.subTest(valid=tools):
                jsonschema.validate(dict(data, **{"allowed-tools": tools}), schema)
        for tools in (["read"], ["edit"], ["grep"], ["glob"], ["BASH"], ["Write"], ["Read", "Read"]):
            with self.subTest(invalid=tools):
                with self.assertRaises(jsonschema.ValidationError):
                    jsonschema.validate(dict(data, **{"allowed-tools": tools}), schema)

    def test_template_uses_the_same_permission_contract(self) -> None:
        data = skill_data(KIT / "docs/templates/kit-skill.md")
        self.assertEqual(set(data["allowed-tools"]), {"Read", "Grep", "Glob", "Bash", "exec"})


class NativePermissionEvidenceTest(unittest.TestCase):
    LAYER = "unit"

    def test_missing_or_denied_tool_evidence_cannot_pass_a_positive_arm(self) -> None:
        probe = native_probe.Probe("claude", "Read", "shipped", Path("unused"))
        for events in ([], [{"type": "result", "permission_denials": []}], [
            {"type": "result", "permission_denials": [{"tool_name": "Read"}]},
            {"type": "user", "message": {"content": [
                {"type": "tool_result", "is_error": True, "content": "permission denied"}]}},
        ]):
            with self.subTest(events=events), self.assertRaises(RuntimeError):
                native_probe.verify_claude(probe, events)

    def test_model_or_input_error_is_not_a_permission_denial(self) -> None:
        probe = native_probe.Probe("claude", "Edit", "lower", Path("unused"))
        events = [{"type": "result", "permission_denials": []},
                  {"type": "user", "message": {"content": [
                      {"type": "tool_result", "is_error": True, "content": "File has not been read yet"}]}}]
        with self.assertRaisesRegex(RuntimeError, "Missing permission denial"):
            native_probe.verify_claude(probe, events)

    def test_read_success_requires_the_fixture_content(self) -> None:
        probe = native_probe.Probe("claude", "Read", "shipped", Path("unused"))
        events = [{"type": "result", "permission_denials": []},
                  {"type": "user", "message": {"content": [{"type": "tool_result", "content": "empty"}]}}]
        with self.assertRaisesRegex(RuntimeError, "fixture contents"):
            native_probe.verify_claude(probe, events)
        events[1]["message"]["content"][0]["content"] = "outside-token"
        self.assertEqual(native_probe.verify_claude(probe, events), "executed")


class SkillPermissionValidationTest(unittest.TestCase):
    LAYER = "integration"
    COVERS = ("platforms/ci/validations/check_kit.py", "platforms/ci/schemas/skill.schema.json",
              "plugins/guardrails/skills/*/SKILL.md", "docs/templates/kit-skill.md")

    def test_validator_rejects_incomplete_shell_pair_and_lowercase_names(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "kit"
            shutil.copytree(KIT, root, ignore=shutil.ignore_patterns(".git", "__pycache__"))
            original = (root / "plugins/guardrails/skills/session/SKILL.md").read_text(encoding="utf-8")
            cases = {"session": ["exec"], "git": ["Bash"], "security": ["read", "grep", "glob"]}
            for name, tools in cases.items():
                path = root / f"plugins/guardrails/skills/{name}/SKILL.md"
                text = path.read_text(encoding="utf-8")
                text = re.sub(r"allowed-tools:[^\n]*\n(?:  - [^\n]*\n)*",
                              "allowed-tools: " + json.dumps(tools) + "\n", text, count=1)
                path.write_text(text, encoding="utf-8")
            self.assertNotEqual(original, (root / "plugins/guardrails/skills/session/SKILL.md").read_text(encoding="utf-8"))
            result = subprocess.run([sys.executable, "-B", str(root / "platforms/ci/validations/check_kit.py")],
                                    capture_output=True, text=True, check=False)
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            for name in ("session", "git"):
                self.assertIn(f"skills/{name}/SKILL.md: allowed-tools must pair Bash with exec", result.stderr)
            self.assertIn("skills/security/SKILL.md: allowed-tools contains unsupported names", result.stderr)


if __name__ == "__main__":
    unittest.main()
