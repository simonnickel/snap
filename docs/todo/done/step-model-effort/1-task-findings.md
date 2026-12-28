# Task Findings: Model and Effort per Step

## Review 1

- **Found**: 4
- **Resolved**: The task now covers the environment variables and settings of Claude Code, stops a run on a value that cannot be used and keeps the override of a run with the item. The rule for skills called directly is worded by its condition.

### 1.1 Environment variables that change the model or the effort are not covered

- **Kind**: uncovered situation
- **Location**: `## Goal`, third bullet, `### Where the values come from` and `## References`
- **Problem**: The task states the order override, configuration, main session. According to the [documentation](https://code.claude.com/docs/en/sub-agents) it references, environment variables change this at both ends:
  - `CLAUDE_CODE_SUBAGENT_MODEL` and `CLAUDE_CODE_SUBAGENT_EFFORT` apply to a subagent without a value of its own, before the session's. With one of them set, a run without a configured value does not use the model or the effort of the main session, so the two halves of the third goal ("behaves as it does now" and "every subagent uses the model and the effort of the main session") contradict each other.
  - `CLAUDE_CODE_EFFORT_LEVEL` and `CLAUDE_CODE_SUBAGENT_MODEL_FORCE` win over a configured value, so it is silently not applied. The references name only the first of the two, and only as winning over the agent definition, although it wins over the parameter as well.
- **Suggestion**: State in one requirement that the environment variables of Claude Code keep their effect, and word the third goal as behaving as now. Complete the reference with the four variables.
- **Doubt**: The variables are set only on purpose, and `metrics.md` shows the values that applied.
- **Resolution**: Fixed as suggested, with settings covered as well, since `availableModels` can replace a model. The four variables were checked against the documentation.

### 1.2 What happens after an unusable value is reported is open

- **Kind**: uncovered situation
- **Location**: `### Where the values come from`, last bullet
- **Problem**: The run "says so before the first step that needs it", but the task does not state whether it then stops, asks or continues with another value. In an autonomous or headless run nobody can answer, so continuing after a message is close to the silent replacement the requirement rules out, and stopping late in a run, such as before the Handover, wastes the work until then. Two solutions could behave in opposite ways and both meet the requirement.
- **Suggestion**: State the outcome for both modes and a headless run, such as checking all values at the start of the run and stopping there. Cover a value that only turns out to be unusable when a subagent is started.
- **Resolution**: Fixed. The run stops in every mode, as decided in `### What happens with a value that cannot be used?` of `1-task.md`. The values are checked at the start, and one that fails later stops the run at that step.

### 1.3 A stage run on its own on an item with a kept override is not covered

- **Kind**: uncovered situation
- **Location**: `### Where the values come from`, fourth and sixth bullet
- **Problem**: A run keeps its override for a resume in another session, and a stage run on its own uses the configuration and its own override. The task does not state whether `snap-pipeline-stage`, called directly on an item whose run was interrupted, uses the kept override of that run, or whether the override given to it changes the kept one.
- **Suggestion**: State one rule, such as that the kept override belongs to the item and applies to every stage run on it, and that a value given to a single stage is not kept.
- **Doubt**: Running a single stage in the middle of an interrupted run is rare, and the Plan stage could decide it.
- **Resolution**: Fixed as suggested. A value given when resuming the run replaces the kept one.

### 1.4 `snap-pipeline-review` is named as a skill that runs without a stage

- **Kind**: wording
- **Location**: `### Where the values come from`, fifth bullet
- **Problem**: "A skill that runs without a stage, such as `snap-pipeline-review`" can be misread, since that skill takes a stage as its argument and reviews its result. A reader can conclude that a direct review of a stage uses the review values of that stage. What is meant is that the skill was not started by `snap-pipeline-stage`.
- **Suggestion**: Name the condition, such as "A skill the user calls directly instead of through `snap-pipeline-stage`, such as `snap-pipeline-review` or `snap-refinement-loop`, does not use the configuration".
- **Doubt**: The end of the sentence, "called directly by the user", already hints at the meaning.
- **Resolution**: Fixed as suggested.

## Review 2

- **Scope**: the changes of the resolve of review 1 and how they fit the rest of the task
- **Found**: 1
- **Resolved**: Only the environment variables of Claude Code win over a configured value. A value its settings do not allow stops the run.

### 2.1 A model blocked by `availableModels` falls under two opposite rules

- **Kind**: self-contradiction
- **Location**: `### Where the values come from`, the sub-bullet on environment variables and settings, and the bullet on a value that cannot be used
- **Problem**: The settings of Claude Code "keep their effect, also where one wins over a configured value", and the references state that a model blocked by the setting `availableModels` is replaced by another one. By this rule, a run with a blocked model continues on the replacement. By the other rule, a configured value that cannot be used stops the run, and a blocked model is such a value. The decision `### What happens with a value that cannot be used?` rejects continuing with another value, so the first rule also undercuts its reason.
- **Suggestion**: State which rule covers a blocked model. Stopping fits the decision: limit the first rule to the environment variables, which the user sets to change the model or the effort, and name a blocked model as an example of a value that cannot be used.
- **Resolution**: Fixed as suggested, with every value the settings do not allow as the example instead of only a blocked model. This takes back the settings that the resolution of 1.1 added to the first rule.
