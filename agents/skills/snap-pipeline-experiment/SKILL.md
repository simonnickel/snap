---
name: snap-pipeline-experiment
description: Run an experiment of the current project that compares pipeline runs of the same input under different options, such as other instructions, models or efforts, and record the comparison and its judgment. Use for requests to run, continue or compare a pipeline experiment, or to test a change to the pipeline by its runs.
argument-hint: [experiment] [inputs] [--runs n]
---

`scripts/experiment.py` of this skill starts the runs. Its docstring describes the experiment's folder, its options, what a run does and how a change to the pipeline is tested.

## Phase 1: Gather context

- Take the experiment's name, the inputs of its runs and the number of runs per option from the arguments. Ask the user for what is missing.
- Without an experiment in the arguments, recommend one of `snap/docs/experiments/ideas.md`.
- Unless the user names other inputs, recommend prepared ones of `snap/docs/experiments/inputs/`. Choose them and check them against the current code as described in `## Choosing inputs` of the README of that folder.
- Call the script from the checkout whose commit the runs start from, for a prepared input a checkout of its `Package:`. Use the same one for every call of an experiment, as described in its docstring.
- For an existing experiment, read its `options.json`, `runs.jsonl`, `notes.md` and `comparison.md`.
- For a new experiment:
  - Name its folder `<date>-<name>`, such as `2026-12-22-setup-test`, so repeating it later does not add to the old runs.
  - Draft `options.json` from the user's request, with a baseline option unless the user says otherwise.
  - Draft `notes.md` with the question the experiment answers and the result that would decide it, such as "no additional problems in the final change, at a lower cost".
- For an input that is not a prepared one, write its checks into `notes.md` before its first run, as described in `## Judging a result` of `snap/docs/experiments/README.md`.
- Recommend at least two inputs with two runs per option when the result decides about a change to the pipeline, since a single run shows only a large difference. The runs of an experiment work in one repository, so inputs of different packages need an experiment in each.

## Phase 2: Run

- Present the question, the deciding result, the options, the inputs, the number of runs and the estimated cost from earlier runs of the same inputs with the same model and effort, or state that the cost is unknown.
- Ask the user to confirm before starting, since every run is a full pipeline run.
- For a change to the pipeline that the experiment tests, make sure it is committed and named in the `commit` of its option, as described in the docstring, and record it in `notes.md`.
- For a prepared input, pass the text of its idea to the script, not the name of its file, as described in `## Starting a run` of `snap/docs/experiments/inputs/README.md`.
- Start the script in the background, with one call per input, one after the other, and report when the last one ends, with the sessions that failed.

## Phase 3: Compare

- Read the result of each run and, from its branch without a checkout, `metrics.md` and `4-handover.md`.
- Write `comparison.md`, with the settings of each option as recorded in `runs.jsonl` and for each of its runs the values below. Keep the existing entry of a run whose branch no longer exists.
  - The input, the commits, the version of Claude Code and the branch.
  - The cost, from its result. If the result is empty or the run was resumed, take the cost from `metrics.md` and state its unit, which differs.
  - The time, the findings and iterations of each stage, and the models, the efforts and the share of the cost of the make, review (including `check`) and resolve steps and the main session, from `metrics.md`.
  - The result of each check of its input, from `## Checks` of a prepared input or from `notes.md`, checked against its change as described in `snap/docs/experiments/inputs/README.md`. For a flawed idea, its documents and the final message in its result count as well.
  - The checks left to the user, from `4-handover.md`.
  - The learnings, from `4-handover.md`.
  - What makes it hard to compare, such as a failed or resumed session, a missing document that the final message does not explain, another start commit than recorded, an instruction of its option that it did not follow or a run that saw earlier runs or `docs/experiments/`, as described in `snap/docs/experiments/inputs/README.md`.
- Ask the user to judge the change of each run that is not left out, as described in `snap/docs/experiments/README.md`. Introduce it with a link to its handover, or with its final message if it has none, and do not name its option. For a flawed idea, ask about what the run says about the idea as well.
- Present the comparison and what it says about the question. Name a difference that the number of runs does not support, and ask whether to start further runs when a run was left out.
- Record the judgment in `notes.md`.

## Phase 4: Learn

- Look for problems the runs show in the setup. Start from `comparison.md`, with the learnings of the runs, and from the final message, `metrics.md` and the findings files of each run. Read a transcript only where they point to a problem.
  - **Experiment**: what made the runs hard to compare or had to be collected by hand.
  - **Pipeline**: failed tool calls, instructions that were not followed, findings an earlier stage should have caught and costly steps without a finding.
  - **Input**: a check that is unclear, that a good solution fails or that every run passes.
- Present each finding with its evidence and the file it would change. If the runs show none, say so.
- Propose a fix for a problem of the experiment or an input. Add any other problem to a new or existing idea in `docs/todo/ideas.md` of the repository it belongs to, with the runs that show it.
- Recommend which of these ideas to work on first, and whether its change is worth an experiment.
- If the experiment answers the question of an entry in `snap/docs/experiments/ideas.md`, remove the entry.
- Check `results/` for private content, such as in the final message or a denied tool call, then commit the experiment's folder.
- List what the runs left behind and recommend what to keep, such as ideas a run added to the TODO list on its branch.

## Constraints

- Does not clean up the branches or worktrees of the runs. They are cleaned up only after the commit of the experiment's folder, since `comparison.md` then holds the only copy of their metrics and checks.
