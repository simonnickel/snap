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
        patch = mock.patch.dict(os.environ)
        patch.start()
        self.addCleanup(patch.stop)
        for name in ("CLAUDE_CODE_SUBAGENT_MODEL_FORCE", "CLAUDE_CODE_EFFORT_LEVEL"):
            os.environ.pop(name, None)

    def write(self, path, content):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as file:
            json.dump(content, file)

    def level(self, name, iterations):
        """A level with only the Plan stage."""
        return {"name": name, "plan": {"work": {"model": "haiku", "effort": "max"}, "reviews": {"model": "sonnet", "effort": "high"}, "iterations": iterations}}

    def configure(self, folder=None):
        self.write(os.path.join(folder or self.item, "step-values.json"), self.level("test", 7))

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
        self.configure()
        for stage in ("plan", "Plan"):
            self.assertEqual(self.output(stage), [
                "Level: `test`",
                "Limit of review iterations: 7",
                "Parameters of the Agent tool:",
                "- plan work: model `haiku`, effort `max`",
                "- plan reviews: model `sonnet`, effort `high`",
            ])

    def test_item_without_a_file(self):
        default = os.path.join(self.root, "standard.json")
        self.write(default, self.level("standard", 3))
        with mock.patch.object(step_values, "DEFAULT", default):
            self.assertEqual(self.output()[:2], ["Level: `standard`", "Limit of review iterations: 3"])
            os.makedirs(self.item)
            self.assertEqual(self.output()[:2], ["Level: `standard`", "Limit of review iterations: 3"])

    def test_folder_moved_to_done(self):
        self.configure(os.path.join(self.root, "todo", "done", "item"))
        self.assertEqual(self.output()[0], "Level: `test`")
        self.item += "/"
        self.assertEqual(self.output()[0], "Level: `test`")

    # MARK: - Skipped stages

    def test_skipped_stage(self):
        values = self.level("test", 7)["plan"]
        for skipped in STAGES:
            self.write(os.path.join(self.item, "step-values.json"), {"name": "short", **dict.fromkeys(STAGES, values), skipped: "skip"})
            for stage in STAGES:
                with self.subTest(skipped=skipped, stage=stage):
                    if stage == skipped:
                        self.assertEqual(self.output(stage), ["Skipped by the level `short`."])
                    else:
                        self.assertEqual(self.output(stage)[:2], ["Level: `short`", "Limit of review iterations: 7"])

    def test_stage_is_not_skipped_by_mistake(self):
        for values in ({}, {"plan": "skipped"}, {"plan": None}):
            self.write(os.path.join(self.item, "step-values.json"), {"name": "short", **values})
            with self.subTest(values=values), self.assertRaises((KeyError, TypeError)):
                self.output()

    # MARK: - Variables that win

    def test_variable_wins_over_the_model(self):
        self.configure()
        with mock.patch.dict(os.environ, {"CLAUDE_CODE_SUBAGENT_MODEL_FORCE": "1"}):
            self.assertEqual(self.parameters(), [
                "- plan work: effort `max`",
                "- plan reviews: effort `high`",
                "Note: CLAUDE_CODE_SUBAGENT_MODEL_FORCE wins over the model `haiku` of plan work.",
                "Note: CLAUDE_CODE_SUBAGENT_MODEL_FORCE wins over the model `sonnet` of plan reviews.",
            ])

    def test_variable_wins_over_the_effort(self):
        self.configure()
        with mock.patch.dict(os.environ, {"CLAUDE_CODE_EFFORT_LEVEL": "medium"}):
            self.assertEqual(self.parameters(), [
                "- plan work: model `haiku`",
                "- plan reviews: model `sonnet`",
                "Note: CLAUDE_CODE_EFFORT_LEVEL wins over the effort `max` of plan work.",
                "Note: CLAUDE_CODE_EFFORT_LEVEL wins over the effort `high` of plan reviews.",
            ])

    def test_variables_only_count_with_a_value_claude_code_accepts(self):
        self.configure()
        cases = {
            # The variable, the values with an effect, the values without one, and the output with an effect.
            "CLAUDE_CODE_SUBAGENT_MODEL_FORCE": (["1", "true", "yes", "on", "TRUE", " 1 "], ["", "0", "false", "off", "foo"], "- plan work: effort `max`"),
            "CLAUDE_CODE_EFFORT_LEVEL": (["low", "medium", "high", "xhigh", "max", "auto", "unset", "HIGH", " high "], ["", "foo"], "- plan work: model `haiku`"),
        }
        for variable, (accepted, ignored, with_effect) in cases.items():
            for value in accepted + ignored:
                with self.subTest(variable=variable, value=value), mock.patch.dict(os.environ, {variable: value}):
                    self.assertEqual(self.parameters()[0], with_effect if value in accepted else "- plan work: model `haiku`, effort `max`")

    # MARK: - Levels

    def test_script_reads_the_level_of_its_checkout(self):
        """Through a link, as in `.claude/skills/` of a project."""
        script = os.path.join(self.root, "checkout", "agents", "skills", "snap-pipeline-stage", "scripts", "step-values.py")
        os.makedirs(os.path.dirname(script))
        shutil.copy(SCRIPT, script)
        link = os.path.join(self.root, "link")
        os.symlink(os.path.dirname(script), link)
        self.write(os.path.join(self.root, "checkout", "agents", "workflow", "pipeline", "levels", "standard.json"), self.level("linked", 1))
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
                    if level[stage] == "skip":
                        continue
                    self.assertIsInstance(level[stage], dict)
                    self.assertEqual(set(level[stage]), {*KINDS, "iterations"})
                    self.assertGreaterEqual(level[stage]["iterations"], 1)
                    for kind in KINDS:
                        values = level[stage][kind]
                        self.assertEqual(set(values), {"model", "effort"})
                        self.assertIn(values["model"], ("sonnet", "opus", "haiku", "fable"))
                        self.assertIn(values["effort"], ("low", "medium", "high", "xhigh", "max"))


if __name__ == "__main__":
    unittest.main()
