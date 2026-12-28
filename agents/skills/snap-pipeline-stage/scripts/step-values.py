#!/usr/bin/env python3
"""Prints the model and the effort the subagents of a pipeline stage are started with.

Usage: step-values.py <item-folder> [--stage <stage> ...] [--set <value> ...] [--keep]

Run by the skills snap-pipeline and snap-pipeline-stage. The configuration, the override of an item and what applies when
are described in snap/agents/workflow/pipeline/step-values.md. The configuration is read from the checkout of this script.
The values are not checked, since a step runs without a value that cannot be used.

  <item-folder>    The folder of the item, which can be missing for a new item. One that moved to done/ is found there.
  --stage <stage>  Limits the output to a stage.
  --set <value>    A value for the given --stage that wins over the override of the item and the configuration, as
                   <work|reviews>.<model|effort>=<value>, such as reviews.model=haiku.
  --keep           Merges the values of --set into the override of the item, which is the only file the script writes.
                   They can be for any stage and start with it, such as plan.reviews.model=haiku.
"""

import argparse
import json
import os
import sys

STAGES = ["task", "plan", "execution", "handover"]
KINDS = ["work", "reviews"]
NAMES = ["model", "effort"]
EFFORTS = ["low", "medium", "high", "xhigh", "max"]
# The values of the environment variables that Claude Code accepts, ignoring case, as tried out with version 2.1.358.
ACCEPTED = {
    "CLAUDE_CODE_SUBAGENT_MODEL_FORCE": ["1", "true", "yes", "on"],
    "CLAUDE_CODE_EFFORT_LEVEL": EFFORTS + ["auto", "unset"],
    "CLAUDE_CODE_SUBAGENT_EFFORT": EFFORTS,
}
# Takes back the value of a lower layer, so the step follows the main session.
SESSION = "session"
FILE_NAME = "step-values.json"
CONFIGURATION = os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "..", "..", "workflow", "pipeline", FILE_NAME)


# MARK: - Layers

def read_layer(path):
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as file:
        return json.load(file)


def add_values(layer, arguments, stage):
    """Adds the values of --set to a layer. Each names its stage, unless one is given."""
    for argument in arguments:
        path, value = argument.split("=")
        key_stage, kind, name = ([stage] if stage else []) + path.split(".")
        layer.setdefault(key_stage, {}).setdefault(kind, {})[name] = value


def override_path(folder):
    """The override of the item, also when the Handover stage moved the item to done/."""
    folder = os.path.normpath(folder)
    moved = os.path.join(os.path.dirname(folder), "done", os.path.basename(folder))
    paths = [os.path.join(folder, FILE_NAME), os.path.join(moved, FILE_NAME)]
    existing = next((path for path in paths if os.path.exists(path)), None)
    if existing:
        return existing
    return paths[1] if os.path.isdir(moved) and not os.path.isdir(folder) else paths[0]


def write_override(path, override):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as file:
        file.write(json.dumps(override, indent=4) + "\n")


def set_value(layers, stage, kind, name):
    """The value of the first layer that sets one for a step, or None when the step follows the session."""
    for layer in layers:
        value = layer.get(stage, {}).get(kind, {}).get(name)
        if value is not None:
            return None if value == SESSION else value
    return None


# MARK: - Parameters

def has_effect(variable):
    """Whether an environment variable has a value Claude Code accepts. It ignores any other one."""
    return os.environ.get(variable, "").strip().lower() in ACCEPTED[variable]


def winning_variable(name):
    """The environment variable of Claude Code that wins over a parameter, if it has an effect."""
    variable = {"model": "CLAUDE_CODE_SUBAGENT_MODEL_FORCE", "effort": "CLAUDE_CODE_EFFORT_LEVEL"}[name]
    return variable if has_effect(variable) else None


def print_parameters(layers, stages):
    notes = []
    print("Parameters of the Agent tool:")
    for stage, kind in [(stage, kind) for stage in stages for kind in KINDS]:
        parameters = {}
        for name in NAMES:
            value, variable = set_value(layers, stage, kind, name), winning_variable(name)
            if value and variable:
                notes.append(f"Note: {variable} wins over `{stage}.{kind}.{name}={value}`.")
            elif value:
                parameters[name] = value
        # Claude Code gives a subagent on another model the default effort of that model, not the one of the session.
        if "model" in parameters and "effort" not in parameters and not winning_variable("effort") \
                and not has_effect("CLAUDE_CODE_SUBAGENT_EFFORT") and os.environ.get("CLAUDE_EFFORT"):
            parameters["effort"] = os.environ["CLAUDE_EFFORT"]
        print(f"- {stage} {kind}: " + (", ".join(f"{name} `{value}`" for name, value in parameters.items()) or "none"))
    for note in notes:
        print(note)


# MARK: - Main

def run(arguments):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("item_folder")
    parser.add_argument("--stage", action="append", type=str.lower, choices=STAGES)
    parser.add_argument("--set", action="append", default=[], dest="values")
    parser.add_argument("--keep", action="store_true")
    options = parser.parse_args(arguments)
    if options.values and not options.keep and len(options.stage or []) != 1:
        parser.error("--set needs one --stage or --keep")

    given = {}
    path = override_path(options.item_folder)
    override = read_layer(path)
    if options.keep and options.values:
        add_values(override, options.values, None)
        write_override(path, override)
    elif options.values:
        add_values(given, options.values, options.stage[0])
    print_parameters([given, override, read_layer(CONFIGURATION)], [stage for stage in STAGES if stage in (options.stage or STAGES)])


if __name__ == "__main__":
    run(sys.argv[1:])
