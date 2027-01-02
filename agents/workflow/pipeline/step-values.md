# Levels and Step Values

A level sets how thoroughly a pipeline run works on an item: which stages run, the model and the effort of each step, and how often each stage is reviewed at most.

## Levels

A level is a file in [levels/](levels/), named after the level. It contains:

- **`name`** — The name of the level, which shows where the values of an item come from.
- **`when`** — When to choose the level, which a run shows when it asks.
- For each stage, `"skip"` to leave it out, as described in [Skipping a stage](#skipping-a-stage), or:
  - **`work`** — The `model` and the `effort` for making the stage and resolving findings.
  - **`reviews`** — The `model` and the `effort` for reviewing the stage and checking resolved findings.
  - **`iterations`** — How many times, at most, the stage is reviewed and its findings are resolved.

To change a level, edit its file. To add one, add a file. Both apply to every project, but not to an item that already has its own file. Afterward, run `step-values-test.py` next to the script of `snap-pipeline-stage`, which checks every level.

## Values of an item

- Each stage reads its values from `step-values.json` in the item's folder, or from `standard` if there is no file.
- A run creates the file as a copy of its level. For other values, edit it or create it before the run, and change its `name`.

## Skipping a stage

A stage set to `"skip"`, such as `"plan": "skip"`, is left out, in a level or in the file of a single item. What this means for the other stages is described in `### Skipped stages` of [pipeline-overview.md](pipeline-overview.md).

- Every combination is possible, also one that leaves out every stage. Nothing checks whether it is useful.
- Nobody makes the outputs of a skipped stage. What is needed of them is left to the user, such as:
  - Removing the idea of the item from `ideas.md`. Until then, `snap-pipeline-pick` offers it again.
  - Moving the item's folder to `done/`.
- A document that already exists when its stage is skipped is kept, also an unfinished one, and the stage counts as made. Delete the document before the run to skip the stage.
- Until a stage that runs has recorded what to do, no document of the item states it. To resume a run or to run a stage on its own before that, write what to do into `1-task.md` first.
- The values of an item also apply to a stage run on its own. To make a skipped stage after all, replace its `"skip"` in `step-values.json` with values and run the stage on its own.

## Claude Code

- A `model` is `sonnet`, `opus`, `haiku` or `fable`. Claude Code chooses its version.
- An `effort` is `low`, `medium`, `high`, `xhigh` or `max`.
- Claude Code replaces a model or an effort that its settings do not allow. The run reports a step that ran with another one than its level sets.
- A subagent that a step starts itself follows the subagent that started it.
- The environment variables `CLAUDE_CODE_SUBAGENT_MODEL_FORCE` and `CLAUDE_CODE_EFFORT_LEVEL` win over the values of the file.
