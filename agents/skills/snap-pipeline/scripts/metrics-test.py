#!/usr/bin/env python3
"""Tests how `metrics.py` counts the findings of a stage. Works in a temporary folder and changes nothing else.

Usage: metrics-test.py
"""

import contextlib
import io
import os
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import metrics

# Two full reviews and a scoped check, with two findings in the first review.
RECORD = """{h} Review 1

- **Found**: 2

{h}# 1.1 Empty input is not handled

- **Kind**: correctness
- **Resolution**: Fixed.

{h}# 1.2 Review 2 is not mentioned

- **Kind**: missing output
- **Resolution**: Rejected.

{h} Review 2

- **Scope**: the changes of the latest resolve
- **Found**: nothing

{h} Review 3

- **Found**: nothing
"""


class FindingsTest(unittest.TestCase):

    def count(self, files):
        """The findings of the Task stage of an item with the given files, and what the script warns about."""
        with tempfile.TemporaryDirectory() as folder:
            for name, content in files.items():
                with open(os.path.join(folder, name), "w") as file:
                    file.write(content)
            warnings = io.StringIO()
            with contextlib.redirect_stderr(warnings):
                return metrics.document_findings(folder, "Task"), warnings.getvalue()

    def assert_record(self, files):
        findings, warnings = self.count(files)
        self.assertEqual(findings["reviews"], [["correctness", "missing output"], [], []])
        self.assertEqual(findings["resolutions"], {"fixed": 1, "rejected": 1})
        self.assertEqual(findings["iterations"], 2)
        self.assertFalse(findings["limit"])
        self.assertEqual(warnings, "")

    def test_findings_file(self):
        self.assert_record({"1-task.md": "# Task", "1-task-findings.md": "# Task Findings\n\n" + RECORD.format(h="##")})

    def test_findings_file_with_lower_headings(self):
        self.assert_record({"1-task.md": "# Task",
                            "1-task-findings.md": "# Task Findings\n\n## Findings\n\n" + RECORD.format(h="###")})

    def test_fields_of_a_review_without_bullets(self):
        record = RECORD.replace("- **Scope**", "**Scope**").replace("- **Found**", "**Found**")
        self.assert_record({"1-task.md": "# Task", "1-task-findings.md": "# Task Findings\n\n" + record.format(h="##")})

    def test_findings_from_another_source(self):
        for bullet in ("- ", ""):
            with self.subTest(bullet=bullet):
                record = f"# Task Findings\n\n## Review 1\n\n{bullet}**Source**: user\n\n### 1.1 A finding\n\n- **Kind**: correctness\n"
                findings, _ = self.count({"1-task.md": "# Task", "1-task-findings.md": record})
                self.assertEqual(findings["other"], 1)
                self.assertEqual(findings["iterations"], 0)

    def test_section_of_the_document(self):
        self.assert_record({"1-task.md": "# Task\n\n## Findings\n\n" + RECORD.format(h="###") + "\n## Decisions\n"})

    def test_findings_file_without_a_review_warns(self):
        findings, warnings = self.count({"1-task.md": "# Task", "1-task-findings.md": "# Task Findings\n\n- A finding\n"})
        self.assertEqual(findings["reviews"], [])
        self.assertIn("no review found", warnings)


if __name__ == "__main__":
    unittest.main()
