#!/usr/bin/env python3
"""Prints the limit of review iterations of a pipeline stage and the model and the effort its subagents are started with.

Usage: step-values.py <item-folder> [--stage <stage> ...] [--set <value> ...] [--keep [--level <name>]]

Run by the skills snap-pipeline and snap-pipeline-stage. The levels, the overrides of an item and what applies when are
described in snap/agents/workflow/pipeline/step-values.md. The levels are read from the checkout of this script. The
models and the efforts are not checked, since a step runs without a value that cannot be used. What else cannot be used
is left out with a note.

  <item-folder>    The folder of the item, which can be missing for a new item. One that moved to done/ is found there.
  --stage <stage>  Limits the output to a stage.
  --set <value>    A value for the given --stage that wins over the overrides and the level of the item, as
                   <work|reviews>.<model|effort>=<value>, such as reviews.model=haiku.
  --keep           Merges the values of --set into the overrides of the item. They can be for any stage and start with
                   it, such as plan.reviews.model=haiku. The file of the item is the only one the script writes.
  --level <name>   With --keep, keeps the level with the item.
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
LEVELS = os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "..", "..", "workflow", "pipeline", "levels")
# Applies to an item without a level.
DEFAULT_LEVEL = "standard"


# MARK: - Layers

def level_names():
    return sorted(name for name, extension in map(os.path.splitext, os.listdir(LEVELS)) if extension == ".json")


def has_steps(content):
    """Whether the content of a file has an object for each step it names."""
    stages = [content.get(stage, {}) for stage in STAGES] if isinstance(content, dict) else [None]
    return all(isinstance(stage, dict) and isinstance(stage.get(kind, {}), dict) for stage in stages for kind in KINDS)


def read_level(name):
    """The content of a level. Raises an OSError or a ValueError if it cannot be used."""
    if name not in level_names():
        raise ValueError(f"it is none of {', '.join(f'`{existing}`' for existing in level_names())}")
    with open(os.path.join(LEVELS, name + ".json"), encoding="utf-8") as file:
        level = json.load(file)
    if not has_steps(level) or not all(isinstance(level.get(stage, {}).get("iterations"), int) for stage in STAGES):
        raise ValueError("its file does not have the expected structure")
    return level


def read_item(path):
    """The level and the overrides kept with the item. Raises an OSError or a ValueError if they cannot be read."""
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as file:
        item = json.load(file)
    if not has_steps(item) or not isinstance(item.get("level", ""), str):
        raise ValueError("it does not have the expected structure")
    return item


def add_values(layer, arguments, stage):
    """Adds the values of --set to a layer and returns a note for each one left out. Each names its stage, unless one is given."""
    notes = []
    for argument in arguments:
        path, _, value = argument.partition("=")
        keys = ([stage] if stage else []) + path.split(".")
        if value and len(keys) == 3 and keys[0] in STAGES and keys[1] in KINDS and keys[2] in NAMES:
            layer.setdefault(keys[0], {}).setdefault(keys[1], {})[keys[2]] = value
        else:
            expected = ("" if stage else "<stage>.") + "<work|reviews>.<model|effort>=<value>"
            notes.append(f"`--set {argument}` is left out, since it is not `{expected}`.")
    return notes


def item_path(folder):
    """The file with the level and the overrides of the item, also when the Handover stage moved the item to done/."""
    folder = os.path.normpath(folder)
    moved = os.path.join(os.path.dirname(folder), "done", os.path.basename(folder))
    paths = [os.path.join(folder, FILE_NAME), os.path.join(moved, FILE_NAME)]
    existing = next((path for path in paths if os.path.exists(path)), None)
    if existing:
        return existing
    return paths[1] if os.path.isdir(moved) and not os.path.isdir(folder) else paths[0]


def write_item(path, item):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as file:
        file.write(json.dumps(item, indent=4) + "\n")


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
    """Prints the parameters and returns a note for each value that has no effect."""
    notes = []
    print("Parameters of the Agent tool:")
    for stage, kind in [(stage, kind) for stage in stages for kind in KINDS]:
        parameters = {}
        for name in NAMES:
            value, variable = set_value(layers, stage, kind, name), winning_variable(name)
            if value and variable:
                notes.append(f"{variable} wins over `{stage}.{kind}.{name}={value}`.")
            elif value:
                parameters[name] = value
        # Claude Code gives a subagent on another model the default effort of that model, not the one of the session.
        if "model" in parameters and "effort" not in parameters and not winning_variable("effort") \
                and not has_effect("CLAUDE_CODE_SUBAGENT_EFFORT") and os.environ.get("CLAUDE_EFFORT"):
            parameters["effort"] = os.environ["CLAUDE_EFFORT"]
        print(f"- {stage} {kind}: " + (", ".join(f"{name} `{value}`" for name, value in parameters.items()) or "none"))
    return notes


# MARK: - Main

def run(arguments):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("item_folder")
    parser.add_argument("--stage", action="append", type=str.lower, choices=STAGES)
    # Without a value, it is left out like any other one that cannot be read.
    parser.add_argument("--set", action="append", nargs="?", const="", default=[], dest="values")
    parser.add_argument("--keep", action="store_true")
    parser.add_argument("--level")
    options = parser.parse_args(arguments)
    if options.values and not options.keep and len(options.stage or []) != 1:
        parser.error("--set needs one --stage or --keep")
    if options.level is not None and not options.keep:
        parser.error("--level needs --keep")

    notes = []
    if options.level is not None:
        try:
            read_level(options.level)
        except (OSError, ValueError) as error:
            notes.append(f"`--level {options.level}` is left out, since the level cannot be used: {error}")
            options.level = None

    path = item_path(options.item_folder)
    try:
        item, problem = read_item(path), None
    except (OSError, ValueError) as error:
        item, problem = {}, f"{path} cannot be read: {error}"
        notes.append(f"{problem}. It counts as a file without a level and overrides.")

    given = {}
    notes += add_values(given, options.values, None if options.keep else options.stage[0] if options.stage else None)
    if options.keep and (given or options.level):
        if problem:
            sys.exit(f"step-values.py: nothing is kept, since {problem}")
        for stage, kinds in given.items():
            for kind, values in kinds.items():
                item.setdefault(stage, {}).setdefault(kind, {}).update(values)
        if options.level:
            item["level"] = options.level
        write_item(path, item)

    level, configuration = item.get("level"), None
    if level is not None:
        try:
            configuration = read_level(level)
        except (OSError, ValueError) as error:
            notes.append(f"The level `{level}` kept with the item cannot be used, so `{DEFAULT_LEVEL}` applies: {error}")
            level = None
    configuration = configuration or read_level(DEFAULT_LEVEL)
    stages = [stage for stage in STAGES if stage in (options.stage or STAGES)]

    print(f"Level: `{level}`, kept with the item" if level else f"Level: `{DEFAULT_LEVEL}`, the default, since the item has none that can be used")
    print("Limit of review iterations:")
    for stage in stages:
        print(f"- {stage}: {configuration[stage]['iterations']}")
    notes += print_parameters([given, item, configuration], stages)
    for note in notes:
        print(f"Note: {note}")


if __name__ == "__main__":
    run(sys.argv[1:])
