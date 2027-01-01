# User Review: Pipeline Levels

## Review 1

- **Source**: the agent, asked by the user to review the full branch
- **Found**: 4
- **Resolved**: A run asks for the mode and the level together, before it sets up the branch. The handover names another outdated document. The fix of 1.4 was replaced by the one of 2.1.

### 1.1 The level is asked only after the branch is set up

- **Kind**: correctness
- **Location**: `## Phase 1: Start` of `agents/skills/snap-pipeline/SKILL.md`
- **Problem**: A run asks for the mode, sets up the branch and the worktree, and only then asks for the level. A user who answers the first question and leaves comes back to a run that is still waiting.
- **Suggestion**: Determine the mode and the level in one step, before the branch is set up.
- **Resolution**: Fixed as suggested. The level is a parameter of the run like the mode, so the section that explained it separately is shorter.

### 1.2 No decision records that a run with `--autonomous` asks for the level

- **Kind**: missing decision
- **Location**: `## Decisions` of `2-plan.md`
- **Problem**: A run with `--autonomous` and without `--level` stops to ask, which a user of the autonomous mode may not expect.
- **Suggestion**: Record it as a decision.
- **Doubt**: The task already requires a run to ask when no level is given.
- **Resolution**: Rejected, since the task covers it.

### 1.3 The handover misses an outdated document of `snap-experiments`

- **Kind**: missing
- **Location**: `## Checks for the user` of `4-handover.md`
- **Problem**: `docs/benchmark.md` of `snap-experiments` groups its results by a level "Thorough", which does not exist. The handover names only `docs/questions.md`.
- **Suggestion**: Add it to the checks.
- **Resolution**: Fixed as suggested.

### 1.4 Keeping the level and the overrides takes two calls

- **Kind**: maintainability
- **Location**: `## Phase 1: Start` of `agents/skills/snap-pipeline/SKILL.md` and `--keep` of `agents/skills/snap-pipeline-stage/scripts/step-values.py`
- **Problem**: A level that cannot be used fails the whole call, so the skill needs a second one to not lose the overrides.
- **Suggestion**: Leave out the level with a note, like an override that cannot be read, so one call is enough.
- **Resolution**: Fixed as suggested. The fix of 2.1 removed `--keep` and the overrides, and this fix with them.

## Review 2

- **Source**: the user and the agent, asked by the user to look for ways to simplify the change
- **Found**: 3
- **Resolved**: An item has one complete file with its values, which is also the only record of its level, and `--set` is removed. This also removes the order of the values and most rules for values that cannot be used.

### 2.1 Overriding single values is more complicated than needed

- **Kind**: overcomplicated
- **Location**: `agents/workflow/pipeline/step-values.md`, `agents/skills/snap-pipeline-stage/scripts/step-values.py`, `--set` of the pipeline skills and **Configuration** in `metrics.md`
- **Problem**: A value can come from a `--set` of a stage, an override of the item, its level or the main session. This needs an order, the value `session` to take back a value of the level, and a rule for each value that cannot be used. Most of the script and its documentation only serve this.
- **Suggestion**: Keep one complete file in the item's folder, without overrides.
- **Resolution**: Fixed as suggested, see the decision "How does an item get values that no level has?". The trial runs in `3-execution.md` used the earlier version. Those of the final one are in [Trial runs](#trial-runs).

### 2.2 The file of a level lists values it does not set

- **Kind**: overcomplicated
- **Location**: the files in `agents/workflow/pipeline/levels/`
- **Problem**: Each file spells out every model and effort, most of them as `null`, which hides the few values that differ between the levels.
- **Suggestion**: List only the values a level sets.
- **Resolution**: Fixed as suggested.

### 2.3 `metrics.md` repeats the level of an item

- **Kind**: redundant
- **Location**: **Level** in `agents/skills/snap-pipeline/scripts/metrics.py` and `## Phase 1: Start` of `agents/skills/snap-pipeline/SKILL.md`
- **Problem**: `step-values.json` next to it already holds the name and the values of the level. To also list the earlier levels of an item, the script reads them back from `metrics.md`, and a resumed run writes the file once more at its start.
- **Suggestion**: Remove the field.
- **Resolution**: Fixed as suggested, see the decision "Where is the level of a run recorded?".

## Review 3

- **Source**: the agent, when the user went through the open decisions
- **Found**: 1
- **Resolved**: The learning of the handover is not applied.

### 3.1 The learning about headless output does not hold in general

- **Kind**: unsupported learning
- **Location**: `## Learnings` of `4-handover.md`
- **Problem**: It states that a headless session records progress messages as `thinking`. A later session with the same version of Claude Code, 2.1.358, recorded them as `text`. What makes the difference is unknown.
- **Suggestion**: Do not add it to `docs/suite/claude-code-behavior.md`, which holds only behavior the agent setup and the pipeline rely on.
- **Resolution**: Fixed as suggested. The handover stays as it was written.

## Review 4

- **Source**: the agent, asked by the user to review the changes of the user review
- **Found**: 5
- **Resolved**: A resumed run looks for its level in its worktree. The decision to end a run for wrong input is recorded, and a limit is documented.

### 4.1 A resumed run can lose its level

- **Kind**: correctness
- **Location**: `## Phase 1: Start` of `agents/skills/snap-pipeline/SKILL.md`
- **Problem**: Since the fix of 1.1, a run determines the level before it works in the worktree. Resumed from the main worktree, it can look for the `step-values.json` of the item there and find none. It then asks again, or uses `standard` when it cannot ask, and replaces the file of the item.
- **Suggestion**: State that a run that continues in an existing worktree looks for the file there.
- **Resolution**: Fixed as suggested.

### 4.2 No test covers a file with a mistake

- **Kind**: tests
- **Location**: `agents/skills/snap-pipeline-stage/scripts/step-values-test.py`
- **Problem**: Since the fix of 2.1, a `step-values.json` with a mistake makes the script fail instead of falling back to `standard`. All tests still pass when the fallback is added back.
- **Suggestion**: Test that the script fails for such a file.
- **Resolution**: Rejected, since the script has no logic of its own for it. Python fails on such a file by itself.

### 4.3 No decision records that a run ends for a level or a file that cannot be used

- **Kind**: missing decision
- **Location**: `## Decisions`
- **Problem**: The plan chose to continue without a level that does not exist, and gave reasons. The decision on the file of an item overrides it without saying why ending the run is better.
- **Suggestion**: Record a decision of its own.
- **Resolution**: Fixed as suggested, see the decision "What happens with a level or a file that cannot be used?".

### 4.4 A misspelled key is ignored without a message

- **Kind**: missing
- **Location**: `## Limits` of `agents/workflow/pipeline/step-values.md`
- **Problem**: With a key such as `efort` in the file of an item, the step uses the effort of the main session. Nothing marks it as a mistake, and the documentation does not mention it.
- **Suggestion**: State it as a limit.
- **Resolution**: Fixed as suggested. The levels do not need it, since `step-values-test.py` checks their keys.

### 4.5 The message for a file with a mistake is hard to understand

- **Kind**: correctness
- **Location**: `run` in `agents/skills/snap-pipeline-stage/scripts/step-values.py`
- **Problem**: For a missing stage in the file of an item, the message is a Python error such as `KeyError: 'execution'`, without the path of the file. It appears only once the run reaches the stage.
- **Suggestion**: Check the whole file before the first step and name the file and the mistake.
- **Doubt**: It affects only files edited by hand, and a run can be resumed once the file is fixed.
- **Resolution**: Rejected, since the check adds code for a rare mistake, and copying a level, as `step-values.md` describes, already leads to a complete file.

## Review 5

- **Source**: user, in the pull request
- **Found**: 5
- **Resolved**: A level sets every model and effort, so nothing follows the session anymore. A run chooses its level and writes the file of the item in one step. `step-values.md` is shorter and has a section on Claude Code instead of the limits.

### 5.1 A step without a value falls back to the model of the session

- **Kind**: overcomplicated
- **Location**: `## Limits` of `agents/workflow/pipeline/step-values.md` and the files in `agents/workflow/pipeline/levels/`
- **Problem**: A level leaves out most models and efforts, so what a step runs with depends on the session. This needs several limits and a rule in the script for the effort of a step on another model.
- **Suggestion**: Require every value in a level.
- **Resolution**: Fixed as suggested, see the decision "Can a level leave out a value?". It replaces the fixes of 2.2 and 4.4.

### 5.2 When the file of an item is written and used is hard to follow

- **Kind**: overcomplicated
- **Location**: `## Phase 1: Start` of `agents/skills/snap-pipeline/SKILL.md`
- **Problem**: The level is chosen before the run works in the worktree, and its file is written after it, in a step that says only when not to copy it. It leaves open whether an existing file is replaced and when `standard` is written.
- **Suggestion**: Choose the level and write the file in one step, after the worktree is set up.
- **Resolution**: Fixed as suggested, together with the mode, so the user is still asked only once, as in 1.1. This replaces the fix of 4.1, since the run looks for the file in its worktree anyway. A run with a level that does not exist ends after its branch is set up.

### 5.3 The section on the values of an item repeats the skills

- **Kind**: redundant
- **Location**: `## Values of an item` of `agents/workflow/pipeline/step-values.md` and `## Level` of `agents/skills/snap-pipeline/SKILL.md`
- **Problem**: The section describes `--level`, when a file is replaced and what ends a run, which `snap-pipeline` and `snap-pipeline-stage` define. That the stages only use the file is hard to see. `## Level` only refers to `step-values.md`.
- **Suggestion**: Reduce the section to using the file.
- **Resolution**: Fixed as suggested. The section stays in this file, since a stage also reads the file without a run. The step that sets the level refers to it, in place of `## Level`.

### 5.4 The iterations come first and are hard to understand

- **Kind**: wording
- **Location**: `## Levels` of `agents/workflow/pipeline/step-values.md` and the files in `agents/workflow/pipeline/levels/`
- **Problem**: The iterations stand before the work and the reviews they repeat, and "the most full reviews" can be misread.
- **Suggestion**: Move them to the end and reword the sentence.
- **Resolution**: Fixed as suggested. The fix of 5.1 already moved them in the files of the levels.

### 5.5 The introduction is hard to read

- **Kind**: wording
- **Location**: the introduction of `agents/workflow/pipeline/step-values.md`
- **Problem**: It does not name the level, which the file is about, and uses "effort" both for the whole run and for the parameter of a subagent.
- **Suggestion**: Reword it.
- **Resolution**: Fixed by starting with the level and what it sets.

## Trial runs

Done with the version after Review 5 and the item of the trial runs in [3-execution.md](3-execution.md), in clones that had the skills of SNAP but did not load its instructions:

- **Interactive run without `--level`**: passed. It asked for the mode and the level together once the branch was set up, and wrote `basic` to the item's folder. Interrupted in the Plan stage and resumed from the main worktree, it did not ask for the level again. It reached the handover for 3.14 USD, each step ran with the values of `basic`, and no stage had a second full review.
- **`--level extended` in a session on Sonnet**: passed. The first step was started on `opus` with `high`.
- **A level or a model that does not exist**: passed. Both runs ended before the first stage and named the mistake.
- **Headless run without `--level`**: passed on Opus, which used `standard` in both runs. On Sonnet, both runs ended with a question instead. The pipeline did the same before this item, and giving `--level` and `--autonomous` avoids it.

## Decisions

### How does an item get values that no level has?

- **Source**: user
- **Overrides**:
  - The requirement in [1-task.md](1-task.md) that a `--set` wins over the level.
  - The decisions in [2-plan.md](2-plan.md) on where the level of an item is kept and on `--set`.
  - The decision "Can a run override single values?" in [1-task.md](../step-model-effort/1-task.md) and "Does a `--set` name the stage?" in [5-user-review.md](../step-model-effort/5-user-review.md) of `step-model-effort`.
- **Options**:
  - A: With `--set` for single values, which are merged with the level.
  - B: With a complete file in the item's folder. A level is copied there as well, so there is nothing to merge.
- **Choice**: B
- **Reason**: The stages read a single file, which shows everything the item uses. A needs an order of values and rules for each one that cannot be used. Trying a value still does not change the configuration of other runs, but it takes editing a file instead of an argument.

### What happens with a level or a file that cannot be used?

- **Source**: user
- **Overrides**: the decision "What happens with a level that does not exist?" in [2-plan.md](2-plan.md) and both decisions in [3-execution.md](3-execution.md).
- **Options**:
  - A: Continue with `standard` and report it.
  - B: End the run with a message.
- **Choice**: B
- **Reason**: With A, a whole run can spend its cost on values the user did not choose, and it needs rules for what applies instead and when to report it. With B, the user fixes the mistake and starts or resumes the run. The reason of the plan for A no longer holds: an item has a copy of its level, so it can still be resumed after the level was renamed.

### Can a level leave out a value?

- **Source**: user
- **Overrides**:
  - The requirement in [1-task.md](../step-model-effort/1-task.md) of `step-model-effort` that a value that is not set follows the main session, and the decision "Which effort applies to a step on another model without an effort of its own?" in its [2-plan.md](../step-model-effort/2-plan.md).
  - The decision "What happens with a value that cannot be used?" in [5-user-review.md](../step-model-effort/5-user-review.md) of `step-model-effort`, for a model or an effort that does not exist.
- **Options**:
  - A: Yes, the step then follows the main session.
  - B: No, and a step whose values cannot be used ends the run.
- **Choice**: B
- **Reason**: The file of an item shows what every step runs with, whichever session starts the run. `opus` with `medium` is what the recorded runs and most experiments used. Other values need a level or a file of the item, also in an experiment.

### Where is the level of a run recorded?

- **Source**: user
- **Overrides**: the requirement in [1-task.md](1-task.md) that `metrics.md` records the level and the overrides, and the decision "What does `metrics.md` show when a resumed run changes the level or an override?" in [2-plan.md](2-plan.md).
- **Options**:
  - A: In `metrics.md` and in `step-values.json` of the item.
  - B: Only in `step-values.json` of the item.
- **Choice**: B
- **Reason**: The file is committed with the item and holds the values as well, not only the name. If a resumed run changes the level, the history of the file shows which stages used which one, while a list in `metrics.md` shows only that there were several.
