"""Public record parser rejects ambiguous storage and preserves fenced examples."""
import unittest
from pathlib import Path

from spec_records import parse_embedded

LAYER = "unit"

RECORD = """## Rules

### REQ-F-001

```spec-record
record: requirement
id: REQ-F-001
type: functional
```

#### Statement

The system must preserve text.

````markdown
## Literal heading
```spec-record
not metadata
```
````

## History

Parent history.
"""


class RecordParserTest(unittest.TestCase):
    def test_public_record_has_logical_body_metadata_and_actual_anchor(self) -> None:
        record, = parse_embedded(Path("features/FEAT-001.md"), RECORD)
        self.assertEqual(record.data, {"id": "REQ-F-001", "type": "functional"})
        self.assertEqual(record.kind, "requirement")
        self.assertEqual(record.anchor, "req-f-001")
        self.assertIn("\n## Statement\n", record.body)
        self.assertIn("\n## Literal heading\n", record.body)
        self.assertNotIn("Parent history", record.body)
        self.assertEqual(RECORD[record.start:record.end].splitlines()[0], "### REQ-F-001")
        self.assertEqual(str(record.path), "features/FEAT-001.md#req-f-001")

    def test_malformed_records_fail_with_the_specific_reason(self) -> None:
        cases = (
            (RECORD.replace("record: requirement", "record: []"), "unknown record kind"),
            (RECORD.replace("id: REQ-F-001", "id: ["), "invalid YAML"),
            (RECORD.replace("### REQ-F-001", "# REQ-F-001"), "level 2–6"),
            (RECORD.replace("```spec-record", "~~~spec-record", 1), "exact ```spec-record fence"),
            (RECORD.replace("### REQ-F-001", "### REQ-F-001\n\ntext"), "immediately follow"),
            (RECORD + "\n## REQ-F-001\n", "duplicate heading anchor"),
            (RECORD.replace("#### Statement", "#### REQ-F-002\n\n```spec-record\nrecord: requirement\nid: REQ-F-002\n```"), "cannot be nested"),
        )
        for text, reason in cases:
            with self.subTest(reason=reason):
                with self.assertRaisesRegex(ValueError, reason):
                    parse_embedded(Path("features/FEAT-001.md"), text)

    def test_equivalent_ordinary_headings_cannot_take_a_record_anchor(self) -> None:
        for heading in ("req-f-001", "`REQ-F-001`", "**REQ-F-001**", "REQ-F-001!", "REQ-F-001🚀"):
            for position in ("before", "after"):
                with self.subTest(heading=heading, position=position):
                    ordinary = f"## {heading}\n\n"
                    text = ordinary + RECORD if position == "before" else RECORD + ordinary
                    with self.assertRaisesRegex(ValueError, "duplicate heading anchor"):
                        parse_embedded(Path("features/FEAT-001.md"), text)

    def test_equivalent_headings_in_fenced_examples_do_not_reserve_anchors(self) -> None:
        text = "```markdown\n## req-f-001\n## **REQ-F-001**\n```\n\n" + RECORD
        record, = parse_embedded(Path("features/FEAT-001.md"), text)
        self.assertEqual(record.anchor, "req-f-001")

    def test_commented_records_are_not_link_targets(self) -> None:
        for suffix in ("\n-->", ""):
            with self.subTest(closed=bool(suffix)):
                self.assertEqual(parse_embedded(Path("feature.md"), "<!--\n" + RECORD + suffix), [])

    def test_commented_headings_do_not_steal_anchors_or_end_record_bodies(self) -> None:
        comment = "<!--\n## req-f-001\n#### Hidden heading\n-->\n"
        text = comment + RECORD.replace("#### Statement", comment + "#### Statement")
        record, = parse_embedded(Path("feature.md"), text)
        self.assertIn(comment, record.body)
        self.assertIn("## Statement", record.body)
        self.assertIn("The system must preserve text.", record.body)
        self.assertEqual(text[record.start:record.body_start].splitlines()[0], "### REQ-F-001")
        self.assertEqual(text[record.end:], "## History\n\nParent history.\n")

    def test_comment_delimiters_in_fenced_code_remain_literal(self) -> None:
        example = "```html\n<!--\n```\n"
        text = example + RECORD.replace("The system must preserve text.", example)
        record, = parse_embedded(Path("feature.md"), text)
        self.assertIn(example, record.body)
        self.assertNotIn("Parent history", record.body)

    def test_comment_delimiters_in_matching_inline_code_remain_literal(self) -> None:
        for example in ("`<!--`", "`` `<!--` ``", "`` <!-- ``` still code ``", "`first line\ncontinued <!--\nlast line`"):
            with self.subTest(example=example):
                prefix = "Inline example: " + example + "\n\n"
                text = prefix + RECORD.replace("The system must preserve text.", prefix)
                record, = parse_embedded(Path("feature.md"), text)
                self.assertIn(prefix, record.body)
                self.assertEqual(record.anchor, "req-f-001")

    def test_unmatched_inline_ticks_do_not_hide_comment_openers(self) -> None:
        for example in ("`<!--", "`` <!-- `", "` before\n\n<!--\nlater `"):
            with self.subTest(example=example):
                self.assertEqual(parse_embedded(Path("feature.md"), "Example: " + example + "\n\n" + RECORD), [])
