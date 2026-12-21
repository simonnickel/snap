#!/usr/bin/env python3
"""Starts the runs of a pipeline experiment and compares them, so a change to the pipeline can be judged by its runs.

Usage:
    experiment.py run <experiment> <input> [--runs <n>]
    experiment.py compare <experiment>

An experiment is the folder `docs/pipeline/experiments/<experiment>/` of the checkout the script is started from:

- `options.json`, the options to test, written by hand before `run`. A list of objects, each with a unique `label`
  and optionally `instructions` appended to the system prompt of the run, a `model` and an `effort` for the session
  and a `commit` of `snap/` whose pipeline the run reads. An option without instructions, model, effort and commit
  serves as the baseline. For example:

      [
        {"label": "baseline"},
        {"label": "sonnet-reviews", "instructions": "Start every review subagent with the model sonnet."},
        {"label": "new-review", "commit": "pipeline/new-review"}
      ]

- `runs.jsonl`, the record of what each run ran with, one JSON object per run, appended by `run`.
- `comparison.md`, the comparison, written as a whole by `compare`.
- Notes written by hand, under any name.

`run` starts `--runs` runs of the input, such as an idea, an item id or a task description, for each option, one
after the other. Each run is a headless `claude -p` session with `/snap-pipeline <input>` as its prompt.

A run reads the pipeline of `snap/` at the commit of its option, or without one at the current commit of the checkout
of `snap/` the script lies in. Its session starts in a worktree of its own, detached at that commit, under
`.worktrees/experiments/<experiment>/` of the main checkout of `snap/`. The worktree is set up with itself as its
checkout, so the session reads the instructions and the skills of that commit, while the main checkout and the
sessions of other projects keep reading theirs. A change to the pipeline is tested by committing it, such as on a
branch, and naming the commit in an option. An `AGENTS.md` of `snap/` without the import of `.snap/` would leave the
session without instructions, so `run` rejects such a commit before any run starts. It also needs the main checkout of
`snap/` to be set up, since setting up a worktree would otherwise point the main checkout to the worktree of the run.

The item belongs to the repository of the checkout the script is started from. The session gets access to the main
checkout of that repository with `--add-dir`, and the appended system prompt names it, so the run reads its input there
and creates the item's branch and worktree in that repository. The item's branch starts from the commit under test for
an item of `snap/`, so its worktree holds the pipeline under test, and from the current commit of the checkout the
script is started from otherwise. For an item of `snap/`, `run` rejects an input that names an item whose folder is
committed in the main checkout but missing at the commit under test, since the item's branch would hold no task.

The autonomous mode, the checkout and the start commit of the item and the option's instructions are appended to the
system prompt, so they do not become part of the item. Claude Code records the appended system prompt with the session
and sends it again when the session is resumed, until the conversation is compacted, so a run resumed after a
compaction loses them. The record of a run is written before the session starts, so a run that is interrupted or still
running is part of the experiment. It holds `pipeline`, the commit the run read, next to `commit`, the commit the
item's branch starts from. Calls from different commits can add to the same experiment, as long as they start from the
same working tree, since the folder of the experiment is the one of that working tree. A call from another checkout
needs the folder copied there and back, or committed, or it starts an experiment of its own under the same name.

`compare` finds the branch of each run through its session id in the committed `metrics.md` of the local `pipeline/`
branches, and reads `metrics.md` and `4-handover.md` from that branch, without a checkout of it.

An experiment ends with a `compare`, a judgment of the handovers and changes of its runs in the notes and a commit of
its folder, before the branches and worktrees of its runs are cleaned up, including the worktrees the runs started in.
`comparison.md` then holds the only copy of their metrics and checks: a later `compare` would replace their rows with
ones without a branch, and its links to the handovers break once the worktrees are removed.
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

EXPERIMENTS = os.path.join("docs", "pipeline", "experiments")
STAGES = ["Task", "Plan", "Execution", "Handover"]
# The kinds of step that `compare` shows the cost and models of, with the steps of `## Steps` of `metrics.md` they cover.
KINDS = {"Make": ["make"], "Review": ["review", "check"], "Resolve": ["resolve"], "Main session": ["run"]}
OPTION_FIELDS = ["label", "instructions", "model", "effort", "commit"]
# The folder of the worktrees the runs start in, below `.worktrees/` of the main checkout of `snap/`.
RUN_WORKTREES = os.path.join(".worktrees", "experiments")
# The checkout of `snap/` the script lies in: `agents/skills/snap-pipeline-experiment/scripts/experiment.py`.
SNAP = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__))))))
SETUP_PROJECT = os.path.join(SNAP, "agents", "setup", "snap-setup", "scripts", "setup-project.sh")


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
        if not isinstance(option, dict) or not option.get("label"):
            sys.exit(f"experiment.py: an option in {path} has no label")
        unknown = set(option) - set(OPTION_FIELDS)
        if unknown:
            sys.exit(f"experiment.py: option `{option['label']}` has unknown fields: {', '.join(sorted(unknown))}")
        labels.append(option["label"])
    if len(set(labels)) != len(labels):
        sys.exit(f"experiment.py: the labels in {path} are not unique")
    return options


def read_records(folder):
    path = os.path.join(folder, "runs.jsonl")
    if not os.path.exists(path):
        return []
    with open(path) as file:
        return [json.loads(line) for line in file if line.strip()]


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
        sys.exit(f"experiment.py: option `{label}` reads `{pipeline[:7]}`, which lacks `{folder}/` of the main checkout, "
                 "so the item's branch would hold no task")


def set_up(worktree):
    """Points a worktree of `snap/` to itself, so its session reads the pipeline of its commit."""
    result = subprocess.run([SETUP_PROJECT, "--keep-approval", "--checkout", worktree, worktree],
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
            "written, without asking.")
    return text + (f"\n\n{instructions}" if instructions else "")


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
    if not os.path.isdir(os.path.join(snap_main, ".snap")):
        sys.exit(f"experiment.py: {snap_main} is not set up. Run its agents/setup.sh first.")
    item_main = main_worktree(root)
    of_snap = git(root, "rev-parse", "--path-format=absolute", "--git-common-dir") == \
        git(SNAP, "rev-parse", "--path-format=absolute", "--git-common-dir")
    item_commit = git(root, "rev-parse", "HEAD").strip()
    pipelines = {option["label"]: pipeline_commit(option, current) for option in options}
    for option in options:
        check_pipeline(option, pipelines[option["label"]], item_main, of_snap, arguments.input)
    version = subprocess.run([claude, "--version"], capture_output=True, text=True).stdout.strip()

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
                       "--session-id", session, "--permission-mode", "auto"]
            if option.get("model"):
                command += ["--model", option["model"]]
            if option.get("effort"):
                command += ["--effort", option["effort"]]
            print(f"experiment.py: run {number} of {arguments.runs} of option `{option['label']}`, session {session}, "
                  f"pipeline {pipeline[:7]}", flush=True)
            # The output of the session goes to the output of the script.
            status = subprocess.run(command, cwd=worktree).returncode
            if status != 0:
                print(f"experiment.py: session {session} ended with status {status}", flush=True)
                failed.append(session)
    if failed:
        sys.exit(f"experiment.py: {len(failed)} of {len(options) * arguments.runs} sessions failed: {', '.join(failed)}")


# MARK: - Compare

def section(text, heading):
    """The content of a `## ` section of a Markdown document, without its heading, or None without the section."""
    match = re.search(rf"^## {re.escape(heading)}[ \t]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return match.group(1).strip() if match else None


def table(text):
    """The rows of the first table in the text, each a dict from the column names to the cells."""
    lines = [line.strip() for line in (text or "").splitlines() if line.strip().startswith("|")]
    if len(lines) < 2:
        return []
    cells = [[cell.strip() for cell in line.strip("|").split("|")] for line in lines]
    header = cells[0]
    return [dict(zip(header, row)) for row in cells[2:]]


def weighted(cell):
    """The weighted tokens of a cost cell of `metrics.md`, such as `121k (3%)`."""
    match = re.match(r"([\d.]+)([kM]?)", cell or "")
    if not match:
        return None
    return float(match.group(1)) * {"": 1, "k": 1000, "M": 1_000_000}[match.group(2)]


def tokens(value):
    if value >= 1_000_000:
        return f"{value / 1_000_000:.1f}M"
    if value >= 1000:
        return f"{value / 1000:.0f}k"
    return f"{value:.0f}"


def branches_of(root, session):
    """The local `pipeline/` branches whose committed `metrics.md` names the session, with the path of the file."""
    refs = (git(root, "for-each-ref", "--format=%(refname:short)", "refs/heads/pipeline/") or "").split()
    if not refs:
        return {}
    found = {}
    for line in (git(root, "grep", "-l", "-F", session, *refs, "--", "docs/todo/*metrics.md") or "").splitlines():
        branch, path = line.split(":", 1)
        found.setdefault(branch, path)
    return found


def worktrees(root):
    """The path of the worktree of each branch that has one."""
    paths, current = {}, None
    for line in (git(root, "worktree", "list", "--porcelain") or "").splitlines():
        if line.startswith("worktree "):
            current = line[len("worktree "):]
        elif line.startswith("branch refs/heads/"):
            paths[line[len("branch refs/heads/"):]] = current
    return paths


def sentence(text):
    return text[0].upper() + text[1:] + "."


def cell(text):
    return (text or "").strip().replace("|", "\\|").replace("\n", "<br>")


def summary_values(metrics, marks):
    """The time and cost of the total and the findings and iterations per stage, from `## Summary` of `metrics.md`."""
    rows = {row.get("Stage"): row for row in table(section(metrics, "Summary"))}
    total = rows.get("**Total**")
    if total is None:
        marks.append("no total in `## Summary`")
    time, cost = (total or {}).get("Time", ""), (total or {}).get("Cost", "")
    if total is not None and not (time and cost):
        marks.append("no time or cost of the total")
    findings = []
    for stage in STAGES:
        row = rows.get(stage)
        if row is None:
            continue
        if "Findings" not in row or "Iterations" not in row:
            marks.append(f"no findings or iterations of {stage}")
            continue
        findings.append(f"{stage} {row['Findings']} / {row['Iterations']}")
    return time, cost.split(" (")[0], ", ".join(findings)


def step_values(metrics, marks):
    """The cost and models of each kind of step, from `## Steps` of `metrics.md`."""
    rows = table(section(metrics, "Steps"))
    if not rows:
        marks.append("no `## Steps`")
        return {kind: "" for kind in KINDS}
    values = {}
    for kind, steps in KINDS.items():
        matching = [row for row in rows if row.get("Step") in steps]
        if not matching:
            values[kind] = ""
            continue
        costs = [weighted(row.get("Cost")) for row in matching]
        models = sorted({model.strip() for row in matching for model in row.get("Model", "").split(",") if model.strip() not in ("", "–")})
        if None in costs or not models:
            marks.append(f"no cost or model of a {kind.lower()} step")
        values[kind] = ", ".join(filter(None, [tokens(sum(filter(None, costs))), ", ".join(models)]))
    if not values["Main session"]:
        marks.append("no main session in `## Steps`")
    return values


def run_row(root, folder, number, record, open_worktrees):
    session = record.get("session", "")
    pipeline = record.get("pipeline")
    read = f", pipeline `{pipeline[:7]}`" if pipeline and pipeline != record.get("commit") else ""
    ran_with = f"`{record.get('commit', '')[:7]}`{read}, {record.get('version', '')}<br>{cell(record.get('input'))}"
    empty = [""] * (5 + len(KINDS))
    branches = branches_of(root, session)
    if not branches:
        return [str(number), ran_with, *empty, f"Session `{session}` is on no branch."]
    if len(branches) > 1:
        names = ", ".join(f"`{branch}`" for branch in sorted(branches))
        return [str(number), ran_with, *empty, f"Session `{session}` is on several branches: {names}."]

    branch, metrics_path = next(iter(branches.items()))
    metrics = git(root, "show", f"{branch}:{metrics_path}") or ""
    marks = []
    time, cost, findings = summary_values(metrics, marks)
    steps = step_values(metrics, marks)
    start = re.search(r"^- \*\*Start commit\*\*: `([^`]+)`", metrics, re.M)
    if not start:
        marks.append("no start commit in `metrics.md`")
    elif not record.get("commit", "").startswith(start.group(1)) and not start.group(1).startswith(record.get("commit", "-")):
        marks.append(f"starts from `{start.group(1)}`, not the commit of its record")

    handover_path = os.path.dirname(metrics_path) + "/4-handover.md"
    handover = git(root, "show", f"{branch}:{handover_path}")
    checks = ""
    if handover is None:
        marks.append("no `4-handover.md`")
    else:
        checks = cell(section(handover, "Checks for the user") or "–")
    handover_cell = f"`{branch}`" if handover is None else f"`{branch}`<br>`{handover_path}`"
    if handover is not None and branch in open_worktrees:
        link = os.path.relpath(os.path.join(open_worktrees[branch], handover_path), folder)
        handover_cell = f"`{branch}`<br>[`{handover_path}`]({link})"
    return [str(number), ran_with, time, cost, findings, *steps.values(), checks, handover_cell,
            sentence("; ".join(marks)) if marks else ""]


def compare(arguments):
    root = checkout_root()
    folder = experiment_folder(root, arguments.experiment)
    options = read_options(folder)
    records = read_records(folder)
    open_worktrees = worktrees(root)

    # Sections follow the order of the options, then labels that only the record holds, such as of a removed option.
    labels = [option["label"] for option in options]
    labels += [label for label in dict.fromkeys(record["option"]["label"] for record in records) if label not in labels]
    lines = [
        f"# Comparison: {arguments.experiment}",
        "",
        "Generated by `experiment.py` of `snap-pipeline-experiment` from `options.json`, `runs.jsonl` and the branches of the runs. Do not edit.",
        "",
        "- **Ran with**: the commit the branch of the run starts from, the commit of `snap/` whose pipeline it read where "
        "that differs, the version of Claude Code and the input.",
        "- **Time** and **Cost**: of the whole run, from `## Summary` of its `metrics.md`.",
        "- **Findings**: the findings and the iterations of each stage, such as `Plan 7 / 2`.",
        "- **Make**, **Review**, **Resolve** and **Main session**: the cost of each kind of step and the models that ran it, "
        "from `## Steps` of its `metrics.md`. Review includes the checks of a resolve.",
        "- **Checks for the user**: from its `4-handover.md`.",
        "- **Handover**: the branch and the path of `4-handover.md`, linked while the branch has a worktree.",
    ]
    for label in labels:
        runs = [record for record in records if record["option"]["label"] == label]
        option = runs[0]["option"] if runs else next(option for option in options if option["label"] == label)
        lines += ["", f"## {label}", ""]
        if option.get("instructions"):
            lines += ["- **Instructions**:", "", *[f"  > {line}".rstrip() for line in option["instructions"].splitlines()], ""]
        else:
            lines.append("- **Instructions**: –")
        lines += [f"- **Model**: {option.get('model') or 'default'}", f"- **Effort**: {option.get('effort') or 'default'}", ""]
        if not runs:
            lines.append("No runs.")
            continue
        header = ["Run", "Ran with", "Time", "Cost", "Findings", *KINDS, "Checks for the user", "Handover", "Marks"]
        lines += ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
        for number, record in enumerate(runs, 1):
            row = run_row(root, folder, number, record, open_worktrees)
            if record["option"] != option:
                row[-1] = (row[-1] + " " if row[-1] else "") + "Ran with an option that differs from the one above."
            lines.append("| " + " | ".join(row) + " |")

    output = os.path.join(folder, "comparison.md")
    with open(output, "w") as file:
        file.write("\n".join(lines) + "\n")
    print(f"Wrote {output}: {len(records)} runs of {len(labels)} options.")


def main():
    parser = argparse.ArgumentParser(description="Start the runs of a pipeline experiment and compare them.")
    commands = parser.add_subparsers(dest="command", required=True)
    run_parser = commands.add_parser("run", help="start the runs of the input for each option of the experiment")
    run_parser.add_argument("experiment", help=f"the name of the experiment's folder in {EXPERIMENTS}")
    run_parser.add_argument("input", help="the run to do, such as an idea, an item id or a task description")
    run_parser.add_argument("--runs", type=int, default=1, help="the number of runs per option, 1 by default")
    compare_parser = commands.add_parser("compare", help="write comparison.md of the experiment")
    compare_parser.add_argument("experiment", help=f"the name of the experiment's folder in {EXPERIMENTS}")
    arguments = parser.parse_args()
    if arguments.command == "run":
        run(arguments)
    else:
        compare(arguments)


if __name__ == "__main__":
    main()
