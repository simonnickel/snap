#!/usr/bin/env python3
"""Starts the runs of a pipeline experiment, so a change to the pipeline can be judged by its runs.

Usage: experiment.py <experiment> <input> [--runs <n>]

An experiment is the folder `docs/experiments/records/<experiment>/` of the checkout the script is started from:

- `options.json`, the options to test, written before the runs. A list of objects, each with a unique `label`, the
  `model` and the `effort` of the session, and optionally `instructions` appended to the system prompt of the run and a
  `commit` of `snap/` whose pipeline the run reads. The model is a full id, since an alias such as `opus` moves to a
  newer model. An option without instructions and commit serves as the baseline. For example:

      [
        {"label": "baseline", "model": "claude-opus-5-6", "effort": "medium"},
        {"label": "sonnet-reviews", "model": "claude-opus-5-6", "effort": "medium",
         "instructions": "Start every review subagent with the model sonnet."},
        {"label": "new-review", "model": "claude-opus-5-6", "effort": "medium", "commit": "pipeline/new-review"}
      ]

- `runs.jsonl`, the record of what each run ran with, one JSON object per run, appended by the script.
- `results/<session>.json`, what Claude Code reports at the end of a run, written by the script. It holds the cost of
  the run in USD at list price (`total_cost_usd`), also per model (`modelUsage`), both including the subagents.
  The file is empty for an interrupted run and does not cover a part resumed by hand. The script keeps only the fields
  in `RESULT_FIELDS`, since the report also holds details of the account, such as when its login expires. A report that
  is not JSON stays as it is. The time of a run is taken from its `metrics.md`, since the `duration_ms` of the report
  appears to leave out the time a session waits for a subagent.
- Other files, such as notes and the comparison, which the script does not touch.

The script starts `--runs` runs of the input, such as an idea, an item id or a task description, for each option, one
after the other. Each run is a headless `claude -p` session with `/snap-pipeline <input>` as its prompt. It runs
without hooks, such as the status hooks of SNAP, since a commit under test has the hooks of its own time, so the
options would start with different context.

A run reads the pipeline of `snap/` at the commit of its option, or without one at the current commit of the checkout
of `snap/` the script lies in. Its session starts in a worktree of its own, detached at that commit, under
`.worktrees/experiments/<experiment>/` of the main worktree of `snap/`. The worktree is set up with itself as its
checkout, so the session reads the instructions and the skills of that commit, while the main worktree and the
sessions of other projects keep reading theirs. A change to the pipeline is tested by committing it, such as on a
branch, and naming the commit in an option. An `AGENTS.md` of `snap/` without the import of `.snap/` would leave the
session without instructions, so the script rejects such a commit before any run starts.

The item belongs to the repository of the checkout the script is started from. The session gets access to the main
checkout of that repository with `--add-dir`, and the appended system prompt names it, so the run reads its input there
and creates the item's branch and worktree in that repository. The item's branch starts from the commit under test for
an item of `snap/`, so its worktree holds the pipeline under test, and from the current commit of the checkout the
script is started from otherwise. For an item of `snap/`, the script rejects an input that names an item whose folder is
committed in the main worktree but missing at the commit under test, since the item's branch would hold no task.

The autonomous mode, the checkout and the start commit of the item, the rule not to read `docs/experiments/` and the
option's instructions are appended to the system prompt, so they do not become part of the item. Claude Code records
the appended system prompt with the session and sends it again when the session is resumed, until the conversation is
compacted, so a run resumed after a compaction loses them. The record of a run is written before the session starts, so
a run that is interrupted or still running is part of the experiment. It holds `pipeline`, the commit the run read,
next to `commit`, the commit the item's branch starts from. Calls from different commits can add to the same
experiment, as long as they start from the same working tree, since the folder of the experiment is the one of that
working tree. A call from another checkout needs the folder copied there and back, or committed, or it starts an
experiment of its own under the same name.

The branch of a run is the local `pipeline/` branch whose committed `metrics.md` names its session.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import uuid
from datetime import datetime, timezone

EXPERIMENTS = os.path.join("docs", "experiments", "records")
REQUIRED_FIELDS = ["label", "model", "effort"]
OPTION_FIELDS = [*REQUIRED_FIELDS, "instructions", "commit"]
# The values of `claude --effort`, which only warns about another value and runs with the default effort.
EFFORTS = ["low", "medium", "high", "xhigh", "max"]
# The fields of the report of Claude Code that are kept: how the run ended, its final message, its cost and its tokens.
RESULT_FIELDS = ["subtype", "is_error", "errors", "api_error_status", "terminal_reason", "result",
                 "permission_denials", "total_cost_usd", "modelUsage"]
# The folder of the worktrees the runs start in, below `.worktrees/` of the main worktree of `snap/`.
RUN_WORKTREES = os.path.join(".worktrees", "experiments")
# The checkout of `snap/` the script lies in: `agents/skills/snap-pipeline-experiment/scripts/experiment.py`.
SNAP = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__))))))
SETUP_PROJECT = os.path.join(SNAP, "agents", "setup", "snap-setup-project", "scripts", "setup-project.sh")


def git(folder, *arguments):
    result = subprocess.run(["git", "-C", folder, *arguments], capture_output=True, text=True)
    return result.stdout if result.returncode == 0 else None


def checkout_root():
    root = git(os.getcwd(), "rev-parse", "--show-toplevel")
    if not root:
        sys.exit("experiment.py: not in a git repository")
    return root.strip()


def experiment_folder(root, experiment):
    folder = os.path.join(root, EXPERIMENTS, experiment)
    if not os.path.isdir(folder):
        sys.exit(f"experiment.py: no experiment folder {folder}")
    return folder


def read_options(folder):
    path = os.path.join(folder, "options.json")
    if not os.path.exists(path):
        sys.exit(f"experiment.py: no {path}")
    with open(path) as file:
        options = json.load(file)
    if not isinstance(options, list) or not options:
        sys.exit(f"experiment.py: {path} holds no list of options")
    labels = []
    for option in options:
        missing = [field for field in REQUIRED_FIELDS if not isinstance(option, dict) or not option.get(field)]
        if missing:
            sys.exit(f"experiment.py: an option in {path} has no {' and no '.join(missing)}")
        if not option["model"].startswith("claude-"):
            sys.exit(f"experiment.py: option `{option['label']}` needs a full model id, not `{option['model']}`")
        if option["effort"] not in EFFORTS:
            sys.exit(f"experiment.py: option `{option['label']}` needs an effort of {', '.join(EFFORTS)}, "
                     f"not `{option['effort']}`")
        unknown = set(option) - set(OPTION_FIELDS)
        if unknown:
            sys.exit(f"experiment.py: option `{option['label']}` has unknown fields: {', '.join(sorted(unknown))}")
        labels.append(option["label"])
    if len(set(labels)) != len(labels):
        sys.exit(f"experiment.py: the labels in {path} are not unique")
    return options


# MARK: - Run

def main_worktree(folder):
    """The path of the main worktree of the repository of a folder."""
    for line in (git(folder, "worktree", "list", "--porcelain") or "").splitlines():
        if line.startswith("worktree "):
            return line[len("worktree "):]
    sys.exit(f"experiment.py: no worktree of the repository of {folder}")


def pipeline_commit(option, default):
    """The full hash of the commit of `snap/` whose pipeline the run of an option reads."""
    if not option.get("commit"):
        return default
    commit = git(SNAP, "rev-parse", "--verify", "--quiet", f"{option['commit']}^{{commit}}")
    if not commit:
        sys.exit(f"experiment.py: option `{option['label']}` names `{option['commit']}`, which is no commit of {SNAP}")
    return commit.strip()


def check_pipeline(option, pipeline, item_main, of_snap, item_input):
    """Rejects a commit without the import of `.snap/`, and an item of `snap/` whose folder the commit lacks."""
    label = option["label"]
    if not re.search(r"^@\.snap/", git(SNAP, "show", f"{pipeline}:AGENTS.md") or "", re.MULTILINE):
        sys.exit(f"experiment.py: option `{label}` reads `{pipeline[:7]}`, whose AGENTS.md has no import of .snap/, so "
                 "its run would not read the instructions of SNAP")
    if not of_snap or not re.fullmatch(r"[a-z0-9][a-z0-9-]*", item_input):
        return
    folder = f"docs/todo/{item_input}"
    if git(item_main, "ls-tree", "-d", "HEAD", folder) and not git(SNAP, "ls-tree", "-d", pipeline, folder):
        sys.exit(f"experiment.py: option `{label}` reads `{pipeline[:7]}`, which lacks `{folder}/` of the main worktree, "
                 "so the item's branch would hold no task")


def set_up(worktree):
    """Points a worktree of `snap/` to itself, so its session reads the pipeline of its commit."""
    result = subprocess.run([SETUP_PROJECT, "--checkout", worktree, worktree],
                            capture_output=True, text=True)
    if result.returncode != 0:
        print(result.stdout + result.stderr, flush=True)
    return result.returncode == 0


def run_instructions(checkout, commit, instructions):
    """How to run, appended to the system prompt, so the Task stage does not take it as part of the input."""
    text = (f"This session is a run of a pipeline experiment. Mode: autonomous. The item belongs to the checkout "
            f"`{checkout}`, which is the working folder of the item: read its input there, and create the item's branch "
            f"and worktree in it, as `snap-pipeline-branch` describes, with the branch starting from the commit "
            f"`{commit}`. Start a new branch, even if a worktree already works on the item. Follow the skills as "
            "written, without asking. Do not read or search `docs/experiments/` of any repository, in any checkout, and "
            "tell each subagent the same: it holds the inputs and the results of experiments, which would change the "
            "result.")
    return text + (f"\n\n{instructions}" if instructions else "")


def reduce_result(path):
    """Reduces the report of a run to `RESULT_FIELDS`. A file without a report, such as an empty one, stays as it is."""
    with open(path) as file:
        try:
            report = json.load(file)
        except ValueError:
            return
    if not isinstance(report, dict):
        return
    kept = {field: report[field] for field in RESULT_FIELDS if field in report}
    with open(path, "w") as file:
        json.dump(kept, file, ensure_ascii=False, indent=2)
        file.write("\n")


def run(arguments):
    root = checkout_root()
    folder = experiment_folder(root, arguments.experiment)
    options = read_options(folder)
    if arguments.runs < 1:
        sys.exit("experiment.py: --runs is at least 1")
    claude = shutil.which("claude")
    if not claude:
        sys.exit("experiment.py: no `claude` on the PATH")
    current = git(SNAP, "rev-parse", "HEAD").strip()
    snap_main = main_worktree(SNAP)
    item_main = main_worktree(root)
    of_snap = git(root, "rev-parse", "--path-format=absolute", "--git-common-dir") == \
        git(SNAP, "rev-parse", "--path-format=absolute", "--git-common-dir")
    item_commit = git(root, "rev-parse", "HEAD").strip()
    pipelines = {option["label"]: pipeline_commit(option, current) for option in options}
    for option in options:
        check_pipeline(option, pipelines[option["label"]], item_main, of_snap, arguments.input)
    version = subprocess.run([claude, "--version"], capture_output=True, text=True).stdout.strip()

    os.makedirs(os.path.join(folder, "results"), exist_ok=True)
    failed = []
    for option in options:
        pipeline = pipelines[option["label"]]
        commit = pipeline if of_snap else item_commit
        for number in range(1, arguments.runs + 1):
            session = str(uuid.uuid4())
            worktree = os.path.join(snap_main, RUN_WORKTREES, arguments.experiment, session)
            record = {
                "option": option,
                "input": arguments.input,
                "pipeline": pipeline,
                "commit": commit,
                "version": version,
                "session": session,
                "started": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            }
            with open(os.path.join(folder, "runs.jsonl"), "a") as file:
                file.write(json.dumps(record, ensure_ascii=False) + "\n")
            if git(SNAP, "worktree", "add", "--detach", worktree, pipeline) is None:
                print(f"experiment.py: no worktree at {worktree} for session {session}", flush=True)
                failed.append(session)
                continue
            if not set_up(worktree):
                print(f"experiment.py: {worktree} is not set up for session {session}", flush=True)
                failed.append(session)
                continue
            command = [claude, "-p", f"/snap-pipeline {arguments.input}",
                       "--append-system-prompt", run_instructions(item_main, commit, option.get("instructions")),
                       "--add-dir", item_main,
                       "--settings", json.dumps({"disableAllHooks": True}),
                       "--session-id", session, "--permission-mode", "auto",
                       "--model", option["model"], "--effort", option["effort"], "--output-format", "json"]
            print(f"experiment.py: run {number} of {arguments.runs} of option `{option['label']}`, session {session}, "
                  f"pipeline {pipeline[:7]}", flush=True)
            result_path = os.path.join(folder, "results", f"{session}.json")
            with open(result_path, "w") as result:
                status = subprocess.run(command, cwd=worktree, stdin=subprocess.DEVNULL, stdout=result).returncode
            reduce_result(result_path)
            if status != 0:
                print(f"experiment.py: session {session} ended with status {status}", flush=True)
                failed.append(session)
    if failed:
        sys.exit(f"experiment.py: {len(failed)} of {len(options) * arguments.runs} sessions failed: {', '.join(failed)}")


def main():
    parser = argparse.ArgumentParser(description="Start the runs of a pipeline experiment.")
    parser.add_argument("experiment", help=f"the name of the experiment's folder in {EXPERIMENTS}")
    parser.add_argument("input", help="the run to do, such as an idea, an item id or a task description")
    parser.add_argument("--runs", type=int, default=1, help="the number of runs per option, 1 by default")
    run(parser.parse_args())


if __name__ == "__main__":
    main()
