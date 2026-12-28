#!/usr/bin/env python3
"""Tests how `metrics.py` counts the findings of a stage and splits the cost. Works in a temporary folder and changes nothing else.

Usage: metrics-test.py
"""

import contextlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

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
                self.assertEqual(findings["user"], 1)
                findings, _ = self.count({"1-task.md": "# Task", "1-task-findings.md": record.replace("user", "agent")})
                self.assertEqual((findings["other"], findings["user"]), (1, 0))
                self.assertEqual(findings["iterations"], 0)

    def test_section_of_the_document(self):
        self.assert_record({"1-task.md": "# Task\n\n## Findings\n\n" + RECORD.format(h="###") + "\n## Decisions\n"})

    def test_findings_file_without_a_review_warns(self):
        findings, warnings = self.count({"1-task.md": "# Task", "1-task-findings.md": "# Task Findings\n\n- A finding\n"})
        self.assertEqual(findings["reviews"], [])
        self.assertIn("no review found", warnings)


MODEL = "claude-opus-5-6"


def turn(name, write=0, read=0, output=0, minute=0):
    return {"type": "assistant", "timestamp": f"2026-01-01T10:{minute:02}:00Z", "version": "2.0.0", "effort": "medium",
            "message": {"id": name, "model": MODEL, "content": [],
                        "usage": {"cache_creation_input_tokens": write, "cache_read_input_tokens": read, "output_tokens": output}}}


def price(write=0, read=0):
    return metrics.turn_cost({"input": 0, "cache_write_5m": write, "cache_write_1h": 0, "cache_read": read, "output": 0}, MODEL)


class ContextCostTest(unittest.TestCase):

    def usage(self, *turns):
        usage, transcript = metrics.new_usage(), metrics.Transcript()
        for entry in turns:
            metrics.add_turn(usage, entry, transcript)
        return usage

    def test_start_context_is_read_again(self):
        # The second turn reads the start and adds as much. The third one reads both, half of it the start.
        usage = self.usage(turn("a", write=1000), turn("b", write=1000, read=1000, output=50), turn("c", read=2000))
        self.assertAlmostEqual(usage["start_cost"], price(write=1000) + price(read=1000) + price(read=1000))
        self.assertAlmostEqual(usage["reload_cost"], 0)

    def test_context_is_written_again(self):
        # Without a cache left, the second turn writes the start again and 500 new tokens.
        usage = self.usage(turn("a", write=1000), turn("b", write=1500))
        self.assertAlmostEqual(usage["start_cost"], price(write=1000) + price(write=1000))
        self.assertAlmostEqual(usage["reload_cost"], price(write=1000))

    def test_turn_without_tokens(self):
        usage = self.usage(turn("a", write=1000), turn("b"), turn("c", write=1000, read=1000))
        self.assertAlmostEqual(usage["start_cost"], price(write=1000) + price(read=1000))


class PipelineCommitTest(unittest.TestCase):

    def test_only_a_change_of_the_instructions_counts(self):
        with tempfile.TemporaryDirectory() as root:
            def git(*arguments):
                command = ["git", "-C", root, "-c", "user.name=Test", "-c", "user.email=test@example.com", "-c", "commit.gpgsign=false"]
                return subprocess.run([*command, *arguments], capture_output=True, text=True, check=True).stdout.strip()

            def commit(path):
                os.makedirs(os.path.join(root, os.path.dirname(path)), exist_ok=True)
                with open(os.path.join(root, path), "w") as file:
                    file.write(path)
                git("add", ".")
                git("commit", "-m", path)
                return git("rev-parse", "--short", "HEAD")

            git("init")
            folder = os.path.join(root, "agents", "skills")
            for path in ("agents/skills/a.md", "docs/conventions/a.md", "docs/documentation.md"):
                changed = commit(path)
                self.assertEqual(metrics.pipeline_commit(folder), changed)
            for path in ("docs/todo/ideas.md", "agents/setup/a.sh"):
                commit(path)
                self.assertEqual(metrics.pipeline_commit(folder), changed)


class FileTest(unittest.TestCase):

    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.root = os.path.realpath(root.name)
        subagents = os.path.join(self.root, "transcripts", "project", "aaa", "subagents")
        os.makedirs(subagents)
        call = turn("m", write=100_000, minute=1)
        call["message"]["content"] = [{"type": "tool_use", "id": "1", "name": "Bash", "input": {"command": "ls idea"}}]
        step = {"type": "user", "timestamp": "2026-01-01T10:02:00Z", "message": {"content": "Pipeline step: idea, Task, make"}}
        self.write(os.path.join(self.root, "transcripts", "project", "aaa.jsonl"), [call])
        self.write(os.path.join(subagents, "agent-1.jsonl"), [step, turn("s", write=300_000, minute=4)])
        self.folder = os.path.join(self.root, "package", "docs", "todo", "done", "idea")
        os.makedirs(self.folder)

    def write(self, path, entries):
        with open(path, "w") as file:
            file.writelines(json.dumps(entry) + "\n" for entry in entries)

    def run_metrics(self, commit, *arguments):
        with (mock.patch.object(metrics, "transcripts_root", lambda: os.path.join(self.root, "transcripts")),
              mock.patch.object(metrics, "pipeline_commit", lambda: commit),
              mock.patch.object(sys, "argv", ["metrics.py", self.folder, "--session", "aaa", *arguments]),
              contextlib.redirect_stdout(io.StringIO())):
            metrics.main()
        with open(os.path.join(self.folder, "metrics.md")) as file:
            return dict(re.findall(r"^- \*\*(.+?)\*\*: (.*)$", file.read(), re.M))

    def test_split_of_the_cost(self):
        fields = self.run_metrics("abc1234")
        self.assertTrue(fields["Cost by step"].startswith("work 75%, reviews 0%, resolving 0%, main session 25%."))
        self.assertTrue(fields["Price"].startswith(f"{metrics.dollars(price(write=400_000)):.2f} USD"))
        self.assertTrue(fields["Start context"].startswith("100% "))
        self.assertTrue(fields["Reloading"].startswith("0% "))
        self.assertEqual(fields["Claude Code"], "2.0.0")

    def test_commit_of_the_pipeline_is_kept_from_the_start_of_the_run(self):
        self.run_metrics("abc1234")
        self.assertIn("`abc1234`", self.run_metrics("def5678")["Pipeline"])
        self.assertIn("`def5678`", self.run_metrics("def5678", "--begin", "now")["Pipeline"])

    def test_commit_of_the_pipeline_is_unknown_for_an_older_file(self):
        with open(os.path.join(self.folder, "metrics.md"), "w") as file:
            file.write("# Metrics: idea\n")
        self.assertEqual(self.run_metrics("def5678")["Pipeline"], "–")


if __name__ == "__main__":
    unittest.main()
