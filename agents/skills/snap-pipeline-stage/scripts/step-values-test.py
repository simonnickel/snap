#!/usr/bin/env python3
"""Tests which values `step-values.py` prints, keeps and checks. Works in a temporary folder and changes nothing else.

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
                   mock.patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": self.root, "CLAUDE_EFFORT": "low"})]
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

    def transcript(self, model, effort, before=()):
        turn = {"type": "assistant", "message": {"model": model}, "effort": effort}
        lines = [{"type": "user", "message": {"content": "Reply"}}, *before, turn]
        self.write(os.path.join(self.root, "projects", "project", "session", "subagents", "agent-a1.jsonl"),
                   "\n".join(json.dumps(line) for line in lines))

    def output(self, *arguments):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            step_values.run([self.item, *arguments])
        return output.getvalue().splitlines()

    def assert_problem(self, arguments, *parts):
        with self.assertRaises(step_values.ValueProblem) as context:
            self.output(*arguments)
        for part in parts:
            self.assertIn(part, str(context.exception))

    # MARK: - Order

    def test_no_value(self):
        self.assertEqual(self.output("--trials"),
                         ["Parameters of the Agent tool:", *(NO_VALUE.format(*step) for step in EVERY_STEP), "To try out: nothing"])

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

    def test_keep_writes_the_order_of_the_stages(self):
        self.output("--keep", "--set", "plan.reviews.effort=high", "--set", "plan.work.effort=high", "--set", "plan.work.model=haiku", "--set", "task.work.effort=low")
        self.assertEqual(json.dumps(self.kept()), json.dumps(
            {"task": {"work": {"effort": "low"}}, "plan": {"work": {"model": "haiku", "effort": "high"}, "reviews": {"effort": "high"}}}))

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
        arguments = ("--stage", "plan", "--trials", "--set", "work.model=haiku")
        with mock.patch.dict(os.environ, {"CLAUDE_CODE_SUBAGENT_MODEL_FORCE": "1"}):
            self.assertEqual(self.output(*arguments)[1:], [
                "- plan work: none",
                "- plan reviews: none",
                "Note: CLAUDE_CODE_SUBAGENT_MODEL_FORCE wins over `plan.work.model=haiku` of --set.",
                "To try out: nothing",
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
            "Note: CLAUDE_CODE_EFFORT_LEVEL wins over `plan.reviews.effort=high` of --set.",
        ])

    # MARK: - Trials

    def test_trials_of_distinct_pairs(self):
        self.configure({"task": {"reviews": {"model": "haiku"}}, "plan": {"reviews": {"model": "haiku", "effort": "low"}},
                        "execution": {"work": {"effort": "low"}}})
        output = self.output("--trials")
        self.assertEqual(output[output.index("To try out:") + 1:], [
            # The effort of the Plan stage is set, so checking against it also covers the effort.
            "- model `haiku`, effort `low`: subagent type `Explore`, check with `--stage plan --check <agent-id> reviews`, "
            "used by task reviews, plan reviews",
            "- effort `low`: subagent type `general-purpose`, check with `--stage execution --check <agent-id> work`, "
            "used by execution work",
        ])
        output = self.output("--trials", "--stage", "execution", "--stage", "handover")
        self.assertEqual(len(output) - output.index("To try out:"), 2)

    # MARK: - Errors

    def test_unknown_values(self):
        for value in ("foo.work.model=haiku", "plan.foo.model=haiku", "plan.work.foo=haiku", "plan.work.model=foo",
                      "plan.work.model=claude-haiku-5-5", "plan.work.effort=foo", "plan.work.model=", "plan.work=haiku", "plan.work.model"):
            with self.subTest(value=value):
                self.assert_problem(["--keep", "--set", "task.work.model=haiku", "--set", value], value.split("=")[0], "--set")
                self.assertIsNone(self.kept())

    def test_unusable_files(self):
        contents = {"{": "cannot read", "[]": "cannot read", '{"plan": null}': "`plan`", '{"foo": {}}': "`foo`", '{"plan": {"foo": {}}}': "`plan.foo`",
                    '{"plan": {"work": {"foo": null}}}': "`plan.work.foo`", '{"plan": {"work": {"effort": 1}}}': "`plan.work.effort=1`",
                    '{"plan": {"work": {"model": "foo"}}}': "`plan.work.model=foo`"}
        for write, source in ((self.override, "the override"), (self.configure, "the configuration")):
            for content, part in contents.items():
                with self.subTest(source=source, content=content):
                    write(content)
                    self.assert_problem(["--keep", "--set", "task.work.model=haiku"], part, source)
            if write == self.override:
                os.remove(os.path.join(self.item, "step-values.json"))

    def test_override_that_cannot_be_written(self):
        os.rmdir(self.item)
        self.write(self.item, "a file in place of the folder")
        self.assert_problem(["--keep", "--set", "task.work.model=haiku"], "cannot write the override")

    def test_missing_configuration(self):
        os.remove(self.configuration)
        self.assert_problem([], "cannot read the configuration")

    def test_session_in_the_configuration(self):
        self.configure({"plan": {"work": {"model": "session"}}})
        self.assert_problem([], "`plan.work.model=session`", "the configuration")

    def test_set_names_the_stage_only_with_keep(self):
        self.assert_problem(["--stage", "plan", "--set", "plan.work.model=haiku"], "plan.work.model=haiku", "expected <work|reviews>")
        self.assert_problem(["--stage", "plan", "--keep", "--set", "work.model=haiku"], "work.model=haiku", "expected <task|plan|execution|handover>.<work|reviews>")
        for value in ("foo.model=haiku", "work.foo=haiku", "plan.model=haiku"):
            with self.subTest(value=value):
                self.assert_problem(["--stage", "plan", "--set", value], f"`--set {value}`", "expected <work|reviews>.<model|effort>=<value>")
        self.assert_problem(["--stage", "plan", "--set", "work.model=foo"], "plan.work.model=foo", "--set")

    def test_set_without_keep_needs_one_stage(self):
        for stages in ([], ["--stage", "plan", "--stage", "task"]):
            with self.subTest(stages=stages), contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                self.output(*stages, "--set", "work.model=haiku")

    # MARK: - Check of a subagent

    def check(self, *arguments, kind="reviews"):
        return self.output("--stage", "plan", *arguments, "--check", "a1", kind)

    def test_subagent_that_ran_as_set(self):
        self.configure({"plan": {"reviews": {"model": "haiku"}}})
        self.override({"plan": {"reviews": {"effort": "high"}}})
        self.transcript("claude-haiku-5-5", "high", before=[{"type": "assistant", "message": {"model": "<synthetic>"}}])
        self.assertIn("Ran as set", self.check()[0])

    def test_subagent_with_another_value(self):
        self.transcript("claude-sonnet-5-6", "medium")
        self.configure({"plan": {"reviews": {"model": "haiku"}}})
        self.assert_problem(["--stage", "plan", "--check", "a1", "reviews"], "plan.reviews.model=haiku", "the configuration", "claude-sonnet-5-6")
        self.configure({"plan": {"reviews": {"effort": "max"}}})
        self.assert_problem(["--stage", "plan", "--check", "a1", "reviews"], "plan.reviews.effort=max", "`medium`")
        self.assert_problem(["--stage", "plan", "--set", "reviews.effort=high", "--check", "a1", "reviews"], "plan.reviews.effort=high", "--set")

    def test_only_the_first_turn_counts(self):
        self.configure({"plan": {"reviews": {"model": "haiku"}}})
        self.transcript("claude-haiku-5-5", "low", before=[{"type": "assistant", "message": {"model": "claude-opus-5-6"}, "effort": "low"}])
        self.assert_problem(["--stage", "plan", "--check", "a1", "reviews"], "claude-opus-5-6")

    def test_only_set_values_are_checked(self):
        self.transcript("claude-sonnet-5-6", "medium")
        self.assertIn("Nothing to check", self.check()[0])
        # The effort `low` of the session is passed with the model, but not set.
        self.assertIn("Ran as set", self.check("--set", "reviews.model=sonnet")[0])
        self.assertIn("Nothing to check", self.check("--set", "reviews.model=haiku", kind="work")[0])
        with mock.patch.dict(os.environ, {"CLAUDE_CODE_EFFORT_LEVEL": "medium", "CLAUDE_CODE_SUBAGENT_MODEL_FORCE": "1"}):
            self.assertIn("Nothing to check", self.check("--set", "reviews.model=haiku", "--set", "reviews.effort=max")[0])

    def test_every_value_that_differs_is_named(self):
        self.transcript("claude-sonnet-5-6", "medium")
        self.configure({"plan": {"reviews": {"model": "haiku", "effort": "max"}}})
        self.assert_problem(["--stage", "plan", "--check", "a1", "reviews"], "plan.reviews.model=haiku", "plan.reviews.effort=max")

    def test_check_with_unfitting_arguments(self):
        check = ["--check", "a1", "reviews"]
        for arguments in (check, ["--stage", "plan", "--stage", "task", *check], ["--stage", "plan", "--check", "a1", "review"],
                          ["--stage", "plan", "--keep", *check], ["--stage", "plan", "--trials", *check]):
            with self.subTest(arguments=arguments), contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit):
                    self.output(*arguments)

    def test_missing_transcript_or_turn(self):
        self.configure({"plan": {"reviews": {"model": "haiku"}}})
        arguments = ["--stage", "plan", "--check", "a1", "reviews"]
        self.assert_problem(arguments, "no transcript")
        self.transcript("<synthetic>", None)
        self.assert_problem(arguments, "no turn")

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

        def call():
            return subprocess.run([sys.executable, os.path.join(link, "step-values.py"), self.item], capture_output=True, text=True)

        self.write(configuration, {"plan": {"work": {"effort": "high"}}})
        result = call()
        self.assertEqual(result.returncode, 0)
        self.assertIn("- plan work: effort `high`", result.stdout)
        self.write(configuration, {"plan": {"work": {"effort": "foo"}}})
        result = call()
        self.assertEqual(result.returncode, 1)
        self.assertIn("`plan.work.effort=foo`", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_committed_configuration_is_usable(self):
        with mock.patch.object(step_values, "CONFIGURATION", os.path.join(os.path.dirname(SCRIPT), "..", "..", "..", "workflow", "pipeline", "step-values.json")):
            self.output()


if __name__ == "__main__":
    unittest.main()
