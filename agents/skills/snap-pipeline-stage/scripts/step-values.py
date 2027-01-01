#!/usr/bin/env python3
"""Prints the limit of review iterations of a pipeline stage and the model and the effort its subagents are started with.

Usage: step-values.py <item-folder> <stage>

Run by the skill snap-pipeline-stage. Changes nothing. The values are those of the step-values.json in the item's folder,
also after the folder moved to done/, or of the level standard without one, as described in
snap/agents/workflow/pipeline/step-values.md. The level is read from the checkout of this script. The models and the
efforts are not checked, since a step runs without a value that cannot be used.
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
FILE_NAME = "step-values.json"
# Applies to an item without a file.
DEFAULT = os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "..", "..", "workflow", "pipeline", "levels", "standard.json")


def values_path(folder):
    folder = os.path.normpath(folder)
    moved = os.path.join(os.path.dirname(folder), "done", os.path.basename(folder))
    paths = [os.path.join(folder, FILE_NAME), os.path.join(moved, FILE_NAME)]
    return next((path for path in paths if os.path.exists(path)), DEFAULT)


# MARK: - Parameters

def has_effect(variable):
    """Whether an environment variable has a value Claude Code accepts. It ignores any other one."""
    return os.environ.get(variable, "").strip().lower() in ACCEPTED[variable]


def winning_variable(name):
    """The environment variable of Claude Code that wins over a parameter, if it has an effect."""
    variable = {"model": "CLAUDE_CODE_SUBAGENT_MODEL_FORCE", "effort": "CLAUDE_CODE_EFFORT_LEVEL"}[name]
    return variable if has_effect(variable) else None


def print_parameters(stage, values):
    notes = []
    print("Parameters of the Agent tool:")
    for kind in KINDS:
        parameters = {}
        for name in NAMES:
            value, variable = values.get(kind, {}).get(name), winning_variable(name)
            if value and variable:
                notes.append(f"Note: {variable} wins over the {name} `{value}` of {stage} {kind}.")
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
    parser.add_argument("stage", type=str.lower, choices=STAGES)
    options = parser.parse_args(arguments)

    with open(values_path(options.item_folder), encoding="utf-8") as file:
        level = json.load(file)
    print(f"Level: `{level['name']}`")
    print(f"Limit of review iterations: {level[options.stage]['iterations']}")
    print_parameters(options.stage, level[options.stage])


if __name__ == "__main__":
    run(sys.argv[1:])
