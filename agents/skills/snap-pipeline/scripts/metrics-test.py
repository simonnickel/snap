#!/usr/bin/env python3
"""Tests how `metrics.py` counts the findings of a stage, splits the cost and marks a skipped stage. Works in a temporary folder and changes nothing else.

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


class PriceTest(unittest.TestCase):

    def test_price_by_model_and_kind(self):
        prices = {"model-a": (4.0, 0.2), "model-b": (1.0, 0.1)}
        expected = {"input": (4.0, 1.0), "cache_write_5m": (5.0, 1.25), "cache_write_1h": (8.0, 2.0), "cache_read": (0.2, 0.1), "output": (20.0, 5.0)}
        with mock.patch.object(metrics, "PRICES", prices):
            for kind, amounts in expected.items():
                turn = {**dict.fromkeys(expected, 0), kind: 1_000_000}
                for model, amount in zip(prices, amounts):
                    with self.subTest(kind=kind, model=model):
                        self.assertAlmostEqual(metrics.turn_cost(turn, model), amount)

    def test_unknown_model_counts_as_the_fallback_with_a_warning(self):
        turn = {"input": 1_000_000, "cache_write_5m": 0, "cache_write_1h": 0, "cache_read": 0, "output": 0}
        with mock.patch.object(metrics, "WARNINGS", []):
            self.assertEqual(metrics.turn_cost(turn, "unknown"), metrics.turn_cost(turn, metrics.FALLBACK_MODEL))
            self.assertIn("`unknown`", metrics.WARNINGS[0])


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
            content = file.read()
        # The rows of the tables of the cost, and the values above the summary.
        return dict(re.findall(r"^\| ([^|]+?) \| ([^|]+?) \|", content.split("## Cost")[1].split("##")[0], re.M)
                    + re.findall(r"^- \*\*(.+?)\*\*: (.*)$", content.split("## Summary")[0], re.M))

    def test_split_of_the_cost(self):
        fields = self.run_metrics("abc1234")
        self.assertEqual([fields[name] for name in ("Work", "Reviews", "Resolving", "Main session", "Start context", "Reloading")],
                         ["1.50 USD (75%)", "0.00 USD (0%)", "0.00 USD (0%)", "0.50 USD (25%)",
                          "100% of the cost", "0% of the cost"])
        self.assertEqual(fields["**Total**"], "2.00 USD")
        self.assertEqual(fields["Subagent start"], "300k tokens")
        self.assertEqual(fields["Main session context"], "100k tokens")
        self.assertEqual(fields["Claude Code"], "2.0.0")

    def test_values_are_below_their_column(self):
        findings = "".join(f"\n### 1.{number} A finding\n\n- **Kind**: wording\n- **Problem**: It is wrong.\n- **Resolution**: Fixed.\n" for number in range(1, 4))
        for name, content in (("1-task.md", "# Task\n"), ("1-task-findings.md", f"# Task Findings\n\n## Review 1\n\n- **Found**: 3\n{findings}\n## Review 2\n\n- **Found**: nothing\n")):
            with open(os.path.join(self.folder, name), "w") as file:
                file.write(content)
        self.run_metrics("abc1234")
        with open(os.path.join(self.folder, "metrics.md")) as file:
            content = file.read()

        def rows(heading, *columns):
            section = content.split(f"\n## {heading}\n")[1].split("\n## ")[0]
            lines = [[cell.strip() for cell in line[1:-1].split("|")] for line in section.splitlines() if line.startswith("|")]
            return [[row[lines[0].index(column)] for column in columns] for row in lines[2:]]

        self.assertEqual(rows("Summary", "Stage", "Cost", "Time", "Steps", "Iterations", "Findings", "Failed tool calls"), [
            ["Task", "1.50 USD (75%)", "2m 00s", "1", "2", "3", "0"],
            ["Main session", "0.50 USD (25%)", "–", "–", "–", "–", "0"],
            ["**Total**", "2.00 USD (100%)", "2m 00s", "1", "2", "3", "0"],
        ])
        self.assertEqual(rows("Steps", "Step", "Turns", "Cost", "Time"), [["make", "1", "1.50 USD (75%)", "2m 00s"], ["run", "1", "0.50 USD (25%)", "–"]])
        self.assertEqual(rows("Findings", "Stage", "From the user", "Repeats", "Kinds", "Resolutions"), [["Task", "0", "0", "wording 3", "fixed 3"]])

    def summary(self, documents):
        """The stages of the summary with their cost and steps, for an item with the given documents."""
        for name, content in documents.items():
            with open(os.path.join(self.folder, name), "w") as file:
                file.write(content)
        self.run_metrics("abc1234")
        with open(os.path.join(self.folder, "metrics.md")) as file:
            section = file.read().split("\n## Summary\n")[1].split("\n## ")[0]
        rows = [[cell.strip() for cell in line[1:-1].split("|")] for line in section.splitlines() if line.startswith("|")][2:]
        return [(row[0], row[1], row[3]) for row in rows if row[0] not in (metrics.MAIN, "**Total**")]

    def skipped_line(self, stage):
        """The line `step-values.py` prints for a stage that the level of the item skips."""
        script = os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "..", "snap-pipeline-stage", "scripts", "step-values.py")
        with open(os.path.join(self.folder, "step-values.json"), "w") as file:
            json.dump({"name": "short", stage: "skip"}, file)
        return subprocess.run([sys.executable, script, self.folder, stage], capture_output=True, text=True, check=True).stdout

    def test_skipped_stage(self):
        # The Task stage has a step from before it was skipped.
        self.assertEqual(self.summary({"1-task.md": "# Task: Idea\n\n" + self.skipped_line("task"),
                                       "2-plan.md": "# Plan: Idea\n\n" + self.skipped_line("plan"),
                                       "3-execution.md": "# Execution: Idea\n\n## Verification\n"}),
                         [("Task (skipped)", "1.50 USD (75%)", "1"), ("Plan (skipped)", "0.00 USD (0%)", "0"), ("Execution", "0.00 USD (0%)", "0")])

    def test_document_that_mentions_a_skipped_stage(self):
        line = self.skipped_line("plan")
        for content in (f"# Plan: Idea\n\n{line}\n## Steps\n", f"# Plan: Idea\n\n## Approach\n\n{line}", f"# Plan: Idea\n\nThe task was not made.\n\n{line}"):
            with self.subTest(content=content):
                self.assertIn("Plan", [stage for stage, *_ in self.summary({"2-plan.md": content})])

    def test_step_of_an_unknown_stage(self):
        step = {"type": "user", "timestamp": "2026-01-01T10:02:00Z", "message": {"content": "Pipeline step: idea, Plann, make"}}
        self.write(os.path.join(self.root, "transcripts", "project", "aaa", "subagents", "agent-2.jsonl"), [step, turn("p", write=300_000, minute=4)])
        with mock.patch.object(metrics, "WARNINGS", []):
            self.assertIn("Plann", [stage for stage, *_ in self.summary({})])

    def test_size_of_the_change(self):
        def git(*arguments):
            identity = ["-c", "user.name=Test", "-c", "user.email=test@example.com"]
            return subprocess.run(["git", "-C", package, *identity, *arguments], check=True, capture_output=True, text=True).stdout.strip()

        package = os.path.join(self.root, "package")
        git("init", "-q")
        git("commit", "-q", "--allow-empty", "-m", "Start")
        for path, lines in ((os.path.join(package, "code.txt"), 2), (os.path.join(self.folder, "1-task.md"), 3), (os.path.join(self.folder, "metrics.md"), 4)):
            with open(path, "w") as file:
                file.write("line\n" * lines)
        self.assertEqual(metrics.change_size(self.folder, git("rev-parse", "HEAD")), [
            "- **Change**:",
            "  - **Solution**: 1 files, +2 −0",
            "  - **Item documents**: 1 files, +3 −0, without `metrics.md`",
        ])
        self.assertEqual(metrics.change_size(self.folder, None), ["- **Change**: unknown, no start commit given"])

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
