# Model and Effort per Step

Which model and which effort the subagents of a pipeline run use, and how to set them. Without any value set, every subagent follows the main session, which always keeps its own model and effort.

## Values

Each stage (`task`, `plan`, `execution` and `handover`) has a `model` and an `effort` for two kinds of steps:

- **`work`** — Making the stage, its self-review and resolving findings, including the user's feedback.
- **`reviews`** — Each review and each check of a resolve.

A `model` is `sonnet`, `opus`, `haiku` or `fable`, an `effort` is `low`, `medium`, `high`, `xhigh` or `max`. Each value can be set on its own. A model without an effort runs with the effort of the main session.

## Setting a value

### For every run

Change [step-values.json](step-values.json), the configuration for all projects. `null` is not set. This example runs the reviews of the Plan stage on Sonnet:

```json
"plan": {
    "work": { "model": null, "effort": null },
    "reviews": { "model": "sonnet", "effort": null }
}
```

A run reads the configuration of the checkout its skills are linked to, not the one of the item's worktree.

### For one run

Give `snap-pipeline` a `--set` for each value to override:

```
/snap-pipeline error-handling --set plan.reviews.model=sonnet --set execution.work.effort=high
```

- The override is kept in `step-values.json` in the item's folder and applies to every later stage of the item, also in a resumed run or a stage run on its own. The file has the format of the configuration and holds only the overridden values.
- A `--set` when resuming the run replaces the kept value.

### For one stage

Give `snap-pipeline-stage` or the skill of the stage a `--set` without the stage. It applies only to that call and is not kept.

```
/snap-pipeline-2-plan error-handling --set reviews.model=sonnet
```

A review or a refinement loop that the user starts directly, such as with `snap-pipeline-review`, uses none of these values.

## Order

The first of these that sets a value wins:

1. `--set` of a single stage.
2. The override of the item.
3. The configuration.
4. The main session.

The value `session` in `--set` or the override skips the configuration, so the step follows the main session.

### Environment variables

The variables of Claude Code keep their effect. One with a value that Claude Code ignores, such as a misspelled effort, does not count:

- **`CLAUDE_CODE_SUBAGENT_MODEL_FORCE`** — Wins over every `model` set here.
- **`CLAUDE_CODE_EFFORT_LEVEL`** — Wins over every `effort` set here.
- **`CLAUDE_CODE_SUBAGENT_MODEL`** — Applies to a step without a `model`, instead of the main session. On another model than the one of the session, a step without an `effort` then runs with the default effort of that model.
- **`CLAUDE_CODE_SUBAGENT_EFFORT`** — Applies to a step without an `effort`, instead of the main session.

## A value that cannot be used

A value that is unknown, or that the settings of Claude Code block or cap, stops the run with a message that names it. The run can be resumed with another value.

- The values are tried out at the start with a small subagent for each distinct pair of model and effort, since Claude Code replaces a blocked or capped value without a message.
- Each subagent of a step is checked as well once it returns, so a value that becomes unusable during the run stops it there.
- A value that an environment variable wins over and an effort taken from the main session are not checked.

`metrics.md` of the item shows the model and the effort each step ran with. The subagents that try out a value count toward the main session there, so its row can list their models and efforts as well.

## Limits

- A model is a family, not a version. Claude Code chooses the version. In a session on the same family, it is the one of the session.
- In a session whose model has no effort, a step on another model without an effort of its own runs with the default effort of that model.
- A subagent that a step starts itself has no value of its own. It follows the subagent that started it.
- Trying out a value costs the start of a subagent, about 15k to 17k tokens. It costs more for an effort without a model, since that subagent loads the project instructions as well. Without any value set, nothing is tried out.
