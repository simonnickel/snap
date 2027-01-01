# Levels and Step Values

How much effort a pipeline run puts into an item: the limit of review iterations of each stage, and the model and the effort its subagents run with.

## Levels

A level is a file in [levels/](levels/), named after the level. It contains:

- **`name`** — The name of the level, which shows where the values of an item come from.
- **`when`** — When to choose the level, which a run shows when it asks.
- For each stage:
  - **`iterations`** — The most full reviews the stage gets, which is the limit of its refinement loop.
  - **`work`** (optional) — The `model` and the `effort` for making the stage and resolving findings.
  - **`reviews`** (optional) — The `model` and the `effort` for reviewing the stage and checking resolved findings.

In Claude Code, a `model` is `sonnet`, `opus`, `haiku` or `fable`, and an `effort` is `low`, `medium`, `high`, `xhigh` or `max`. Without one, the step uses that of the main session, which always keeps its own.

To change a level, edit its file. To add one, add a file. Both apply to every project, but not to an item that already has its own file. Afterward, run `step-values-test.py` next to the script of `snap-pipeline-stage`, which checks every level.

## Values of an item

The stages of an item read their values from `step-values.json` in the item's folder, which is a complete level. Without the file, they use `standard`.

- **From a level**: `snap-pipeline` copies the level given with `--level`, such as `--level basic`, or the one the user chooses. For a resumed run, another `--level` replaces the file for the remaining stages.
- **Of its own**: copy a level into the item's folder as `step-values.json`, then change its values and its `name`. A run without `--level` uses this file, and so does a single stage.

## Limits

- A step runs without its model and effort when one of them cannot be used, such as a misspelled model, and the run reports it.
- A misspelled `work`, `reviews`, `model` or `effort` in the file of an item counts as not set, without a message.
- The model and the effort of a level do not depend on those of the session:
  - `extended` raises the effort of Plan and Execution only in a session with an effort below `high`. At `high`, it is the same as `standard`, and above, it lowers the effort.
  - In a session on a cheaper model than Sonnet, the Handover gets more expensive with every level.
- A model is a family. Claude Code chooses the version, which is the one of the session if both are of the same family.
- In a session whose model has no effort, a step on another model without an effort of its own runs with the default effort of that model.
- A subagent that a step starts itself follows the subagent that started it.
- The environment variables of Claude Code keep their effect. `CLAUDE_CODE_SUBAGENT_MODEL_FORCE` and `CLAUDE_CODE_EFFORT_LEVEL` win over the values of the file, `CLAUDE_CODE_SUBAGENT_MODEL` and `CLAUDE_CODE_SUBAGENT_EFFORT` over the main session.
