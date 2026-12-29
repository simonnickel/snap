# Levels and Step Values

How much effort a pipeline run puts into an item: the level it uses, and which model and which effort its subagents run with.

## Levels

A level sets the following for each stage:

- **`iterations`** — The most full reviews the stage gets, which is the limit of its refinement loop.
- **`work`** — The `model` and the `effort` for making the stage and resolving findings.
- **`reviews`** — The `model` and the `effort` for reviewing the stage and checking resolved findings.

Each level is a file in [levels/](levels/), named after the level. It holds everything the level sets and, as `when`, the text that helps the user choose it.

- **Change a level**: edit its file. This applies to every project, and also to an item that already uses the level.
- **Add a level**: add a file with all stages, such as a copy of another level. The skills and the scripts find it by its name.
- **`standard`** applies wherever no level is set, so it has to exist.

After changing or adding a level, run `step-values-test.py` next to the script of `snap-pipeline-stage`, which checks every level.

### Level of an item

- `snap-pipeline` sets the level with `--level`, such as `--level basic`. Without it, a run asks for the level, or uses `standard` when it cannot ask.
- The level is kept in `step-values.json` in the item's folder, so a resumed run and a stage run on its own use it.
- A resumed run replaces it for the remaining stages with another `--level`.
- A stage of an item without a level uses `standard`. A single stage has no `--level`, but its `--set` can change the model and the effort.

## Models and efforts

In Claude Code, a `model` is `sonnet`, `opus`, `haiku` or `fable`, and an `effort` is `low`, `medium`, `high`, `xhigh` or `max`.

Both can also be:

- **`session`** — The one of the main session, such as to override the level for one run.
- **`null`** — Not set, so the next entry of the [order](#order) applies. Only in the file of a level or an item, not in a `--set`.

### Overriding a level

- **For one run**: give `snap-pipeline` a `--set` for each value, such as `--set plan.reviews.model=sonnet`. This override is kept in `step-values.json` in the item's folder, next to the level, and applies to every later stage of the item, until a `--set` for a resumed run replaces it. It stays when the level is replaced.
- **For one stage**: give `snap-pipeline-stage` or the skill of the stage a `--set` without the stage, such as `--set reviews.model=sonnet`. It applies only to that call.

A `--set` does not take the number of iterations. Another number needs a level of its own.

### Order

For each model and each effort, the first of these that sets it wins:

1. `--set` of a single stage.
2. The override of the item.
3. The level of the item.
4. The main session, which always keeps its own model and effort.

## Values that cannot be used

A run or a stage continues without a value that cannot be used and reports it:

- **A level that does not exist or whose file cannot be read**, such as one renamed since it was kept: it counts as none.
  - With such a `--level`, a run uses the level kept with the item.
  - Without a kept level that can be used, a run asks for the level or uses `standard`, and a single stage uses `standard`.
  - If the file of `standard` itself cannot be read where it applies, a stage runs without parameters and with the default limit of `snap-refinement-loop`.
- **A `--set` that cannot be read**, such as one without a value: it is left out, and the others apply.
- **A model or an effort that cannot be used**, such as a misspelled model: the step runs without its parameters.
- **A `step-values.json` of an item that cannot be read**: the item counts as one without a level and overrides, so `standard` applies. Nothing can be kept until the file is fixed or removed.

## Limits

- The model and the effort of a level do not depend on those of the session:
  - `extended` raises the effort of Plan and Execution only in a session with an effort below `high`. At `high`, it is the same as `standard`, and above, it lowers the effort.
  - In a session on a cheaper model than Sonnet, the Handover gets more expensive with every level.
- A model is a family. Claude Code chooses the version, which is the one of the session if both are of the same family.
- In a session whose model has no effort, a step on another model without an effort of its own runs with the default effort of that model.
- A subagent that a step starts itself follows the subagent that started it.
- The environment variables of Claude Code keep their effect. `CLAUDE_CODE_SUBAGENT_MODEL_FORCE` and `CLAUDE_CODE_EFFORT_LEVEL` win over the values set here, `CLAUDE_CODE_SUBAGENT_MODEL` and `CLAUDE_CODE_SUBAGENT_EFFORT` over the main session.
