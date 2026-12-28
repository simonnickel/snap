# Plan Findings: Model and Effort per Step

## Review 1

- **Found**: 4
- **Resolved**: The trial runs cover the values of the work, a stopped run of a new item can be resumed with its description, an effort without a model is tried out on the model the steps use and the choice of a script is recorded as a decision.

### 1.1 No trial run sets a value for the work of a stage

- **Kind**: uncovered requirement
- **Location**: `### Trial runs`, runs 2 to 6
- **Problem**: The task requires a model and an effort for the work of each stage, including the self-review, resolving findings and a fresh subagent that replaces the first one. Every run that names its value sets only `reviews`, and run 2 expects Sonnet with `low` for all work, which is also what the session uses. If `snap-pipeline-stage` never passed the parameters of the work, or passed them only for some stages, every check would still pass. The script test covers only what the script prints, not whether the skill uses it.
- **Suggestion**: Set a value for the work in run 2 that differs from the session, such as `plan.work.model=haiku` and `execution.work.effort=medium`, and expect it for the make and the resolve steps of the stage in `metrics.md`.
- **Resolution**: Fixed as suggested. Run 2 sets a value for the work of Plan and of Execution, and is interrupted within Execution, so a fresh subagent of the work is covered as well.

### 1.2 A new item stopped before its task is written loses the description it starts from

- **Kind**: failing situation
- **Location**: `### 2. Skills`, the last bullet of `snap-pipeline`, and run 6 of `### Trial runs`
- **Problem**: The task requires that a stopped run can be resumed with another value. The values are tried out before the first stage, so for a new item the folder then holds only `metrics.md` and the override. `snap-pipeline` passes the idea or the description to the Task stage only from its own arguments, and nothing in the folder records it. A resume in another session with only the id of the item has nothing to make the task from, or invents it. The same holds when the Task stage stops before it wrote its document. Run 6 does exactly this resume, but does not state where the description comes from.
- **Suggestion**: Decide how the description reaches the resumed run, such as by having the stop message ask for it together with the new value and letting a resume accept both. Alternatively, try out the values before the branch is set up, so a stop at the start leaves nothing behind and the user repeats the request. State in run 6 what the resume is given.
- **Resolution**: Fixed with the first option. The stop message asks for the idea or the description when there is no `1-task.md` yet, and a resume accepts it with the id of the item. Trying out the values before the branch is set up would not cover a stop during the Task stage. Run 6 states what the resume is given.

### 1.3 An effort without a model can be tried out on another model than the step uses

- **Kind**: failing situation
- **Location**: `## Approach`, the bullet on the throwaway subagent, and the limits of `step-values.md` in `### 3. Documentation`
- **Problem**: `claude-code-subagents.md` states that `Explore` runs on Opus in a session on Fable, so an effort without a model is tried out on another model there. According to the [documentation](https://code.claude.com/docs/en/sub-agents), `Explore` also ignores `CLAUDE_CODE_SUBAGENT_MODEL` when it is set without `CLAUDE_CODE_SUBAGENT_MODEL_FORCE`, while the steps follow it. The supported efforts and the limits of an organization differ by model, so the trial can stop a run whose value is usable, or pass one that is not. The plan neither handles this nor names it as a limit.
- **Suggestion**: Try out an effort without a model with a subagent of the type the steps use, or list the case under the limits.
- **Doubt**: It needs a session on Fable or the variable, together with an effort that only one of the two models allows. A value that passes wrongly is still noticed by the check of the step.
- **Resolution**: Fixed with the first option. `Explore` is only used for a pair with a model. The higher cost is stated under the limits and in the decision on noticing a value.

### 1.4 The choice of a JSON file and a script is not recorded as a decision

- **Kind**: missing decision
- **Location**: `## Decisions`
- **Problem**: The plan adds a script with a test, a JSON configuration and a check of transcripts. The simplest option is a table in a document of the pipeline that the main session reads and applies itself. `## Approach` gives half a sentence of reason, that the main session does not work out the order itself, but does not name the simpler option or why it is not enough. Someone else could reasonably have chosen it, and `principles.md` prefers the least complex solution.
- **Suggestion**: Record the decision with the simpler option and the reason against it, such as that the order, the variables and the comparison with a transcript have to be right in every run and can be tested in a script.
- **Doubt**: The reason can be derived from `## Approach` and the size of the script's rules, so the record would not change the plan.
- **Resolution**: Fixed as suggested, in the decision `### What applies the order of the values?` of `2-plan.md`. The doubt does not hold, since the simpler option was not named anywhere.

## Review 2

- **Scope**: the changes of the resolve of review 1 and how they fit the rest of the plan and `claude-code-subagents.md`
- **Found**: nothing

## Review 3

- **Found**: 1
- **Resolved**: The research holds the documented condition of `CLAUDE_EFFORT` with its source, and the plan no longer presents all of the research as tried out. What the plan does is unchanged.

### 3.1 The research does not hold the claim that `CLAUDE_EFFORT` can be missing

- **Kind**: missing context
- **Location**: `### 1. Configuration and script`, the first sub-bullet of **Output**, and the last sentence of `## Approach`
- **Problem**: The plan states that Claude Code does not set `CLAUDE_EFFORT` when the model of the session has no effort, and builds a branch of the script and a documented limit on it. `## Approach` says that the behavior the plan relies on was tried out, as recorded in `claude-code-subagents.md`. That file only states what `CLAUDE_EFFORT` holds in a session with an effort, so the claim has no source, and a reader takes it for tested. It is stated by the [documentation](https://code.claude.com/docs/en/env-vars): "Only set when the current model supports the effort parameter". The research file also lists other statements as documented and not tested, so the sentence in `## Approach` is too broad for them as well.
- **Suggestion**: Add the statement with its source to the list of documented and untested behavior in `claude-code-subagents.md`, and word the sentence in `## Approach` as tried out or taken from the documentation.
- **Doubt**: The claim is correct, so the fix changes only where it can be checked, not what the plan does.
- **Resolution**: Fixed as suggested. The other behavior the plan relies on is already in one of the two lists of the research.

## Review 4

- **Scope**: the changes of the resolve of review 3 and how they fit the rest of the plan and `claude-code-subagents.md`
- **Found**: nothing
