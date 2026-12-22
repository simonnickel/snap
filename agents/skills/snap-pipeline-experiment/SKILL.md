---
name: snap-pipeline-experiment
description: Run an experiment of the current project that compares pipeline runs of the same input under different options, such as other instructions, models or efforts, and record the comparison and its judgment. Use for requests to run, continue or compare a pipeline experiment, or to test a change to the pipeline by its runs.
argument-hint: [experiment] [inputs] [--runs n]
---

`scripts/experiment.py` of this skill starts the runs. Its docstring describes the experiment's folder, its options, what a run does and how a change to the pipeline is tested.

## Phase 1: Gather context

- Take the experiment's name, the inputs of its runs and the number of runs per option from the arguments. Ask the user for what is missing.
- Call the script from the checkout whose commit the runs start from, the same one for every call of an experiment, as described in its docstring.
- For an existing experiment, read its `options.json`, `runs.jsonl`, `notes.md` and `comparison.md`.
- For a new experiment:
  - Draft `options.json` from the user's request, with a baseline option unless the user says otherwise.
  - Draft `notes.md` with the question the experiment answers and the result that would decide it, such as "no additional problems in the final change, at a lower cost".
- Recommend at least two inputs with two runs per option when the result decides about a change to the pipeline, since a single run shows only a large difference. The inputs belong to the repository of the checkout, so inputs of another repository need an experiment there.

## Phase 2: Run

- Present the question, the deciding result, the options, the inputs, the number of runs and the estimated cost from earlier runs of the same inputs with the same model and effort, or state that the cost is unknown.
- Ask the user to confirm before starting, since every run is a full pipeline run.
- For a change to the pipeline that the experiment tests, make sure it is committed and named in the `commit` of its option, as described in the docstring, and record it in `notes.md`.
- Start the script in the background, with one call per input, one after the other, and report when the last one ends, with the sessions that failed.

## Phase 3: Compare

- Read the result of each run and, from its branch without a checkout, `metrics.md` and `4-handover.md`.
- Write `comparison.md`, with the settings of each option as recorded in `runs.jsonl` and for each of its runs the values below. Keep the existing entry of a run whose branch no longer exists.
  - The input, the commits, the version of Claude Code and the branch.
  - The cost, from its result. If the result is empty or the run was resumed, take the cost from `metrics.md` and state its unit, which differs.
  - The time, the findings and iterations of each stage, and the models, the efforts and the share of the cost of the make, review (including `check`) and resolve steps and the main session, from `metrics.md`.
  - The result of each check in `## Checks` of its input, for an input of `docs/experiments/inputs/`, checked against its change.
  - The checks left to the user, from `4-handover.md`.
  - What makes it hard to compare, such as a failed or resumed session, a missing document, another start commit than recorded, an instruction of its option that it did not follow or a run that read `docs/experiments/`, as described in `docs/experiments/inputs/README.md`.
- Ask the user to judge the handovers and changes of the runs, with a link to each handover and without naming the option of a run.
- Present the comparison and what it says about the question. Name a difference that the number of runs does not support.
- Record the judgment in `notes.md`.
- Check `results/` for private content, such as in the final message or a denied tool call, then commit the experiment's folder.

## Constraints

- Does not clean up the branches or worktrees of the runs. They are cleaned up only after the commit of the experiment's folder, since `comparison.md` then holds the only copy of their metrics and checks.
