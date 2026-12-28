# Execution: Model and Effort per Step

## Verification

### Script

- `step-values-test.py` (34 tests) and `metrics-test.py` (13 tests) pass with `/usr/bin/python3` 3.9.6.
- With the committed configuration, the script reports no parameter for any step and nothing to try out.

### Trial runs

Passed, in clones of the branch in a temporary folder that read themselves, with Claude Code 2.1.358, headless on `sonnet` with the effort `low`. The item changes one bullet of `docs/suite/mission-statement.md`. The description of a trial subagent did not name the item yet, which was added after these runs, see [How does a trial subagent reach the metrics?](#how-does-a-trial-subagent-reach-the-metrics).

1. **No value**: passed. The Task stage started two subagents, both with `modelNotNamed` and without an `effort`, none to try out a value. Both ran on Sonnet with `low`.
2. **Configuration and override**: passed, in several parts, since the item is so small that the reviews of Execution found nothing.
   - **Without an interruption**: three pairs were tried out. `metrics.md` shows Haiku with `low` for the reviews and the check of Task and the review of Plan, Haiku with `medium` for that of Execution and Sonnet with `low` for that of Handover. The work ran on Haiku with `low` for Plan, on Sonnet with `medium` for Execution and on Sonnet with `low` for Task, including its resolve step, and Handover. The override was committed and moved to `done/` with the item.
   - **Interrupted after the first review of Execution and resumed**: the review had found nothing, so the resumed session committed the stage and only made Handover, with the expected values. The override was kept and moved to `done/`.
   - **Resumed with an open finding**: to have work left in Execution, the branch was set back to the interruption and a finding was written into `3-execution-findings.md` by hand. A session without `--set` resolved it in a fresh subagent on Sonnet with `medium`, and its reviews and checks ran on Haiku with `medium`. The run ended after Execution.
3. **Single stage**: passed. With `plan.reviews.effort=medium` kept and `--set plan.reviews.effort=high`, the review ran with `high`, and the file of the override is unchanged.
4. **Unusable values**: passed. Each of the four stopped before the make step with a message that names the value. The unknown model stopped it before any subagent, and nothing was kept.
5. **Unusable later**: passed. The run stopped after the first review of the Task stage and committed nothing.
6. **Resume after a stop**: passed. The Task stage was made from the repeated description and committed, on Sonnet for every step, and the kept value is `session`.
7. **Direct review**: passed. With `haiku` configured for all reviews, `snap-refinement-loop` started its subagents without a model and an effort.

Beyond the plan, these were tried out as well:

- A run that ended after trying out a value: `metrics.md` counts the trial subagent toward the main session.
- Behavior the documentation of the change states and that the plan took from the documentation of Claude Code, in headless sessions in an empty folder:
  - In a session on `claude-sonnet-5-5`, a subagent with the model `sonnet` ran on that version.
  - A subagent started without parameters by one on Sonnet with `high` ran on Sonnet with `high`, in a session on Haiku with `low`.
  - With `CLAUDE_CODE_SUBAGENT_MODEL=sonnet` alone, in a session on Haiku with `low`, a subagent without parameters ran on Sonnet with `medium`, the default effort of that model, and one with the model `haiku` ran on Haiku.
  - Accepted, ignored and unknown values of `CLAUDE_CODE_SUBAGENT_MODEL_FORCE`, `CLAUDE_CODE_EFFORT_LEVEL` and `CLAUDE_CODE_SUBAGENT_EFFORT`, with the results in `docs/suite/claude-code-behavior.md`.
- After the first review changed the skills, a run of the Task stage with two overrides and `CLAUDE_CODE_EFFORT_LEVEL=bogus`, and the Task stage called directly with a blocked model: the run tried out and applied both values, and the stage stopped before its make step.

### Reading

- Passed. No skill and no stage definition names a model or an effort for a step. `step-values.md` answers where the configuration is, how to change and override it, and names each of the four variables.

### Left to the user

- An interactive run in the step by step mode with an override: `metrics.md` shows the values of the override, also for a step that resolves the user's feedback.

## Decisions

### Which steps does the script list to try out when a run is resumed?

- **Options**:
  - Those of every stage, and the main session leaves out the finished ones.
  - Those of the stages given with `--stage`, which can be repeated.
- **Choice**: Those of the stages given with `--stage`.
- **Reason**: The script picks the step a pair is checked against. It has to be one that is still ahead, and the one with the most values set, since an effort taken from the session is not checked.

### Is a `--set` of another stage than the given ones an error in a run?

- **Options**:
  - Yes, as the plan states for every call.
  - Only without `--keep`.
- **Choice**: Only without `--keep`.
- **Reason**: The plan has a single stage in mind, where such a value has no effect and is likely a mistake. A run keeps the values for the whole item, and a resumed one can repeat those it was started with, also of a stage that is already finished.

### How does a trial subagent reach the metrics?

- **Options**:
  - Leave it out where `metrics.py` does not see it.
  - Change `metrics.py` to count the main session from the begin of the run.
  - Name the id of the item in the description of the trial subagent.
- **Choice**: Name the id of the item in its description.
- **Reason**: The plan expects the trials to count toward the main session, but `metrics.py` counts it only from its first tool call that names the item, so the trials were missing in the first runs. The description is a tool input, so it needs no change to the script, which the plan leaves as it is.

## Metrics

- **Build and test failures**: none. The repository has no build, and every run of the tests passed.
- **Trial runs**: one problem, the trial subagents missing in `metrics.md`, described above. In one run, the subagent on Haiku committed the document of the Plan stage itself, although its prompt left committing it to the caller.
