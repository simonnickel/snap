# User Review: Model and Effort per Step

## Review 1

- **Source**: user
- **Found**: 4
- **Resolved**: A `--set` for a single stage leaves out the stage. A value that cannot be used no longer stops a run, and the values are no longer checked. The documentation is shorter and no longer suggests that a worktree has a configuration of its own.

### 1.1 `--set` for a single stage asks for a stage the skill already knows

- **Kind**: conventions
- **Location**: the `argument-hint` of `snap-pipeline-stage` and of the skills of the four stages, `parse_set` in `agents/skills/snap-pipeline-stage/scripts/step-values.py` and `### For one stage` of `agents/workflow/pipeline/step-values.md`
- **Problem**: The hint asks for `<stage>.<work|reviews>.<model|effort>=<value>`, although each of these skills works on one stage and the script rejects every other one. `/snap-pipeline-2-plan error-handling --set execution.work.model=sonnet` stops with an error. `api-design.md` asks to rule out wrong usage by design instead of at runtime.
- **Suggestion**: Leave out the stage where the skill knows it, such as `--set reviews.model=sonnet`, and keep it for `snap-pipeline`, whose values can be for any stage.
- **Resolution**: Fixed as suggested, see the decision "Does a `--set` name the stage?".

### 1.2 The documentation suggests a configuration in the item's worktree

- **Kind**: wording
- **Location**: `### For every run` of `agents/workflow/pipeline/step-values.md`
- **Problem**: "A run reads the configuration of the checkout its skills are linked to, not the one of the item's worktree" sounds as if every worktree had a configuration. Only a worktree of `snap/` has one. The sentence matters only to someone who changes the configuration there, and everything a run uses from SNAP comes from the linked checkout.
- **Suggestion**: Remove the sentence.
- **Resolution**: Fixed as suggested.

### 1.3 The documentation is longer than needed

- **Kind**: wording
- **Location**: `agents/workflow/pipeline/step-values.md`
- **Problem**: Several sentences repeat what the file already states or what follows from it, such as that a `--set` of a single stage "applies only to that call and is not kept".
- **Suggestion**: Shorten the file without losing precision.
- **Resolution**: Fixed as suggested. The fallback to the main session is stated only in `## Order`, one list replaces the subsections and examples of `## Setting a value`, and one limit the section on environment variables.

### 1.4 Checking the values and stopping a run is more complicated than needed

- **Kind**: maintainability
- **Location**: `## Model and effort` of `agents/skills/snap-pipeline-stage/SKILL.md` and `agents/skills/snap-pipeline/SKILL.md`, `agents/skills/snap-pipeline-stage/scripts/step-values.py` and `## A value that cannot be used` of `agents/workflow/pipeline/step-values.md`
- **Problem**: The script checks every value, a subagent tries out each pair at the start, and each subagent of a step is checked again once it returns. Any of them can stop the run, which needs a way to report it and to resume with another value. More than half of the script only serves this.
- **Suggestion**: Fall back to the model and the effort of the main session, and compare what ran with what was set at the end of the run.
- **Resolution**: Fixed as suggested, see the decision "What happens with a value that cannot be used?". The comparison is part of the report of the run instead of the Handover stage, which cannot see its own steps in `metrics.md`.

## Review 2

- **Source**: the agent, asked by the user to review `step-values.py` and its tests
- **Found**: 2
- **Resolved**: Tests and a limit were added. The fix of 1.4 removed them again with the checks they were about, apart from the test for a trailing slash.

### 2.1 Three parts of the script can break without a test failing

- **Kind**: tests
- **Location**: `first_turn` and `override_path` in `agents/skills/snap-pipeline-stage/scripts/step-values.py`
- **Problem**: All tests still pass when one of these parts is removed: the default folder `~/.claude` of the transcripts, since the tests always set `CLAUDE_CONFIG_DIR`, skipping an unreadable line of a transcript, and finding an item that moved to `done/` when its folder is given with a trailing slash. Without the default folder, every check fails and stops the run.
- **Suggestion**: Test each of them.
- **Resolution**: Fixed as suggested. The fix of 1.4 removed the reading of transcripts and its tests with it.

### 2.2 Changing the configuration during a stage can stop the run

- **Kind**: missing
- **Location**: `## Limits` of `agents/workflow/pipeline/step-values.md`
- **Problem**: A stage reads the values once before its first step, but each check of a subagent reads them again. With a configuration changed in between, `--check` reports a subagent that ran as set before as one whose value cannot be used, and the run stops.
- **Suggestion**: State it as a limit.
- **Doubt**: It is rare, and the run can be resumed.
- **Resolution**: Fixed as suggested. Storing the values for the checks would avoid it, but is not worth a second place that holds them. The fix of 1.4 removed the check and the limit with it.

## Decisions

### Does a `--set` name the stage?

- **Source**: user
- **Overrides**: the form of `--set` in [2-plan.md](2-plan.md), which names the stage in every call, and the decision "Is a `--set` of another stage than the given ones an error in a run?" in [3-execution.md](3-execution.md).
- **Options**:
  - Yes, in every call, and a value of another stage is an error for a single stage.
  - Only for a run, which takes values of several stages.
- **Choice**: Only for a run.
- **Reason**: A single stage already knows which stage it is, so naming it again adds nothing and allows a value of another stage. A run keeps the values for the whole item, and a resumed one can repeat those it was started with, also of a stage that is already finished.

### What happens with a value that cannot be used?

- **Source**: user
- **Overrides**: the decision of the same name in [1-task.md](1-task.md) and the requirement there to stop the run, the decisions "How does a run notice a value the settings do not allow?" and "Is an effort that is capped a value that cannot be used?" in [2-plan.md](2-plan.md), and the decisions "Which steps does the script list to try out when a run is resumed?" and "How does a trial subagent reach the metrics?" in [3-execution.md](3-execution.md), since nothing is tried out anymore.
- **Options**:
  - Stop the run, after checking the values at the start and each subagent of a step.
  - Stop the run, after checking the values only at the start.
  - Continue without the value and name it in the report of the run.
- **Choice**: Continue without the value and name it in the report of the run.
- **Reason**: The checks and the stop take more than the rest of the feature. Claude Code already replaces a blocked model and a capped effort itself. Continuing can cost more than the user chose, but it does not make the result wrong, and the report shows it.
