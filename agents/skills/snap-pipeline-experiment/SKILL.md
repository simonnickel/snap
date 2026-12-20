---
name: snap-pipeline-experiment
description: Run an experiment of the current project that compares pipeline runs of the same input under different options, such as other instructions, models or efforts, and record the comparison and its judgment. Use for requests to run, continue or compare a pipeline experiment, or to test a change to the pipeline by its runs.
argument-hint: [experiment] [input] [--runs n]
---

`scripts/experiment.py` of this skill starts the runs and compares them. Its docstring describes the experiment's folder, its options, what a run and a comparison do and how a change to the pipeline is tested.

## Phase 1: Gather context

- Take the experiment's name, the input of its runs and the number of runs per option from the arguments. Ask the user for what is missing.
- Call the script from the checkout whose commit the runs start from, the same one for every call of an experiment, as described in its docstring.
- For an existing experiment, read its `options.json`, `runs.jsonl` and notes.
- For a new experiment, draft `options.json` from the user's request, with a baseline option unless the user says otherwise.

## Phase 2: Run

- Present the options, the input, the number of runs and the estimated cost from earlier runs of the same input, or state that the cost is unknown.
- Ask the user to confirm before starting, since every run is a full pipeline run.
- For a change to the pipeline that the experiment tests, set it up as described in the docstring and record it in the notes of the experiment.
- Start `run` in the background and report when it ends, with the sessions that failed.
- Restore the setup of a tested change once the runs end.

## Phase 3: Compare

- Write `comparison.md` with `compare`.
- Present the comparison table and the runs with a mark.
- Ask the user to judge the handovers and changes of the runs, with a link to each handover.
- Record the judgment in the notes of the experiment.
- Commit the experiment's folder.

## Constraints

- Does not clean up the branches or worktrees of the runs. Their cleanup follows the commit of the experiment's folder, as the docstring of the script describes.
