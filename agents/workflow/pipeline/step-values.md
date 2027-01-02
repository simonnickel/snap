# Levels and Step Values

A level sets how thoroughly a pipeline run works on an item: which stages run, the model and the effort of each step, and how often each stage is reviewed at most.

## Levels

A level is a file in [levels/](levels/), named after the level. It contains:

- **`name`** — The name of the level, which shows where the values of an item come from.
- **`when`** — When to choose the level, which a run shows when it asks.
- For each stage:
  - **`work`** — The `model` and the `effort` for making the stage and resolving findings.
  - **`reviews`** — The `model` and the `effort` for reviewing the stage and checking resolved findings.
  - **`iterations`** — How many times, at most, the stage is reviewed and its findings are resolved.

With `"skip"` in place of these values, the level leaves out the stage. This works only for the Plan stage, since every other one always runs. Without a plan, the approach is not reviewed before the change is made, so a mistake in it is found only in the reviews of the Execution stage.

To change a level, edit its file. To add one, add a file. Both apply to every project, but not to an item that already has its own file. Afterward, run `step-values-test.py` next to the script of `snap-pipeline-stage`, which checks every level.

## Values of an item

- Each stage reads its values from `step-values.json` in the item's folder, or from `standard` if there is no file.
- A run creates the file as a copy of its level. For other values, edit it or create it before the run, and change its `name`.
- To run a stage that was skipped after all, replace its `"skip"` with values, such as those of `standard`, and run the stage on its own with its skill.

## Claude Code

- A `model` is `sonnet`, `opus`, `haiku` or `fable`. Claude Code chooses its version.
- An `effort` is `low`, `medium`, `high`, `xhigh` or `max`.
- Claude Code replaces a model or an effort that its settings do not allow. The run reports a step that ran with another one than its level sets.
- A subagent that a step starts itself follows the subagent that started it.
- The environment variables `CLAUDE_CODE_SUBAGENT_MODEL_FORCE` and `CLAUDE_CODE_EFFORT_LEVEL` win over the values of the file.
