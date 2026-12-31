# Task: Model and Effort per Step

## Goal

- The model and the effort of the subagents of a pipeline run can be configured per stage, separately for its work and its reviews.
- A run can override single values of the configuration when it starts.
- Without any configured value, a run behaves as it does now.

## Motivation

- Right now all steps of a run share the model and the effort of the session it was started in, although they differ in how much they need and cost. In 22 experiment runs, all on Opus 5.6 with medium effort, the reviews made up 42% of the cost, resolving their findings 10% and the first version of the change in Execution, including its self-review, 11%.
- A cheaper model for some steps may lower the cost at the same quality. With Sonnet 5.6 in the reviews, an experiment cost 3% more for a small fix and 19% less for a change with design decisions, and passed the same checks. With 3 runs each, where the runs without Sonnet already differed by 22% for the second change, it did not settle the question.
- Other ideas in [ideas.md](../../ideas.md) need it: "Pipeline levels" sets the model and the effort of each step by level, and "Simpler Handover" uses a cheaper model for one stage.

## Requirements

### What can be configured

- Each of the four stages has a model and an effort for its work and for its reviews.
  - The work is every step of the subagent that makes the stage: making it, the self-review and resolving findings, including the user's feedback. A fresh subagent that replaces it uses the same values.
  - The reviews are each full review and each check of a resolve.
- Each value can be set on its own. A model or an effort that is not set follows the main session.
  - This also holds for the effort of a step on another model. According to the documentation of Claude Code, such a subagent does not get the effort of the session by itself. If trying it out shows that the effort cannot follow the session, the configuration states which one applies instead.
- The main session keeps the model and the effort it was started with.

### Where the values come from

- The configuration lives in one place, so changing a value needs no change to the text of several skills or stage definitions.
- The values of a run apply in this order: the override of the run, the configuration, the main session.
  - The environment variables of Claude Code that set the model or the effort of subagents keep their effect, also where one wins over a configured value. The documentation of the configuration names them.
- An override names only the values it changes, and works the same in both modes of a run and in a headless one.
- A stage run on its own with `snap-pipeline-stage` uses the configuration as well and accepts the same override.
- A skill the user calls directly instead of through `snap-pipeline-stage`, such as `snap-pipeline-review` or `snap-refinement-loop`, does not use the configuration.
- The override given to a run is kept with the item and applies to every later stage of it, also when the run is resumed in another session or a stage is run on its own. A value given when resuming the run replaces the kept one. A value given to a single stage wins for that stage and is not kept.
- A value of the configuration or an override that cannot be used, such as an unknown model or one that the settings of Claude Code do not allow, stops the run with a message that names it, in every mode and in a headless run.
  - The values are checked at the start, before the first step. A value that only turns out to be unusable when a subagent is started stops the run there, and the run can be resumed with another value.
  - The same holds for a stage run on its own.

### Result

- The configuration is committed with no value set, so every step follows the main session until the user sets one.
- `metrics.md` shows for each step the model and the effort it ran with, so a run confirms that the configured values were applied. It already has the columns.
- The documentation says where the configuration is, how to change it and how to override it for a run.

## References

- [snap-pipeline](../../../../agents/skills/snap-pipeline/SKILL.md) starts a run, and [snap-pipeline-stage](../../../../agents/skills/snap-pipeline-stage/SKILL.md) and [snap-refinement-loop](../../../../agents/skills/snap-refinement-loop/SKILL.md) define which subagent does which step.
- `agents/skills/snap-pipeline/scripts/metrics.py` records the model and the effort of each step. Its `PRICES` lists the models it has a price for, and it counts another one at the price of `claude-opus-5-6` with a warning.
- [Subagents in Claude Code](https://code.claude.com/docs/en/sub-agents), read on 2026-12-28 and not tried out:
  - The model and the effort of a subagent can be set in its agent definition or as a parameter when it is started. The parameter wins over the definition.
  - A subagent that is continued with a message keeps both.
  - `CLAUDE_CODE_EFFORT_LEVEL` wins over the effort of both the agent definition and the parameter.
  - With `CLAUDE_CODE_SUBAGENT_MODEL_FORCE`, Claude Code ignores the model of an agent definition and takes no model as a parameter.
  - `CLAUDE_CODE_SUBAGENT_MODEL` and `CLAUDE_CODE_SUBAGENT_EFFORT` apply to a subagent without a value of its own.
  - Claude Code replaces a model that the setting `availableModels` blocks by another one, so the run has to notice it itself.
- In Claude Code 2.1.358, the parameter `model` of the Agent tool takes only a family name, such as `sonnet`, not a full model id. An agent definition takes both, according to the documentation.
- [agent-setup.md](../../../suite/agent-setup.md) describes how the skills reach a project. The setup links no agent definitions.
- [experiments.md](../../../experiments.md) describes where the experiments live. The one with Sonnet in the reviews is `records/2026-12-24-without-plan-and-sonnet-reviews/` in `snap-experiments`. It set the model through instructions in the prompt of the run.
- The idea "Tools per step" in [ideas.md](../../ideas.md) could use the same agent definitions, but is not part of this item.

## Decisions

### Does the item change the model or the effort of any step?

- **Options**:
  - Only make them configurable, with every step following the main session.
  - Also set cheaper values, such as Sonnet for the reviews.
- **Choice**: Only make them configurable.
- **Reason**: The experiments do not show a clear win. Sonnet in the reviews saved cost for only one of two inputs, with 3 runs each, and effort `high` against `medium` is undecided as well. Which values are best is a question for further experiments.

### Can a run override single values?

- **Options**:
  - No, a run always uses the configuration. This is the simplest one.
  - Yes, given at the start of the run.
- **Choice**: Yes, given at the start of the run.
- **Reason**: Items differ in how much they need, such as a small fix and a change with design decisions, so one set of values does not have to fit every run. Without an override, trying a value would change the shared configuration, which every other run started meanwhile reads as well.

### Can a project have its own configuration?

- **Options**:
  - One configuration in `snap/` for all projects.
  - A configuration in `snap/` that each project can override.
- **Choice**: One configuration in `snap/` for all projects.
- **Reason**: The steps are the same in every project, and what a run needs depends on its item, which the override of the run covers. A layer per project can be added later without changing the others.

### What happens with a value that cannot be used?

- **Options**:
  - Continue with the value of the main session and report it.
  - Ask the user for another value.
  - Stop the run.
- **Choice**: Stop the run.
- **Reason**: Nobody can answer in an autonomous or headless run, and continuing can make the run cost more than the user chose. Checking the values at the start keeps the work lost to a stop small, and the documents allow the run to resume.

### Are making a stage and resolving its findings configured separately?

- **Options**:
  - Together, as the work of the stage.
  - Separately, with a fresh subagent for resolving when the values differ.
- **Choice**: Together, as the work of the stage.
- **Reason**: The subagent that makes a stage also resolves its findings, since it knows the reasons behind its choices, and it keeps its model when it is continued. Resolving made up only 10% of the cost, so a cheaper model there saves less than that knowledge is worth.
