#!/usr/bin/env python3
"""Prints the limit of review iterations of a pipeline stage and the model and the effort its subagents are started with,
or that the level skips the stage.

Usage: step-values.py <item-folder> <stage>

Run by the skill snap-pipeline-stage. Changes nothing. The values are those of the step-values.json in the item's folder,
also after the folder moved to done/, or of the level standard without one, as described in
snap/agents/workflow/pipeline/step-values.md. The level is read from the checkout of this script. The models and the
efforts are not checked, since starting a subagent fails for one that does not exist.
"""

import argparse
import json
import os
import sys

STAGES = ["task", "plan", "execution", "handover"]
# The stages a level can leave out, with SKIP in place of their values.
OPTIONAL_STAGES = ["plan"]
SKIP = "skip"
KINDS = ["work", "reviews"]
NAMES = ["model", "effort"]
# The values of the environment variables that Claude Code accepts, ignoring case, as tried out with version 2.1.358.
ACCEPTED = {
    "CLAUDE_CODE_SUBAGENT_MODEL_FORCE": ["1", "true", "yes", "on"],
    "CLAUDE_CODE_EFFORT_LEVEL": ["low", "medium", "high", "xhigh", "max", "auto", "unset"],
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

def winning_variable(name):
    """The environment variable of Claude Code that wins over a parameter, if it has a value Claude Code accepts."""
    variable = {"model": "CLAUDE_CODE_SUBAGENT_MODEL_FORCE", "effort": "CLAUDE_CODE_EFFORT_LEVEL"}[name]
    return variable if os.environ.get(variable, "").strip().lower() in ACCEPTED[variable] else None


def print_parameters(stage, values):
    notes = []
    print("Parameters of the Agent tool:")
    for kind in KINDS:
        parameters = {}
        for name in NAMES:
            value, variable = values[kind][name], winning_variable(name)
            if variable:
                notes.append(f"Note: {variable} wins over the {name} `{value}` of {stage} {kind}.")
            else:
                parameters[name] = value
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
    values = level[options.stage]
    if values == SKIP:
        if options.stage not in OPTIONAL_STAGES:
            sys.exit(f"The level `{level['name']}` skips the stage {options.stage}, which always runs.")
        # The line the document of the stage gets, by which metrics.py of snap-pipeline recognizes it.
        print(f"Skipped by the level `{level['name']}`.")
        return
    print(f"Level: `{level['name']}`")
    print(f"Limit of review iterations: {values['iterations']}")
    print_parameters(options.stage, values)


if __name__ == "__main__":
    run(sys.argv[1:])
