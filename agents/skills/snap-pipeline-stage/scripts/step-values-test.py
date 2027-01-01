#!/usr/bin/env python3
"""Tests which values `step-values.py` prints and the committed levels. Works in a temporary folder and changes nothing else.

Usage: step-values-test.py
"""

import contextlib
import glob
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.dont_write_bytecode = True
SCRIPT = os.path.join(os.path.dirname(os.path.realpath(__file__)), "step-values.py")
# Imported by path, since the name of the script is no module name.
specification = importlib.util.spec_from_file_location("step_values", SCRIPT)
step_values = importlib.util.module_from_spec(specification)
specification.loader.exec_module(step_values)

STAGES = ("task", "plan", "execution", "handover")
KINDS = ("work", "reviews")
LEVELS = os.path.join(os.path.dirname(SCRIPT), "..", "..", "..", "workflow", "pipeline", "levels")


class StepValuesTest(unittest.TestCase):

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = folder.name
        self.item = os.path.join(self.root, "todo", "item")
        patch = mock.patch.dict(os.environ, {"CLAUDE_EFFORT": "low"})
        patch.start()
        self.addCleanup(patch.stop)
        for name in ("CLAUDE_CODE_SUBAGENT_MODEL_FORCE", "CLAUDE_CODE_EFFORT_LEVEL", "CLAUDE_CODE_SUBAGENT_EFFORT"):
            os.environ.pop(name, None)

    def write(self, path, content):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as file:
            json.dump(content, file)

    def configure(self, folder=None, **plan):
        """Gives the item a file that sets values for the Plan stage."""
        self.write(os.path.join(folder or self.item, "step-values.json"), {"name": "test", "plan": {"iterations": 7, **plan}})

    def output(self, stage="plan"):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            step_values.run([self.item, stage])
        return output.getvalue().splitlines()

    def parameters(self):
        """The output from the parameters on."""
        return self.output()[3:]

    # MARK: - File

    def test_file_of_the_item(self):
        self.configure(work={"model": "sonnet", "effort": "max"})
        for stage in ("plan", "Plan"):
            self.assertEqual(self.output(stage), [
                "Level: `test`",
                "Limit of review iterations: 7",
                "Parameters of the Agent tool:",
                "- plan work: model `sonnet`, effort `max`",
                "- plan reviews: none",
            ])

    def test_item_without_a_file(self):
        default = os.path.join(self.root, "standard.json")
        self.write(default, {"name": "standard", "plan": {"iterations": 3}})
        with mock.patch.object(step_values, "DEFAULT", default):
            self.assertEqual(self.output()[:2], ["Level: `standard`", "Limit of review iterations: 3"])
            os.makedirs(self.item)
            self.assertEqual(self.output()[:2], ["Level: `standard`", "Limit of review iterations: 3"])

    def test_folder_moved_to_done(self):
        self.configure(os.path.join(self.root, "todo", "done", "item"))
        self.assertEqual(self.output()[0], "Level: `test`")
        self.item += "/"
        self.assertEqual(self.output()[0], "Level: `test`")

    def test_unknown_values_are_passed_on(self):
        self.configure(work={"model": "sonet", "effort": "foo"})
        self.assertIn("- plan work: model `sonet`, effort `foo`", self.parameters())

    # MARK: - Effort of the session

    def test_model_without_an_effort_gets_the_one_of_the_session(self):
        self.configure(work={"model": "haiku"})
        self.assertIn("- plan work: model `haiku`, effort `low`", self.parameters())
        for name, value in (("CLAUDE_CODE_SUBAGENT_EFFORT", "high"), ("CLAUDE_EFFORT", "")):
            with self.subTest(name=name), mock.patch.dict(os.environ, {name: value}):
                self.assertIn("- plan work: model `haiku`", self.parameters())

    def test_configured_effort_wins_over_the_variable_for_subagents(self):
        self.configure(work={"effort": "max"})
        with mock.patch.dict(os.environ, {"CLAUDE_CODE_SUBAGENT_EFFORT": "high"}):
            self.assertIn("- plan work: effort `max`", self.parameters())

    # MARK: - Variables that win

    def test_variable_wins_over_the_model(self):
        self.configure(work={"model": "haiku"})
        with mock.patch.dict(os.environ, {"CLAUDE_CODE_SUBAGENT_MODEL_FORCE": "1"}):
            self.assertEqual(self.parameters(), [
                "- plan work: none",
                "- plan reviews: none",
                "Note: CLAUDE_CODE_SUBAGENT_MODEL_FORCE wins over the model `haiku` of plan work.",
            ])

    def test_variable_wins_over_the_effort(self):
        self.configure(work={"model": "haiku"}, reviews={"effort": "high"})
        with mock.patch.dict(os.environ, {"CLAUDE_CODE_EFFORT_LEVEL": "medium"}):
            self.assertEqual(self.parameters(), [
                "- plan work: model `haiku`",
                "- plan reviews: none",
                "Note: CLAUDE_CODE_EFFORT_LEVEL wins over the effort `high` of plan reviews.",
            ])

    def test_variables_only_count_with_a_value_claude_code_accepts(self):
        self.configure(work={"model": "haiku"}, reviews={"effort": "high"})
        model, effort, both = "- plan work: model `haiku`", "- plan reviews: effort `high`", "- plan work: model `haiku`, effort `low`"
        efforts = ["low", "medium", "high", "xhigh", "max", "HIGH", " high "]
        cases = {
            # The variable, the values with an effect, the values without one, and the output with and without an effect.
            "CLAUDE_CODE_SUBAGENT_MODEL_FORCE": (["1", "true", "yes", "on", "TRUE", " 1 "], ["", "0", "false", "off", "foo"],
                                                 ["- plan work: none", effort], [both, effort]),
            "CLAUDE_CODE_EFFORT_LEVEL": ([*efforts, "auto", "unset"], ["", "foo"], [model, "- plan reviews: none"], [both, effort]),
            "CLAUDE_CODE_SUBAGENT_EFFORT": (efforts, ["", "foo", "auto", "unset"], [model, effort], [both, effort]),
        }
        for variable, (accepted, ignored, with_effect, without_effect) in cases.items():
            for value in accepted + ignored:
                with self.subTest(variable=variable, value=value), mock.patch.dict(os.environ, {variable: value}):
                    self.assertEqual(self.parameters()[:2], with_effect if value in accepted else without_effect)

    # MARK: - Levels

    def test_script_reads_the_level_of_its_checkout(self):
        """Through a link, as in `.claude/skills/` of a project."""
        script = os.path.join(self.root, "checkout", "agents", "skills", "snap-pipeline-stage", "scripts", "step-values.py")
        os.makedirs(os.path.dirname(script))
        shutil.copy(SCRIPT, script)
        link = os.path.join(self.root, "link")
        os.symlink(os.path.dirname(script), link)
        self.write(os.path.join(self.root, "checkout", "agents", "workflow", "pipeline", "levels", "standard.json"), {"name": "linked", "plan": {"iterations": 1}})
        result = subprocess.run([sys.executable, os.path.join(link, "step-values.py"), self.item, "plan"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0)
        self.assertIn("Level: `linked`", result.stdout)

    def test_committed_levels(self):
        paths = glob.glob(os.path.join(LEVELS, "*.json"))
        self.assertIn("standard.json", map(os.path.basename, paths))
        for path in paths:
            with self.subTest(path=path), open(path) as file:
                level = json.load(file)
                self.assertEqual(level["name"] + ".json", os.path.basename(path))
                self.assertTrue(level["when"].strip())
                self.assertEqual(set(level), {"name", "when", *STAGES})
                for stage in STAGES:
                    self.assertLessEqual(set(level[stage]), {"iterations", *KINDS})
                    self.assertGreaterEqual(level[stage]["iterations"], 1)
                    for kind in KINDS:
                        values = level[stage].get(kind, {})
                        self.assertLessEqual(set(values), {"model", "effort"})
                        self.assertIn(values.get("model"), (None, "sonnet", "opus", "haiku", "fable"))
                        self.assertIn(values.get("effort"), (None, "low", "medium", "high", "xhigh", "max"))


if __name__ == "__main__":
    unittest.main()
