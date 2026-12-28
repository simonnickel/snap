#!/usr/bin/env python3
"""Tests which values `step-values.py` prints and keeps. Works in a temporary folder and changes nothing else.

Usage: step-values-test.py
"""

import contextlib
import importlib.util
import io
import json
import os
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

NO_VALUE = "- {} {}: none"
EVERY_STEP = [(stage, kind) for stage in ("task", "plan", "execution", "handover") for kind in ("work", "reviews")]


class StepValuesTest(unittest.TestCase):

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = folder.name
        self.item = os.path.join(self.root, "todo", "item")
        os.makedirs(self.item)
        self.configuration = os.path.join(self.root, "configuration.json")
        self.configure({stage: {kind: {"model": None, "effort": None} for kind in ("work", "reviews")}
                        for stage in ("task", "plan", "execution", "handover")})
        patches = [mock.patch.object(step_values, "CONFIGURATION", self.configuration),
                   mock.patch.dict(os.environ, {"CLAUDE_EFFORT": "low"})]
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)
        for name in ("CLAUDE_CODE_SUBAGENT_MODEL_FORCE", "CLAUDE_CODE_EFFORT_LEVEL", "CLAUDE_CODE_SUBAGENT_EFFORT"):
            os.environ.pop(name, None)

    def write(self, path, content):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as file:
            file.write(content if isinstance(content, str) else json.dumps(content))

    def configure(self, content):
        self.write(self.configuration, content)

    def override(self, content, folder=None):
        self.write(os.path.join(folder or self.item, "step-values.json"), content)

    def kept(self, folder=None):
        path = os.path.join(folder or self.item, "step-values.json")
        if not os.path.exists(path):
            return None
        with open(path) as file:
            return json.load(file)

    def output(self, *arguments):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            step_values.run([self.item, *arguments])
        return output.getvalue().splitlines()

    # MARK: - Order

    def test_no_value(self):
        self.assertEqual(self.output(), ["Parameters of the Agent tool:", *(NO_VALUE.format(*step) for step in EVERY_STEP)])

    def test_each_layer_wins_over_the_next(self):
        self.configure({"plan": {"work": {"model": "haiku", "effort": "high"}, "reviews": {"model": "haiku", "effort": "high"}}})
        self.override({"plan": {"work": {"model": "sonnet"}, "reviews": {"effort": "max"}}})
        self.assertEqual(self.output("--stage", "plan", "--set", "work.model=opus"), [
            "Parameters of the Agent tool:",
            "- plan work: model `opus`, effort `high`",
            "- plan reviews: model `haiku`, effort `max`",
        ])

    def test_session_takes_back_a_value(self):
        self.configure({"plan": {"work": {"model": "haiku"}, "reviews": {"model": "haiku"}}})
        self.override({"plan": {"work": {"model": "session"}}})
        output = self.output("--stage", "plan", "--set", "reviews.model=session")
        self.assertEqual(output[1:], ["- plan work: none", "- plan reviews: none"])

    def test_null_of_the_override_is_not_set(self):
        self.configure({"plan": {"work": {"model": "haiku"}}})
        self.override({"plan": {"work": {"model": None}}})
        self.assertIn("- plan work: model `haiku`, effort `low`", self.output())

    def test_stage_in_upper_case(self):
        self.assertEqual(len(self.output("--stage", "Plan")), 3)

    # MARK: - Folder of the item

    def test_missing_folder(self):
        os.rmdir(self.item)
        self.assertIn("- task work: none", self.output())
        self.output("--keep", "--set", "task.work.model=haiku")
        self.assertEqual(self.kept(), {"task": {"work": {"model": "haiku"}}})

    def test_folder_moved_to_done(self):
        os.rmdir(self.item)
        done = os.path.join(self.root, "todo", "done", "item")
        self.override({"handover": {"reviews": {"model": "haiku"}}}, done)
        self.assertIn("- handover reviews: model `haiku`, effort `low`", self.output())
        self.output("--keep", "--set", "handover.reviews.model=sonnet")
        self.assertEqual(self.kept(done), {"handover": {"reviews": {"model": "sonnet"}}})
        self.assertFalse(os.path.exists(self.item))
        self.item += "/"
        self.assertIn("- handover reviews: model `sonnet`, effort `low`", self.output())

    def test_folder_moved_to_done_without_an_override(self):
        os.rmdir(self.item)
        done = os.path.join(self.root, "todo", "done", "item")
        os.makedirs(done)
        self.output("--keep", "--set", "handover.reviews.model=sonnet")
        self.assertEqual(self.kept(done), {"handover": {"reviews": {"model": "sonnet"}}})

    def test_both_folders_exist(self):
        done = os.path.join(self.root, "todo", "done", "item")
        os.makedirs(done)
        self.output("--keep", "--set", "plan.work.model=haiku")
        self.assertIsNone(self.kept(done))
        os.rename(os.path.join(self.item, "step-values.json"), os.path.join(done, "step-values.json"))
        self.assertIn("- plan work: model `haiku`, effort `low`", self.output())

    # MARK: - Keep

    def test_keep_merges_value_by_value(self):
        self.override({"plan": {"work": {"model": "haiku", "effort": "low"}}})
        self.output("--keep", "--set", "plan.work.model=session", "--set", "task.reviews.effort=high")
        self.assertEqual(self.kept(), {"task": {"reviews": {"effort": "high"}}, "plan": {"work": {"model": "session", "effort": "low"}}})

    def test_keep_takes_values_of_a_stage_it_does_not_print(self):
        output = self.output("--keep", "--stage", "plan", "--set", "task.work.effort=high")
        self.assertEqual(self.kept(), {"task": {"work": {"effort": "high"}}})
        self.assertEqual(output[1:], ["- plan work: none", "- plan reviews: none"])

    def test_nothing_is_kept_without_keep_or_values(self):
        self.output("--stage", "plan", "--set", "work.model=haiku")
        self.output("--keep")
        self.assertIsNone(self.kept())

    # MARK: - Effort of the session

    def test_model_without_an_effort_gets_the_one_of_the_session(self):
        arguments = ("--stage", "plan", "--set", "work.model=haiku")
        self.assertIn("- plan work: model `haiku`, effort `low`", self.output(*arguments))
        for name, value in (("CLAUDE_CODE_SUBAGENT_EFFORT", "high"), ("CLAUDE_EFFORT", "")):
            with self.subTest(name=name), mock.patch.dict(os.environ, {name: value}):
                self.assertIn("- plan work: model `haiku`", self.output(*arguments))

    def test_configured_effort_wins_over_the_variable_for_subagents(self):
        with mock.patch.dict(os.environ, {"CLAUDE_CODE_SUBAGENT_EFFORT": "high"}):
            self.assertIn("- plan work: effort `max`", self.output("--stage", "plan", "--set", "work.effort=max"))

    # MARK: - Variables that win

    def test_variable_wins_over_the_model(self):
        arguments = ("--stage", "plan", "--set", "work.model=haiku")
        with mock.patch.dict(os.environ, {"CLAUDE_CODE_SUBAGENT_MODEL_FORCE": "1"}):
            self.assertEqual(self.output(*arguments)[1:], [
                "- plan work: none",
                "- plan reviews: none",
                "Note: CLAUDE_CODE_SUBAGENT_MODEL_FORCE wins over `plan.work.model=haiku`.",
            ])

    def test_variables_only_count_with_a_value_claude_code_accepts(self):
        arguments = ("--stage", "plan", "--set", "work.model=haiku", "--set", "reviews.effort=high")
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
                    self.assertEqual(self.output(*arguments)[1:3], with_effect if value in accepted else without_effect)

    def test_variable_wins_over_the_effort(self):
        with mock.patch.dict(os.environ, {"CLAUDE_CODE_EFFORT_LEVEL": "medium"}):
            output = self.output("--stage", "plan", "--set", "work.model=haiku", "--set", "reviews.effort=high")
        self.assertEqual(output[1:], [
            "- plan work: model `haiku`",
            "- plan reviews: none",
            "Note: CLAUDE_CODE_EFFORT_LEVEL wins over `plan.reviews.effort=high`.",
        ])

    # MARK: - Unusable values

    def test_unknown_values_are_passed_on(self):
        self.configure({"plan": {"work": {"effort": "foo"}}, "foo": {}})
        self.assertIn("- plan work: model `sonet`, effort `foo`", self.output("--keep", "--set", "plan.work.model=sonet"))
        self.assertEqual(self.kept(), {"plan": {"work": {"model": "sonet"}}})

    def test_missing_configuration(self):
        os.remove(self.configuration)
        self.assertIn("- plan work: effort `high`", self.output("--keep", "--set", "plan.work.effort=high"))

    def test_nothing_is_kept_when_a_value_cannot_be_read(self):
        with self.assertRaises(ValueError):
            self.output("--keep", "--set", "task.work.model=haiku", "--set", "plan.work.model")
        self.assertIsNone(self.kept())

    def test_set_without_keep_needs_one_stage(self):
        for stages in ([], ["--stage", "plan", "--stage", "task"]):
            with self.subTest(stages=stages), contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                self.output(*stages, "--set", "work.model=haiku")

    # MARK: - Script

    def test_script_reads_the_configuration_of_its_checkout(self):
        """Through a link, as in `.claude/skills/` of a project."""
        checkout = os.path.join(self.root, "checkout")
        script = os.path.join(checkout, "agents", "skills", "snap-pipeline-stage", "scripts", "step-values.py")
        with open(SCRIPT) as file:
            self.write(script, file.read())
        configuration = os.path.join(checkout, "agents", "workflow", "pipeline", "step-values.json")
        link = os.path.join(self.root, "link")
        os.symlink(os.path.dirname(script), link)

        self.write(configuration, {"plan": {"work": {"effort": "high"}}})
        result = subprocess.run([sys.executable, os.path.join(link, "step-values.py"), self.item], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0)
        self.assertIn("- plan work: effort `high`", result.stdout)

    def test_committed_configuration_can_be_read(self):
        with mock.patch.object(step_values, "CONFIGURATION", os.path.join(os.path.dirname(SCRIPT), "..", "..", "..", "workflow", "pipeline", "step-values.json")):
            self.output()


if __name__ == "__main__":
    unittest.main()
