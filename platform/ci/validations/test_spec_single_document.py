"""Single-document records retain schema, trace links and safe status writes."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import spec_trace as trace
from test_check_spec import FEAT, REQ, CHECK_SPEC, SCHEMAS, embedded

LAYER = "integration"
COVERS = ("platform/ci/validations/check_spec.py", "platform/ci/validations/spec_trace.py",
          "platform/ci/validations/spec_records.py", "plugins/guardrails/templates/spec-feature.md")

TEMPLATE = CHECK_SPEC.parents[3] / "plugins" / "guardrails" / "templates" / "spec-feature.md"


class SingleDocumentTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.spec = Path(self.tmp.name) / "docs/spec"
        self.path = self.spec / "features/FEAT-001.md"
        self.path.parent.mkdir(parents=True)
        self.feature = FEAT.format(fid="FEAT-001", reqs="REQ-F-001")
        self.requirement = REQ.format(rid="REQ-F-001", feats="FEAT-001")
        self.path.write_text(self.feature + "\n## Requirements\n" + embedded(self.requirement, "requirement"), encoding="utf-8")

    def check_spec(self) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, "-B", str(CHECK_SPEC), str(self.spec), str(SCHEMAS)],
                              capture_output=True, text=True, check=False)

    def test_embedded_requirement_validates_and_links_to_real_anchor(self) -> None:
        result = self.check_spec()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("2 artifacts", result.stdout)
        spec = trace.load(self.spec)
        self.assertIn("[REQ-F-001](features/FEAT-001.md#req-f-001)", trace.render_matrix(spec))
        self.assertEqual(trace.symmetry_errors(spec), [])

    def test_the_feature_template_validates_with_its_embedded_rule(self) -> None:
        """KIT-122: a session copies spec-feature.md; its example record and its links hold as they are."""
        self.path.unlink()
        self.path.with_name("FEAT-000.md").write_text(TEMPLATE.read_text(encoding="utf-8").replace(
            "YYYY-MM-DD", "2026-12-21"), encoding="utf-8")
        result = self.check_spec()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("2 artifacts", result.stdout)

    def test_a_rule_two_features_share_stays_one_record(self) -> None:
        """KIT-122: no project-wide host is needed; the FEAT that owns the rule holds it and the others list its id."""
        shared = self.requirement.replace("features: [FEAT-001]", "features: [FEAT-001, FEAT-002]")
        self.path.write_text(self.feature + "\n## Rules\n" + embedded(shared, "requirement"), encoding="utf-8")
        other = self.path.with_name("FEAT-002.md")
        other.write_text(FEAT.format(fid="FEAT-002", reqs="REQ-F-001"), encoding="utf-8")
        result = self.check_spec()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(trace.symmetry_errors(trace.load(self.spec)), [])
        other.write_text(FEAT.format(fid="FEAT-002", reqs=""), encoding="utf-8")
        self.assertIn("FEAT-002 requirements does not list REQ-F-001", self.check_spec().stderr)

    def test_commented_record_cannot_satisfy_a_requirement_reference(self) -> None:
        self.path.write_text(self.feature + "\n<!--\n" + embedded(self.requirement, "requirement") + "\n-->\n", encoding="utf-8")
        result = self.check_spec()
        self.assertEqual(result.returncode, 1)
        self.assertIn("REQ-F-001", result.stderr)
        spec = trace.load(self.spec)
        self.assertNotIn("REQ-F-001", spec.reqs)
        self.assertNotIn("features/FEAT-001.md#req-f-001", trace.render_matrix(spec))

    def test_inline_comment_example_preserves_requirement_resolution(self) -> None:
        text = self.path.read_text(encoding="utf-8")
        self.path.write_text(text.replace("## Requirements", "Inline example: `<!--`\n\n## Requirements"), encoding="utf-8")
        result = self.check_spec()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("features/FEAT-001.md#req-f-001", trace.render_matrix(trace.load(self.spec)))

    def test_invalid_schema_and_missing_backlink_are_rejected(self) -> None:
        for old, new, expected in (("priority: must", "priority: invalid", "schema requirement"),
                                   ("features: [FEAT-001]", "features: []", "features does not list FEAT-001")):
            with self.subTest(expected=expected):
                self.path.write_text(self.feature + embedded(self.requirement.replace(old, new), "requirement"), encoding="utf-8")
                result = self.check_spec()
                self.assertEqual(result.returncode, 1)
                self.assertIn(expected, result.stderr)

    def test_duplicate_standalone_or_embedded_id_is_rejected(self) -> None:
        folder = self.spec / "requirements"
        folder.mkdir()
        (folder / "REQ-F-001.md").write_text(self.requirement, encoding="utf-8")
        self.assertIn("duplicate id REQ-F-001", self.check_spec().stderr)
        self.assertTrue(any("duplicate id REQ-F-001" in e for e in trace.load(self.spec).errors))

    def test_invalid_fences_and_heading_are_rejected(self) -> None:
        original = self.path.read_text(encoding="utf-8")
        for old, new in (("### REQ-F-001", "### REQ-F-002"), ("```\n", ""),
                         ("record: requirement", "record: task"), ("### REQ-F-001", "### REQ-F-001 title")):
            with self.subTest(new=new):
                self.path.write_text(original.replace(old, new), encoding="utf-8")
                result = self.check_spec()
                self.assertEqual(result.returncode, 1)
                self.assertIn("spec-record", result.stderr)
                with self.assertRaises(trace.SpecFileError):
                    trace.load(self.spec)

    def test_status_and_history_writes_preserve_surrounding_feature(self) -> None:
        need = """---
id: NEED-001
title: Request
status: specified
created: "2026-10-05"
requirements: [REQ-F-001]
features: [FEAT-001]
---
# NEED-001

## History

- Existing history.
"""
        original = self.path.read_text(encoding="utf-8")
        self.path.write_text(original + embedded(need, "need") + "\n## History\n\n- Parent history.\n", encoding="utf-8")
        path, _ = trace.load_needs(self.spec)["NEED-001"]
        trace.set_status(path, "delivered", "2026-12-05")
        trace.append_history(path, "- 2026-12-05 delivered: retained")
        final = self.path.read_text(encoding="utf-8")
        self.assertTrue(final.startswith(original))
        self.assertTrue(final.endswith("## History\n\n- Parent history.\n"))
        self.assertIn("status: proposed", final)
        self.assertIn("status: delivered", final)
        self.assertIn("- Existing history.\n- 2026-12-05 delivered: retained", final)
        self.assertEqual(list(self.spec.rglob("*.md")), [self.path])

    def test_child_tasks_are_not_parent_tasks_and_parent_write_preserves_child(self) -> None:
        text = self.path.read_text(encoding="utf-8")
        child = "\n#### Tasks\n\n| ID | Task | Status |\n|---|---|---|\n| T99 | child | done |\n"
        self.path.write_text(text + child + "\n## History\n\n- Parent.\n", encoding="utf-8")
        spec = trace.load(self.spec)
        self.assertEqual(spec.feats["FEAT-001"]["tasks"], {})
        trace.set_status(spec.feats["FEAT-001"]["path"], "planned", "2026-12-05")
        self.assertIn(child, self.path.read_text(encoding="utf-8"))
        self.assertEqual(trace.load(self.spec).reqs["REQ-F-001"]["features"], ["FEAT-001"])

    def test_index_checks_embedded_requirement_anchor(self) -> None:
        index = self.spec / "spec.md"
        index.write_text("# Spec\n\n| Rule |\n|---|\n| [REQ-F-001](features/FEAT-001.md#req-f-001) |\n", encoding="utf-8")
        self.assertEqual(trace.index_errors(trace.load(self.spec)), [])
        index.write_text(index.read_text(encoding="utf-8").replace("#req-f-001", "#req-f-002"), encoding="utf-8")
        errors = trace.index_errors(trace.load(self.spec))
        self.assertTrue(any("missing record" in error for error in errors))
        self.assertTrue(any("#req-f-001 has no row" in error for error in errors))

    def test_duplicate_embedded_ids_fail_without_traceback(self) -> None:
        self.path.write_text(self.path.read_text(encoding="utf-8") + embedded(self.requirement, "requirement"), encoding="utf-8")
        result = self.check_spec()
        self.assertEqual(result.returncode, 1)
        self.assertIn("duplicate id REQ-F-001", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_literal_fenced_examples_do_not_become_records_or_headings(self) -> None:
        example = "\n````markdown\n### REQ-F-999\n```spec-record\nrecord: requirement\n```\n````\n"
        self.path.write_text(self.path.read_text(encoding="utf-8") + example, encoding="utf-8")
        self.assertEqual(self.check_spec().returncode, 0)
        self.assertEqual(set(trace.load(self.spec).reqs), {"REQ-F-001"})


    def test_duplicate_record_refuses_status_write_without_changing_feature(self) -> None:
        import contextlib
        import io
        folder = self.spec / "requirements"
        folder.mkdir()
        (folder / "REQ-F-001.md").write_text(self.requirement, encoding="utf-8")
        original = self.path.read_text(encoding="utf-8")
        output = io.StringIO()
        with contextlib.redirect_stderr(output):
            result = trace.main(["status", str(self.spec), "--write"])
        self.assertEqual(result, 1)
        self.assertIn("duplicate id REQ-F-001", output.getvalue())
        self.assertEqual(self.path.read_text(encoding="utf-8"), original)


class MigratedViewsTest(unittest.TestCase):
    def test_governance_process_enabler_and_requirement_views_survive_consolidation(self) -> None:
        from test_spec_trace_governance import GovernanceCase, governance
        fixture = GovernanceCase()
        fixture.setUp()
        self.addCleanup(fixture.tearDown)
        before = trace.load(fixture.spec)
        destination = fixture.spec / "features/FEAT-001.md"
        combined = destination.read_text(encoding="utf-8") + "\n## Embedded records\n"
        for folder, kind in trace.RECORD_KINDS.items():
            for path in sorted((fixture.spec / folder).rglob("*.md")):
                text = path.read_text(encoding="utf-8")
                data, _ = trace.split_frontmatter(text)
                text = text.replace(next(line for line in text.splitlines() if line.startswith("# ")), "# " + data["id"], 1)
                combined += embedded(text, kind)
                path.unlink()
        destination.write_text(combined, encoding="utf-8")
        after = trace.load(fixture.spec)
        self.assertEqual(after.errors, before.errors)
        self.assertEqual(after.process_steps, before.process_steps)
        self.assertEqual(set(after.reqs), set(before.reqs))
        self.assertEqual(after.enablers["ENB-001"]["provides"], before.enablers["ENB-001"]["provides"])
        self.assertEqual(after.enabler_links, before.enabler_links)
        code, out, err = governance(fixture.spec)
        self.assertEqual(code, 0, err)
        self.assertIn("DEC-002", out)
        self.assertIn("DEBT-002", out)
        self.assertIn("features/FEAT-001.md#proc-002", out)
        matrix = trace.render_matrix(after)
        self.assertIn("features/FEAT-001.md#enb-001", matrix)
        self.assertIn("features/FEAT-001.md#req-f-001", matrix)

    def test_validate_command_delivers_embedded_need_and_keeps_records(self) -> None:
        from test_spec_trace_closure import ClosureCommandTest
        fixture = ClosureCommandTest()
        fixture.setUp()
        self.addCleanup(fixture.tearDown)
        destination = fixture.spec / "features/FEAT-001.md"
        original = destination.read_text(encoding="utf-8")
        blocks = []
        for relative, kind in (("needs/NEED-001.md", "need"), ("requirements/functional/REQ-F-001.md", "requirement")):
            source = fixture.spec / relative
            blocks.append(embedded(source.read_text(encoding="utf-8"), kind))
            source.unlink()
        destination.write_text(original + "\n## Embedded records\n" + "".join(blocks), encoding="utf-8")
        code, out = fixture.validate()
        self.assertEqual(code, 0, out)
        spec = trace.load(fixture.spec)
        self.assertEqual(spec.feats["FEAT-001"]["status"], "delivered")
        self.assertEqual(trace.load_needs(fixture.spec)["NEED-001"][1]["status"], "delivered")
        self.assertIn(blocks[1], destination.read_text(encoding="utf-8"))
        self.assertFalse((fixture.spec / "needs/NEED-001.md").exists())

    def test_impact_of_embedded_rule_names_its_journey_steps(self) -> None:
        from test_spec_trace import ImpactTest
        fixture = ImpactTest()
        fixture.setUp()
        self.addCleanup(fixture.tearDown)
        source = fixture.root / "docs/spec/requirements/functional/REQ-F-001.md"
        destination = fixture.root / "docs/spec/features/FEAT-001.md"
        destination.write_text(destination.read_text(encoding="utf-8") + "\n## Rules\n" +
                               embedded(source.read_text(encoding="utf-8"), "requirement"), encoding="utf-8")
        source.unlink()
        fixture.base = fixture.commit("consolidate fixture")
        destination.write_text(destination.read_text(encoding="utf-8") + "\n#### Statement\n\nNew limit.\n", encoding="utf-8")
        out = fixture.impact(fixture.commit("change rule"))
        self.assertIn("| REQ-F-001 edited | J-01 S1, J-01 A1 |", out)
        self.assertNotIn("T99 row edited", out)


class SharedRuleImpactTest(unittest.TestCase):
    def setUp(self) -> None:
        from test_spec_trace import ImpactTest, FEAT as TRACE_FEAT, JOURNEY, write
        from test_spec_trace_process import PROCESS, JOURNEY as PROCESS_JOURNEY
        self.fixture = ImpactTest()
        self.fixture.setUp()
        self.addCleanup(self.fixture.tearDown)
        self.spec_dir = self.fixture.root / "docs/spec"
        self.requirement = self.spec_dir / "requirements/functional/REQ-F-001.md"
        self.feature = self.spec_dir / "features/FEAT-001.md"
        self.original = self.requirement.read_text(encoding="utf-8").replace(
            "features: [FEAT-001]", "features: [FEAT-001, FEAT-002]")
        self.original += "\n## Statement\n\nLimit is ten.\n\n## Verification\n\nReject eleven.\n"
        self.requirement.write_text(self.original, encoding="utf-8")
        write(self.fixture.root, "docs/spec/features/FEAT-002.md",
              TRACE_FEAT.format(fid="FEAT-002", reqs="REQ-F-001"))
        write(self.fixture.root, "docs/spec/journeys/J-02.md",
              JOURNEY.replace("J-01", "J-02").replace("FEAT-001", "FEAT-002"))
        write(self.fixture.root, "docs/spec/processes/PROC-001.md", PROCESS.replace("REQ-F-002", "REQ-F-001"))
        write(self.fixture.root, "docs/spec/journeys/J-03.md",
              PROCESS_JOURNEY.format(cite="PROC-001").replace("J-01", "J-03").replace("FEAT-001", "FEAT-002"))

    def assert_shared_rule_impact(self, old: str, new: str) -> None:
        self.fixture.base = self.fixture.commit("standalone shared rule")
        self.requirement.write_text(self.original.replace(old, new), encoding="utf-8")
        standalone = self.fixture.impact(self.fixture.commit("edit standalone rule"))
        self.requirement.write_text(self.original, encoding="utf-8")
        self.feature.write_text(self.feature.read_text(encoding="utf-8") + "\n## Rules\n" +
                                embedded(self.original, "requirement"), encoding="utf-8")
        self.requirement.unlink()
        self.fixture.base = self.fixture.commit("embed shared rule")
        self.feature.write_text(self.feature.read_text(encoding="utf-8").replace(old, new), encoding="utf-8")
        report = self.fixture.impact(self.fixture.commit("edit embedded rule"))
        self.assertEqual(report, standalone)
        self.assertIn("REQ-F-001 edited", report)
        for consumer in ("J-02 S1", "J-02 A1", "PROC-001 S1", "PROC-001 A1", "J-03 S2"):
            self.assertIn(consumer, report)
        for proof in ("FEAT-002 T2", "`game-client/tests/a/**`", "`game-server/src/test/**`"):
            self.assertIn(proof, report)
        self.assertNotIn("FEAT-001 text outside the task table", report)
        parsed = trace.load(self.spec_dir)
        self.assertEqual(parsed.reqs["REQ-F-001"]["features"], ["FEAT-001", "FEAT-002"])
        self.assertEqual(trace.symmetry_errors(parsed), [])
        expanded = next(step for step in parsed.journeys["J-03"]["steps"] if step.id == "S2")
        self.assertIn("FEAT-002 T1", [task for step in expanded.expands for task in step.tasks])

    def test_shared_statement_change_has_the_same_external_impact_in_both_layouts(self) -> None:
        self.assert_shared_rule_impact("Limit is ten.", "Limit is nine.")

    def test_shared_verification_change_has_the_same_external_impact_in_both_layouts(self) -> None:
        self.assert_shared_rule_impact("Reject eleven.", "Reject ten and eleven.")
