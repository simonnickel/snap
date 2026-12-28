# Model and Effort per Step

Which model and which effort the subagents of a pipeline run use, and how to set them.

## Values

Each stage of a run has a `model` and an `effort` for two kinds of steps:

- **`work`** — Making the stage and resolving findings.
- **`reviews`** — Reviewing the stage and checking resolved findings.

In Claude Code, a `model` is `sonnet`, `opus`, `haiku` or `fable`, and an `effort` is `low`, `medium`, `high`, `xhigh` or `max`.

Both can also be:

- **`session`** — The one of the main session, such as to override the configuration for one run.
- **`null`** — Not set, so the next entry of the [order](#order) applies. Only in `step-values.json`, not in a `--set`.

A step runs without a value that cannot be used, such as a misspelled model, and the run reports it.

## Setting a value

- **For every run**: change [step-values.json](step-values.json), the configuration for all projects.
- **For one run**: give `snap-pipeline` a `--set` for each value, such as `--set plan.reviews.model=sonnet`. This override is kept in `step-values.json` in the item's folder and applies to every later stage of the item, until a `--set` for a resumed run replaces it.
- **For one stage**: give `snap-pipeline-stage` or the skill of the stage a `--set` without the stage, such as `--set reviews.model=sonnet`. It applies only to that call.

## Order

For each model and each effort, the first of these that sets it wins:

1. `--set` of a single stage.
2. The override of the item.
3. The configuration.
4. The main session, which always keeps its own model and effort.

## Limits

- A model is a family. Claude Code chooses the version, which is the one of the session if both are of the same family.
- In a session whose model has no effort, a step on another model without an effort of its own runs with the default effort of that model.
- A subagent that a step starts itself follows the subagent that started it.
- The environment variables of Claude Code keep their effect. `CLAUDE_CODE_SUBAGENT_MODEL_FORCE` and `CLAUDE_CODE_EFFORT_LEVEL` win over the values set here, `CLAUDE_CODE_SUBAGENT_MODEL` and `CLAUDE_CODE_SUBAGENT_EFFORT` over the main session.
