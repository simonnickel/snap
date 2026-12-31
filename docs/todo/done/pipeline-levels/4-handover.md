# Handover: Pipeline Levels

## Summary

- Items differ in how much effort they need, but the number of review iterations was the same for every run, and models and efforts had to be set one by one with `--set`. Now a single choice sets all of them.
- A pipeline run has a level, which sets the limit of review iterations and the model and the effort of the work and the reviews of each stage. [step-values.md](../../../../agents/workflow/pipeline/step-values.md) describes how to choose, change, add and override a level, and what to know about it, such as values that cannot be used.
- Each level is one file in `agents/workflow/pipeline/levels/`, which also holds when to choose it. Together, they replace `agents/workflow/pipeline/step-values.json` and the limits in `snap-pipeline-stage`:
  - **`basic`**: one review iteration for every stage.
  - **`standard`**: the limits as before (Task 1, Plan 2, Execution 3, Handover 1).
  - **`extended`**: like `standard`, with the effort `high` for Plan and Execution. It raises the effort only in a session below `high`, and lowers it in one above.
- Every level makes and reviews the Handover with Sonnet. Apart from that, a step without a value still follows the main session.
- `snap-pipeline` takes the level with `--level`. Otherwise, it uses the one kept with the item, asks the user, or uses `standard` when it cannot ask. It also asks with `--autonomous`.
- The level is kept in `step-values.json` in the item's folder, next to the overrides given with `--set`, which win over it. A resumed run and a stage run on its own use it.
- `metrics.md` has a field **Configuration** with the level and the overrides. A run that changes them lists each combination.
- A level or a `--set` that cannot be used is reported before the first stage, or the first step of a single stage, and again in the final report.
- Changed behavior of `step-values.py`, which a test described as intended before:
  - A `--set` without a value made it fail and keep nothing. Now any `--set` that cannot be read is left out with a note, and the other values apply or are kept.
  - It worked without its configuration file. Now it fails when the file of `standard` cannot be read where that level applies, so the stage runs without parameters and with the default limit of `snap-refinement-loop`.
- The ideas "Run without a plan" and "Simpler Handover" in [ideas.md](../../ideas.md) refer to the documented levels, and the second one no longer proposes the cheaper model.
- The tests of both scripts pass, and headless trial runs confirmed the behavior of the skills, as [3-execution.md](3-execution.md) records.

## Decisions to check

### Task

- **Who decides how much effort an item gets?** The user chooses a level.
- **Where are the levels configured?** One file per level. Together, they replace `step-values.json`.

### Plan

- **Where is the level of an item kept?** In `step-values.json` in the item's folder, next to the overrides.
- **Can `--set` change the number of review iterations?** No, only the level sets it.
- **Which number of iterations does `basic` have?** One for every stage.
- **Which effort does `extended` use?** `high` for the work and the reviews of Plan and Execution.
- **Which steps of the Handover use the cheaper model?** Work and reviews, with Sonnet.
- **What happens with a level that does not exist?** Treat it as no level, so the run asks or uses `standard`, and report it.
- **What happens with a `--set` that cannot be read?** The script leaves the value out with a note.
- **What does `metrics.md` show when a resumed run changes the level or an override?** Each combination of a level and its overrides, in the order they were set.

### Execution

- **Where does a run report what it could not use?** Before the first stage, and again in the final report of the run or the stage.
- **What counts as a file of the item that cannot be read?** Not only one that is no valid JSON, but also one with another structure, such as `"plan": "haiku"`.

## Checks for the user

- **An interactive run without `--level`**, since the trial runs were headless and cannot show a question:
  - Do: before the merge, let the worktree of this item read itself, as described in [agent-setup.md](../../../suite/agent-setup.md#snap-itself). In a new session there, start `/snap-pipeline <item-id>` on an item without a level. Interrupt it after the first stage has started, and resume it in the worktree it created without `--level`.
  - Afterward: remove the branch and the worktree of the trial. If the worktree of this item stays in use, let it read the main worktree again, with the same script and the main worktree as `--checkout`.
  - Expect: the run asks for the level and shows when to choose each one. The resumed run does not ask for it again.
- **`docs/questions.md` of `snap-experiments`**, which is in another repository:
  - Do: look at the experiment "In the main session", which names `step-values.json` as the file that has to name `opus`.
  - Expect: it still refers to the removed configuration. The values are now in the file of the level the experiment uses, such as `agents/workflow/pipeline/levels/standard.json`.
- **`docs/benchmark.md` of `snap-experiments`**:
  - Do: look at the level "Thorough", which groups the results.
  - Expect: no level has this name. `standard` has the same limits of review iterations, but makes and reviews the Handover with Sonnet, so its runs are not directly comparable with the rows there.

## Learnings

- **The output of a headless session records progress messages as `thinking`.** An evaluation that leaves them out misses what the session reported while it worked.
  - **Evidence**: Trial runs 4 and 5 were at first read as failed, since the reports before the first step seemed to be missing. Two rewordings of the skills and the script were made for it and taken back, as `## Metrics` of [3-execution.md](3-execution.md) records.
  - **Change**: State it in `docs/suite/claude-code-behavior.md`, along with the final message being the only one `claude -p` prints by default.
