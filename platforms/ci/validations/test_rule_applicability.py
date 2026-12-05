"""Shared applicability: folder precedence, canonical spec roots and unchanged rule bodies."""
import ast
import importlib.util
import tempfile
import unittest
from pathlib import Path

LAYER = "unit"
KIT = Path(__file__).resolve().parents[3]
PLUGIN = KIT / "plugins/guardrails"
SCRIPT = PLUGIN / "hooks/rule_applicability.py"
SPEC = importlib.util.spec_from_file_location("rule_applicability_under_test", SCRIPT)
ra = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ra)


class ApplicabilityTest(unittest.TestCase):
    def setUp(self) -> None:
        self.mapping = ra.rule_map(PLUGIN / "hooks/sync-profiles.txt")
        self.profile = {"stacks": {".": "docs", "client": "godot", "server": ["java", "python"]},
                        "spec_root": "design/spec", "rule_paths": {}}

    def globs(self, name: str, values: list[str]) -> list[str]:
        return ra.effective_globs(name, values, self.profile, self.mapping[name])

    def test_named_stacks_and_shared_rules_have_distinct_scopes(self) -> None:
        self.assertEqual(self.globs("godot", ["**/*.gd"]), ["client/**/*.gd"])
        self.assertEqual(self.globs("java", ["**/*.java"]), ["server/**/*.java"])
        self.assertEqual(self.globs("python", ["**/*.py"]), ["server/**/*.py"])
        self.assertEqual(self.globs("code", ["**/*.py"]), ["client/**/*.py", "server/**/*.py"])
        self.assertEqual(self.globs("json", ["**/*.json"]), ["**/*.json"])

    def test_explicit_prefixes_win_and_root_dominates_nested_prefixes(self) -> None:
        self.profile["rule_paths"] = {"godot": ["game/client", "game/shared"]}
        self.assertEqual(self.globs("godot", ["**/*.gd"]), ["game/client/**/*.gd", "game/shared/**/*.gd"])
        self.profile["rule_paths"]["godot"].append(".")
        self.assertEqual(self.globs("godot", ["**/*.gd"]), ["**/*.gd"])

    def test_spec_root_is_not_relative_to_a_docs_stack(self) -> None:
        self.profile["stacks"] = {"design": "docs"}
        self.assertEqual(self.globs("spec", ["docs/spec/**/*.md"]), ["design/spec/**/*.md"])
        self.profile["rule_paths"] = {"spec": ["legacy"]}
        self.assertEqual(self.globs("spec", ["docs/spec/**/*.md"]), ["legacy/design/spec/**/*.md"])

    def test_incidental_languages_remain_path_triggered_without_an_agents_block(self) -> None:
        self.profile["stacks"] = {"server": "java"}
        self.assertIn("python", ra.selected_rules(self.profile["stacks"], self.mapping))
        self.assertEqual(self.globs("python", ["**/*.py"]), ["server/**/*.py"])
        self.assertFalse(ra.agents_wanted("python", self.profile))
        self.profile["rule_paths"] = {"python": ["tools"]}
        self.assertTrue(ra.agents_wanted("python", self.profile))
        self.assertEqual(self.globs("python", ["**/*.py"]), ["tools/**/*.py"])

    def test_a_rule_override_does_not_select_an_unreceived_rule(self) -> None:
        self.profile["stacks"] = {".": "docs"}
        self.profile["rule_paths"] = {"godot": ["client"]}
        self.assertEqual(ra.selected_rules(self.profile["stacks"], self.mapping), ["json", "protocol", "spec"])
        self.assertEqual(ra.selected_rules({}, self.mapping), [])

    def test_nested_stacks_and_multistack_folders_do_not_duplicate_shared_scopes(self) -> None:
        self.profile["stacks"] = {"server": ["java", "python"], "server/tools": "python"}
        self.assertEqual(self.globs("code", ["**/*.py"]), ["server/**/*.py", "server/tools/**/*.py"])
        self.assertEqual(self.globs("java", ["**/*.java"]), ["server/**/*.java"])

    def test_sync_fallback_uses_only_the_supplied_list_when_stacks_are_absent(self) -> None:
        resolved = {"spec_root": "specs", "stacks": {}, "sdd": {"rule_paths": {}}}
        self.assertEqual(ra.sync_profile(resolved, "docs,java:server,python:server"),
                         {"spec_root": "specs", "stacks": {".": ["docs"], "server": ["java", "python"]},
                          "rule_paths": {}})
        resolved["stacks"] = {"client": "godot"}
        self.assertEqual(ra.sync_profile(resolved, "java:server")["stacks"], {"client": "godot"})

    def test_rendered_rule_keeps_its_body_and_both_glob_lists_agree(self) -> None:
        path = PLUGIN / "rules/spec.md"
        source = path.read_text(encoding="utf-8")
        rendered = ra.render_rule(path, self.profile, self.mapping["spec"], "18.5.0")
        self.assertEqual(rendered.split("---\n", 2)[2].split("\n", 1)[1], source.split("---\n", 2)[2])
        self.assertEqual(rendered.count('  - "design/spec/**/*.md"'), 2)
        self.assertIn("generated from plugins/guardrails/rules/spec.md", rendered)

    def test_unknown_rule_override_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            rules = Path(temporary)
            (rules / "code.md").write_text("code", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "names rule 'unknown', which the kit does not ship"):
                ra.validate_rules({"unknown": ["."]}, rules)

    def test_the_helper_parses_as_python_3_9(self) -> None:
        ast.parse(SCRIPT.read_text(encoding="utf-8"), feature_version=(3, 9))


if __name__ == "__main__":
    unittest.main()
