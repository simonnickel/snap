#!/usr/bin/env python3
"""Tests which values `step-values.py` prints and keeps, and the committed levels. Works in a temporary folder and changes nothing else.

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

STAGES = ("task", "plan", "execution", "handover")
KINDS = ("work", "reviews")
NO_VALUE = "- {} {}: none"


def level(values=None, iterations=1):
    """A complete level that sets only the given values."""
    values = values or {}
    return {"when": "For a test.", **{
        stage: {"iterations": iterations, **{kind: {"model": None, "effort": None, **values.get(stage, {}).get(kind, {})} for kind in KINDS}}
        for stage in STAGES}}


class StepValuesTest(unittest.TestCase):

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = folder.name
        self.item = os.path.join(self.root, "todo", "item")
        os.makedirs(self.item)
        self.levels = os.path.join(self.root, "levels")
        self.configure()
        patches = [mock.patch.object(step_values, "LEVELS", self.levels),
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

    def configure(self, values=None, name="standard", iterations=1):
        self.write(os.path.join(self.levels, name + ".json"), level(values, iterations))

    def keep(self, content, folder=None):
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

    def parameters(self, *arguments):
        """The output from the parameters on."""
        output = self.output(*arguments)
        return output[output.index("Parameters of the Agent tool:") + 1:]

    def error(self, *arguments):
        """What a call that fails reports."""
        error = io.StringIO()
        with contextlib.redirect_stderr(error), self.assertRaises(SystemExit) as raised:
            self.output(*arguments)
        self.assertNotIn(raised.exception.code, (None, 0))
        return error.getvalue() + str(raised.exception.code)

    # MARK: - Order

    def test_no_value(self):
        self.assertEqual(self.parameters(), [NO_VALUE.format(stage, kind) for stage in STAGES for kind in KINDS])

    def test_each_layer_wins_over_the_next(self):
        self.configure({"plan": {"work": {"model": "haiku", "effort": "high"}, "reviews": {"model": "haiku", "effort": "high"}}})
        self.keep({"plan": {"work": {"model": "sonnet"}, "reviews": {"effort": "max"}}})
        self.assertEqual(self.parameters("--stage", "plan", "--set", "work.model=opus"), [
            "- plan work: model `opus`, effort `high`",
            "- plan reviews: model `haiku`, effort `max`",
        ])

    def test_session_takes_back_a_value(self):
        self.configure({"plan": {"work": {"model": "haiku"}, "reviews": {"model": "haiku"}}})
        self.keep({"plan": {"work": {"model": "session"}}})
        output = self.parameters("--stage", "plan", "--set", "reviews.model=session")
        self.assertEqual(output, ["- plan work: none", "- plan reviews: none"])

    def test_null_of_the_override_is_not_set(self):
        self.configure({"plan": {"work": {"model": "haiku"}}})
        self.keep({"plan": {"work": {"model": None}}})
        self.assertIn("- plan work: model `haiku`, effort `low`", self.output())

    def test_stage_in_upper_case(self):
        self.assertEqual(self.parameters("--stage", "Plan"), ["- plan work: none", "- plan reviews: none"])

    # MARK: - Level

    def test_level_of_the_item(self):
        self.configure({"plan": {"work": {"effort": "low"}}}, iterations=2)
        self.configure({"plan": {"work": {"effort": "high"}}}, name="light", iterations=7)
        self.assertEqual(self.output("--stage", "plan"), [
            "Level: `standard`, the default, since the item has none that can be used",
            "Limit of review iterations:",
            "- plan: 2",
            "Parameters of the Agent tool:",
            "- plan work: effort `low`",
            "- plan reviews: none",
        ])
        self.keep({"level": "light", "plan": {"reviews": {"effort": "max"}}})
        self.assertEqual(self.output("--stage", "plan"), [
            "Level: `light`, kept with the item",
            "Limit of review iterations:",
            "- plan: 7",
            "Parameters of the Agent tool:",
            "- plan work: effort `high`",
            "- plan reviews: effort `max`",
        ])

    def test_limit_of_each_stage(self):
        content = level()
        for iterations, stage in enumerate(STAGES, 1):
            content[stage]["iterations"] = iterations
        self.write(os.path.join(self.levels, "standard.json"), content)
        self.assertEqual(self.output()[1:6], ["Limit of review iterations:", "- task: 1", "- plan: 2", "- execution: 3", "- handover: 4"])

    def test_keep_a_level(self):
        self.configure(name="light")
        self.assertEqual(self.output("--keep", "--level", "standard")[0], "Level: `standard`, kept with the item")
        self.assertEqual(self.kept(), {"level": "standard"})
        self.output("--keep", "--set", "plan.work.model=haiku")
        self.assertEqual(self.kept(), {"level": "standard", "plan": {"work": {"model": "haiku"}}})
        self.assertEqual(self.output("--keep", "--level", "light")[0], "Level: `light`, kept with the item")
        self.assertEqual(self.kept(), {"level": "light", "plan": {"work": {"model": "haiku"}}})

    def test_unknown_level_is_left_out(self):
        self.configure(name="light")
        self.write(os.path.join(self.levels, "notes.md"), "No level.")
        for name in ("foo", "", "../levels/light"):
            with self.subTest(name=name):
                self.keep({"level": "light"})
                output = self.output("--keep", "--level", name, "--set", "plan.work.model=haiku")
                self.assertEqual(output[0], "Level: `light`, kept with the item")
                self.assertEqual(output[-1], f"Note: `--level {name}` is left out, since the level cannot be used: it is none of `light`, `standard`")
                self.assertEqual(self.kept(), {"level": "light", "plan": {"work": {"model": "haiku"}}})

    def test_level_needs_keep(self):
        self.assertIn("--level needs --keep", self.error("--level", "standard"))

    def test_kept_level_without_a_file(self):
        self.configure({"plan": {"work": {"effort": "low"}}}, iterations=3)
        self.keep({"level": "foo", "plan": {"reviews": {"effort": "max"}}})
        self.assertEqual(self.output("--stage", "plan"), [
            "Level: `standard`, the default, since the item has none that can be used",
            "Limit of review iterations:",
            "- plan: 3",
            "Parameters of the Agent tool:",
            "- plan work: effort `low`",
            "- plan reviews: effort `max`",
            "Note: The level `foo` kept with the item cannot be used, so `standard` applies: it is none of `standard`",
        ])

    def test_level_that_cannot_be_read(self):
        self.configure(iterations=3)
        without_a_stage, without_iterations = level(), level()
        del without_a_stage["task"]
        del without_iterations["plan"]["iterations"]
        for content in ("{", "[]", without_a_stage, without_iterations, {**level(), "plan": {"iterations": 1, "work": "haiku"}}):
            with self.subTest(content=content):
                self.write(os.path.join(self.levels, "broken.json"), content)
                self.keep({"plan": {"work": {"effort": "max"}}})
                self.assertRegex(self.output("--keep", "--level", "broken")[-1], "^Note: `--level broken` is left out, since the level cannot be used: ")
                self.assertEqual(self.kept(), {"plan": {"work": {"effort": "max"}}})
                self.keep({"level": "broken", "plan": {"work": {"effort": "max"}}})
                output = self.output("--stage", "plan")
                self.assertEqual(output[2], "- plan: 3")
                self.assertEqual(output[4], "- plan work: effort `max`")
                self.assertRegex(output[-1], "^Note: The level `broken` kept with the item cannot be used, so `standard` applies: ")

    # MARK: - Folder of the item

    def test_missing_folder(self):
        os.rmdir(self.item)
        self.assertIn("- task work: none", self.output())
        self.output("--keep", "--set", "task.work.model=haiku")
        self.assertEqual(self.kept(), {"task": {"work": {"model": "haiku"}}})

    def test_folder_moved_to_done(self):
        os.rmdir(self.item)
        done = os.path.join(self.root, "todo", "done", "item")
        self.keep({"handover": {"reviews": {"model": "haiku"}}}, done)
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
        self.keep({"plan": {"work": {"model": "haiku", "effort": "low"}}})
        self.output("--keep", "--set", "plan.work.model=session", "--set", "task.reviews.effort=high")
        self.assertEqual(self.kept(), {"task": {"reviews": {"effort": "high"}}, "plan": {"work": {"model": "session", "effort": "low"}}})

    def test_keep_takes_values_of_a_stage_it_does_not_print(self):
        output = self.parameters("--keep", "--stage", "plan", "--set", "task.work.effort=high")
        self.assertEqual(self.kept(), {"task": {"work": {"effort": "high"}}})
        self.assertEqual(output, ["- plan work: none", "- plan reviews: none"])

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
            self.assertEqual(self.parameters(*arguments), [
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
                    self.assertEqual(self.parameters(*arguments)[:2], with_effect if value in accepted else without_effect)

    def test_variable_wins_over_the_effort(self):
        with mock.patch.dict(os.environ, {"CLAUDE_CODE_EFFORT_LEVEL": "medium"}):
            output = self.parameters("--stage", "plan", "--set", "work.model=haiku", "--set", "reviews.effort=high")
        self.assertEqual(output, [
            "- plan work: model `haiku`",
            "- plan reviews: none",
            "Note: CLAUDE_CODE_EFFORT_LEVEL wins over `plan.reviews.effort=high`.",
        ])

    # MARK: - Unusable values

    def test_unknown_values_are_passed_on(self):
        self.configure({"plan": {"work": {"effort": "foo"}}})
        self.assertIn("- plan work: model `sonet`, effort `foo`", self.output("--keep", "--set", "plan.work.model=sonet"))
        self.assertEqual(self.kept(), {"plan": {"work": {"model": "sonet"}}})

    def test_set_that_cannot_be_read_is_left_out(self):
        for value in ("plan.work.model", "plan.work.model=", "plan.work=haiku", "work.model=haiku", "foo.work.model=haiku",
                      "plan.foo.model=haiku", "plan.work.foo=haiku", "plan.work.model.foo=haiku", ""):
            with self.subTest(value=value):
                self.keep({})
                output = self.output("--keep", "--set", value, "--set", "task.work.effort=high")
                self.assertEqual(self.kept(), {"task": {"work": {"effort": "high"}}})
                self.assertEqual(output[-1], f"Note: `--set {value}` is left out, since it is not `<stage>.<work|reviews>.<model|effort>=<value>`.")

    def test_set_of_a_stage_that_cannot_be_read_is_left_out(self):
        self.configure(name="light", iterations=5)
        self.keep({"level": "light"})
        for value in ("work.model", "plan.work.model=haiku"):
            with self.subTest(value=value):
                self.assertEqual(self.output("--stage", "plan", "--set", value, "--set", "reviews.effort=max"), [
                    "Level: `light`, kept with the item",
                    "Limit of review iterations:",
                    "- plan: 5",
                    "Parameters of the Agent tool:",
                    "- plan work: none",
                    "- plan reviews: effort `max`",
                    f"Note: `--set {value}` is left out, since it is not `<work|reviews>.<model|effort>=<value>`.",
                ])

    def test_set_without_an_argument_is_left_out(self):
        for arguments in (["--set", "--stage", "plan"], ["--stage", "plan", "--set"]):
            with self.subTest(arguments=arguments):
                output = self.output(*arguments)
                self.assertEqual(output[2], "- plan: 1")
                self.assertRegex(output[-1], "^Note: `--set ` is left out")

    def test_item_file_that_cannot_be_opened(self):
        os.makedirs(os.path.join(self.item, "step-values.json"))
        output = self.output("--stage", "plan")
        self.assertEqual(output[0], "Level: `standard`, the default, since the item has none that can be used")
        self.assertRegex(output[-1], "^Note: .*step-values.json cannot be read: ")

    def test_nothing_is_written_when_every_value_is_left_out(self):
        self.output("--keep", "--level", "foo", "--set", "plan.work.model")
        self.assertIsNone(self.kept())

    def test_item_file_that_cannot_be_read(self):
        self.configure({"plan": {"work": {"effort": "max"}}}, iterations=4)
        for content in ("{", "[]", '{"plan": "haiku"}', '{"plan": {"work": "haiku"}}', '{"level": 1}', '{"level": null}'):
            with self.subTest(content=content):
                self.keep(content)
                output = self.output("--stage", "plan", "--set", "reviews.effort=high")
                self.assertEqual(output[:-1], [
                    "Level: `standard`, the default, since the item has none that can be used",
                    "Limit of review iterations:",
                    "- plan: 4",
                    "Parameters of the Agent tool:",
                    "- plan work: effort `max`",
                    "- plan reviews: effort `high`",
                ])
                self.assertRegex(output[-1], "^Note: .*step-values.json cannot be read: ")
                for arguments in (["--level", "standard"], ["--set", "plan.work.model=haiku"]):
                    self.assertIn("nothing is kept", self.error("--keep", *arguments))
                with open(os.path.join(self.item, "step-values.json")) as file:
                    self.assertEqual(file.read(), content)

    def test_set_without_keep_needs_one_stage(self):
        for stages in ([], ["--stage", "plan", "--stage", "task"]):
            with self.subTest(stages=stages), contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                self.output(*stages, "--set", "work.model=haiku")

    # MARK: - Script

    def test_script_reads_the_levels_of_its_checkout(self):
        """Through a link, as in `.claude/skills/` of a project."""
        checkout = os.path.join(self.root, "checkout")
        script = os.path.join(checkout, "agents", "skills", "snap-pipeline-stage", "scripts", "step-values.py")
        with open(SCRIPT) as file:
            self.write(script, file.read())
        link = os.path.join(self.root, "link")
        os.symlink(os.path.dirname(script), link)

        self.write(os.path.join(checkout, "agents", "workflow", "pipeline", "levels", "standard.json"), level({"plan": {"work": {"effort": "high"}}}))
        result = subprocess.run([sys.executable, os.path.join(link, "step-values.py"), self.item], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0)
        self.assertIn("- plan work: effort `high`", result.stdout)

    def test_committed_levels(self):
        folder = os.path.join(os.path.dirname(SCRIPT), "..", "..", "..", "workflow", "pipeline", "levels")
        with mock.patch.object(step_values, "LEVELS", folder):
            names = step_values.level_names()
        self.assertIn("standard", names)
        for name in names:
            with self.subTest(name=name):
                with open(os.path.join(folder, name + ".json")) as file:
                    content = json.load(file)
                self.assertTrue(content["when"].strip())
                self.assertEqual(set(content), {"when", *STAGES})
                for stage in STAGES:
                    self.assertEqual(set(content[stage]), {"iterations", *KINDS})
                    self.assertIsInstance(content[stage]["iterations"], int)
                    self.assertGreaterEqual(content[stage]["iterations"], 1)
                    for kind in KINDS:
                        self.assertEqual(set(content[stage][kind]), {"model", "effort"})
                        self.assertIn(content[stage][kind]["model"], (None, "session", "sonnet", "opus", "haiku", "fable"))
                        self.assertIn(content[stage][kind]["effort"], (None, "session", "low", "medium", "high", "xhigh", "max"))


if __name__ == "__main__":
    unittest.main()
