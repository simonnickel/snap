#!/usr/bin/env python3
"""Prints the model and the effort the subagents of a pipeline stage are started with, or checks what one ran with.

Usage: step-values.py <item-folder> [--stage <stage> ...] [--set <value> ...] [--keep] [--trials]
       step-values.py <item-folder> --stage <stage> [--set <value> ...] --check <agent-id> <work|reviews>

Run by the skills snap-pipeline and snap-pipeline-stage. The configuration, the override of an item and what applies when
are described in snap/agents/workflow/pipeline/step-values.md. The configuration is read from the checkout of this script.

  <item-folder>    The folder of the item, which can be missing for a new item. One that moved to done/ is found there.
  --stage <stage>  Limits the output to a stage.
  --set <value>    A value for the given --stage that wins over the override of the item and the configuration, as
                   <work|reviews>.<model|effort>=<value>, such as reviews.model=haiku.
  --keep           Merges the values of --set into the override of the item, which is the only file the script writes.
                   They can be for any stage and start with it, such as plan.reviews.model=haiku.
  --trials         Also lists each distinct pair of parameters, with the type of subagent to try it out with.
  --check          Compares the first turn of a subagent with the values set for a step, from the subagent's transcript.

It ends with status 1 and a message that names the value, and keeps nothing, when a value cannot be used.
"""

import argparse
import glob
import json
import os
import re
import sys

STAGES = ["task", "plan", "execution", "handover"]
KINDS = ["work", "reviews"]
# The values the parameters of the Agent tool take.
VALUES = {
    "model": ["sonnet", "opus", "haiku", "fable"],
    "effort": ["low", "medium", "high", "xhigh", "max"],
}
KEY_PARTS = (STAGES, KINDS, VALUES)
# The values of the environment variables that Claude Code accepts, ignoring case, as tried out with version 2.1.358.
ACCEPTED = {
    "CLAUDE_CODE_SUBAGENT_MODEL_FORCE": ["1", "true", "yes", "on"],
    "CLAUDE_CODE_EFFORT_LEVEL": VALUES["effort"] + ["auto", "unset"],
    "CLAUDE_CODE_SUBAGENT_EFFORT": VALUES["effort"],
}
# Takes back the value of a lower layer, so the step follows the main session.
SESSION = "session"
FILE_NAME = "step-values.json"
CONFIGURATION = os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "..", "..", "workflow", "pipeline", FILE_NAME)


class ValueProblem(Exception):
    """A value or a file that cannot be used, with the message for the user."""


# MARK: - Layers

def is_known(key):
    """Whether a step has the key. A key has the form (stage, kind, name), or is the start of one."""
    return all(part in known for part, known in zip(key, KEY_PARTS))


def format_key(parts):
    return ".".join(f"<{'|'.join(known)}>" for known in parts)


def check_key(key, source):
    if not is_known(key):
        raise ValueProblem(f"unknown key `{'.'.join(key)}` in {source}, expected {format_key(KEY_PARTS)}")


def check_value(key, value, source, allows_session):
    allowed = VALUES[key[2]] + ([SESSION] if allows_session else [])
    if value not in allowed:
        raise ValueProblem(f"unknown {key[2]} in `{'.'.join(key)}={value}` of {source}, expected one of {', '.join(allowed)}")


def read_layer(path, source, allows_session):
    """The values a file sets, by key. A value of null is not set."""
    try:
        with open(path, encoding="utf-8") as file:
            content = json.load(file)
    except (OSError, ValueError) as error:
        raise ValueProblem(f"cannot read {source}: {error}")
    values = {}
    for stage, kinds in entries(content, source):
        check_key((stage,), source)
        for kind, names in entries(kinds, f"`{stage}` of {source}"):
            check_key((stage, kind), source)
            for name, value in entries(names, f"`{stage}.{kind}` of {source}"):
                key = (stage, kind, name)
                check_key(key, source)
                if value is not None:
                    check_value(key, value, source, allows_session)
                    values[key] = value
    return values


def entries(content, source):
    if not isinstance(content, dict):
        raise ValueProblem(f"cannot read {source}: expected an object, found `{json.dumps(content)}`")
    return content.items()


def parse_set(arguments, stage):
    """The values of --set, by key. Each names its stage, unless one is given."""
    prefix = (stage,) if stage else ()
    expected = format_key(KEY_PARTS[len(prefix):]) + "=<value>"
    values = {}
    for argument in arguments:
        path, separator, value = argument.partition("=")
        key = (*prefix, *path.split("."))
        if not separator or len(key) != len(KEY_PARTS) or not is_known(key):
            raise ValueProblem(f"cannot read `--set {argument}`, expected {expected}")
        check_value(key, value, "--set", allows_session=True)
        values[key] = value
    return values


def override_path(folder):
    """The override of the item, also when the Handover stage moved the item to done/."""
    folder = os.path.normpath(folder)
    moved = os.path.join(os.path.dirname(folder), "done", os.path.basename(folder))
    paths = [os.path.join(folder, FILE_NAME), os.path.join(moved, FILE_NAME)]
    existing = next((path for path in paths if os.path.exists(path)), None)
    if existing:
        return existing
    return paths[1] if os.path.isdir(moved) and not os.path.isdir(folder) else paths[0]


def write_override(path, values):
    content = {}
    for stage, kind, name in sorted(values, key=lambda key: (STAGES.index(key[0]), KINDS.index(key[1]), list(VALUES).index(key[2]))):
        content.setdefault(stage, {}).setdefault(kind, {})[name] = values[(stage, kind, name)]
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as file:
        file.write(json.dumps(content, indent=4) + "\n")


class Values:
    """The values of a run from all layers, the first of which wins."""

    def __init__(self, layers):
        self.layers = layers

    def configured(self, stage, kind, name):
        """The value set for a step and where it comes from, or None for both when the step follows the session."""
        for values, source in self.layers:
            value = values.get((stage, kind, name))
            if value is not None:
                return (None, None) if value == SESSION else (value, source)
        return None, None


# MARK: - Parameters

def has_effect(variable):
    """Whether an environment variable has a value Claude Code accepts. It ignores any other one."""
    return os.environ.get(variable, "").strip().lower() in ACCEPTED[variable]


def winning_variable(name):
    """The environment variable of Claude Code that wins over a parameter, if it has an effect."""
    variable = {"model": "CLAUDE_CODE_SUBAGENT_MODEL_FORCE", "effort": "CLAUDE_CODE_EFFORT_LEVEL"}[name]
    return variable if has_effect(variable) else None


def set_values(values, stage, kind):
    """The configured values of a step that reach its subagent, by name, with their source."""
    result = {}
    for name in VALUES:
        value, source = values.configured(stage, kind, name)
        if value and not winning_variable(name):
            result[name] = (value, source)
    return result


def parameters(values, stage, kind):
    """The parameters of the Agent tool for a step, by name."""
    result = {name: value for name, (value, _) in set_values(values, stage, kind).items()}
    # Claude Code gives a subagent on another model the default effort of that model, not the one of the session.
    if "model" in result and "effort" not in result and not winning_variable("effort") \
            and not has_effect("CLAUDE_CODE_SUBAGENT_EFFORT") and os.environ.get("CLAUDE_EFFORT"):
        result["effort"] = os.environ["CLAUDE_EFFORT"]
    return result


def format_parameters(pair):
    return ", ".join(f"{name} `{value}`" for name, value in pair.items()) or "none"


def print_parameters(values, stages):
    steps = [(stage, kind) for stage in stages for kind in KINDS]
    print("Parameters of the Agent tool:")
    for stage, kind in steps:
        print(f"- {stage} {kind}: {format_parameters(parameters(values, stage, kind))}")
    for stage, kind in steps:
        for name in VALUES:
            value, source = values.configured(stage, kind, name)
            variable = winning_variable(name)
            if value and variable:
                print(f"Note: {variable} wins over `{stage}.{kind}.{name}={value}` of {source}.")


def print_trials(values, stages):
    trials = {}
    for stage in stages:
        for kind in KINDS:
            pair = parameters(values, stage, kind)
            if pair:
                trials.setdefault(tuple(pair.items()), []).append((stage, kind))
    print("To try out:" if trials else "To try out: nothing")
    for pair, steps in trials.items():
        # An effort taken from the session is not checked, so a step that sets the effort itself checks more.
        stage, kind = max(steps, key=lambda step: len(set_values(values, *step)))
        # Explore starts with less context, but without a model it can run on another one than the steps.
        agent_type = "Explore" if "model" in dict(pair) else "general-purpose"
        covered = ", ".join(" ".join(step) for step in steps)
        print(f"- {format_parameters(dict(pair))}: subagent type `{agent_type}`, "
              f"check with `--stage {stage} --check <agent-id> {kind}`, used by {covered}")


# MARK: - Check

def first_turn(agent_id):
    """The model and the effort of the first turn in the transcript of a subagent."""
    root = os.path.join(os.environ.get("CLAUDE_CONFIG_DIR", os.path.expanduser("~/.claude")), "projects")
    paths = glob.glob(os.path.join(glob.escape(root), "*", "*", "subagents", f"agent-{glob.escape(agent_id)}.jsonl"))
    if not paths:
        raise ValueProblem(f"no transcript of the subagent `{agent_id}`, so its model and effort cannot be checked")
    with open(paths[0], encoding="utf-8") as file:
        for line in file:
            try:
                entry = json.loads(line)
            except ValueError:
                continue
            # Claude Code writes an error of the API as a turn of the model `<synthetic>`.
            if entry.get("type") == "assistant" and entry["message"].get("model") not in (None, "<synthetic>"):
                return {"model": entry["message"]["model"], "effort": entry.get("effort")}
    raise ValueProblem(f"no turn in the transcript of the subagent `{agent_id}`, so its model and effort cannot be checked")


def check_subagent(values, stage, kind, agent_id):
    expected = set_values(values, stage, kind)
    if not expected:
        print(f"Nothing to check: no value is set for {stage} {kind}.")
        return
    actual = first_turn(agent_id)
    problems = []
    for name, (value, source) in expected.items():
        # The id of a model holds its family, such as `claude-haiku-5-5`.
        matches = value in re.split(r"[^a-z]+", actual[name]) if name == "model" else value == actual[name]
        if not matches:
            problems.append(f"`{stage}.{kind}.{name}={value}` of {source} cannot be used: the subagent ran with the {name} `{actual[name]}`")
    if problems:
        raise ValueProblem("\n".join(problems))
    print(f"Ran as set for {stage} {kind}: model `{actual['model']}`, effort `{actual['effort']}`")


# MARK: - Main

def run(arguments):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("item_folder")
    parser.add_argument("--stage", action="append", type=str.lower, choices=STAGES)
    parser.add_argument("--set", action="append", default=[], dest="values")
    parser.add_argument("--keep", action="store_true")
    parser.add_argument("--trials", action="store_true")
    parser.add_argument("--check", nargs=2, metavar=("AGENT_ID", "KIND"))
    options = parser.parse_args(arguments)
    if options.check and (len(options.stage or []) != 1 or options.check[1] not in KINDS):
        parser.error("--check needs one --stage and `work` or `reviews`")
    if options.check and (options.keep or options.trials):
        parser.error("--check cannot be combined with --keep or --trials")
    if options.values and not options.keep and len(options.stage or []) != 1:
        parser.error("--set needs one --stage or --keep")

    stages = [stage for stage in STAGES if stage in (options.stage or STAGES)]
    given = parse_set(options.values, None if options.keep else stages[0])
    configuration = read_layer(CONFIGURATION, f"the configuration {os.path.normpath(CONFIGURATION)}", allows_session=False)
    path = override_path(options.item_folder)
    override_source = f"the override {path}"
    override = read_layer(path, override_source, allows_session=True) if os.path.exists(path) else {}
    if options.keep and given:
        override = {**override, **given}
        try:
            write_override(path, override)
        except OSError as error:
            raise ValueProblem(f"cannot write {override_source}: {error}")
        given = {}
    values = Values([(given, "--set"), (override, override_source), (configuration, "the configuration")])

    if options.check:
        check_subagent(values, stages[0], options.check[1], options.check[0])
        return
    print_parameters(values, stages)
    if options.trials:
        print_trials(values, stages)


def main():
    try:
        run(sys.argv[1:])
    except ValueProblem as problem:
        print(f"step-values.py: {problem}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
