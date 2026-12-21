"""A paragraph repeated across the kit's Markdown files warns (#442)."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

LAYER = "integration"
COVERS = ("platform/ci/validations/check_kit.py",)

KIT = Path(__file__).resolve().parents[3]
CHECK_KIT = "platform/ci/validations/check_kit.py"
PLUGIN = "plugins/guardrails"
PARAGRAPH = "A fixture paragraph shared across these files to exercise the duplication warning. " * 2


class CheckKitDuplicatesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.template = Path(cls.tmp.name) / "template"
        listed = subprocess.run(["git", "-C", str(KIT), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                                capture_output=True, text=True, check=True).stdout
        for rel in filter(None, listed.split("\0")):
            if (KIT / rel).is_file():
                (cls.template / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(KIT / rel, cls.template / rel)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def setUp(self):
        self.kit = Path(tempfile.mkdtemp(dir=self.tmp.name)) / "kit"
        shutil.copytree(self.template, self.kit)

    def append(self, path, paragraph=PARAGRAPH):
        file = self.kit / PLUGIN / path
        file.parent.mkdir(parents=True, exist_ok=True)
        with file.open("a", encoding="utf-8") as stream:
            stream.write(f"\n\n{paragraph}\n")

    def duplicates(self):
        result = subprocess.run([sys.executable, "-B", str(self.kit / CHECK_KIT)], capture_output=True,
                                text=True, check=False)
        output = result.stdout + result.stderr
        self.assertNotIn("Traceback", output)
        self.assertIn("check:", output)
        return [line for line in output.splitlines() if "duplicated from" in line]

    def test_a_paragraph_copied_into_another_template_warns(self):
        """KIT-122: one spec-index template, so no template is exempt any more."""
        for path in ("templates/spec-index.md", "templates/spec-feature.md"):
            self.append(path)
        warnings = self.duplicates()
        self.assertEqual(len(warnings), 1, warnings)
        self.assertIn("spec-index.md: paragraph duplicated from plugins/guardrails/templates/spec-feature.md",
                      warnings[0])

    def test_the_same_paragraph_twice_in_one_file_warns(self):
        self.append("templates/spec-index.md")
        self.append("templates/spec-index.md")
        warnings = self.duplicates()
        self.assertEqual(len(warnings), 1, warnings)

    def test_copy_in_a_skill_warns(self):
        template, skill = "templates/spec-index.md", "skills/sdd-implement/SKILL.md"
        self.append(template)
        self.append(skill)
        self.assertIn(f"WARN: {PLUGIN}/{template}: paragraph duplicated from {PLUGIN}/{skill}", self.duplicates())

    def test_paragraph_threshold_stays_at_120_characters(self):
        for length in (119, 120):
            with self.subTest(length=length):
                first, second = (f"templates/doc-threshold-{length}-{suffix}.md" for suffix in ("a", "b"))
                for path in (first, second):
                    self.append(path, "x" * length)
                warning = f"WARN: {PLUGIN}/{second}: paragraph duplicated from {PLUGIN}/{first}"
                self.assertEqual(warning in self.duplicates(), length == 120)


if __name__ == "__main__":
    unittest.main()
