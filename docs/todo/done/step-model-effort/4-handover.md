# Handover: Model and Effort per Step

## Summary

- The model and the effort of the subagents of a pipeline run can be set per stage, separately for its work (making it, the self-review and resolving findings) and its reviews (each review and each check of a resolve). No value is set yet, so every subagent follows the main session as before. [step-values.md](../../../../agents/workflow/pipeline/step-values.md) describes how to set a value, the order, the environment variables and the limits.
- There are two places for a value:
  - `agents/workflow/pipeline/step-values.json` is the configuration for all projects.
  - `--set <stage>.<work|reviews>.<model|effort>=<value>` overrides a single value. Given to `snap-pipeline`, it is kept in `step-values.json` in the item's folder and applies to every later stage of the item, also in a resumed run or a stage run on its own. Given to a single stage, it applies only to that call. The value `session` takes back a configured one.
- `step-values.py` of `snap-pipeline-stage` combines the values and prints the parameters `model` and `effort` that the skills pass when they start a subagent. A step on another model without an effort gets the effort of the session, which Claude Code does not do by itself.
- A value that cannot be used stops the run in every mode with a message that names it, and the run can be resumed at the stopped stage with another value. Claude Code replaces a blocked model or a capped effort without a message, so the script reads from the transcript what a subagent ran with:
  - At the start, a small subagent tries out each distinct pair of model and effort.
  - Each subagent of a step with a set value is checked as well once it returns.
- `snap-refinement-loop` takes the model and the effort as an optional setting. A direct call of it or of `snap-pipeline-review` does not use the configuration.
- `docs/suite/claude-code-behavior.md` holds the behavior of Claude Code this relies on. The ideas **Pipeline levels** and **Tools per step** in [ideas.md](../../ideas.md) refer to the new documentation.
- The script is covered by 34 tests, and headless trial runs with Claude Code 2.1.358 confirmed the behavior of the skills, as [3-execution.md](3-execution.md) records. The reviews of Execution found nothing in them, so resolving a finding in a resumed run was tried out with one written by hand. In one run, a subagent on Haiku committed the document of its stage itself, although its prompt left that to the caller.

## Decisions to check

### Task

- **Does the item change the model or the effort of any step?** Only make them configurable.
- **Can a run override single values?** Yes, given at the start of the run.
- **Can a project have its own configuration?** One configuration in `snap/` for all projects.
- **What happens with a value that cannot be used?** Stop the run.
- **Are making a stage and resolving its findings configured separately?** Together, as the work of the stage.

### Plan

- **How does a subagent get its model and effort?** As parameters of the Agent tool. They take only a family name, such as `sonnet`, not a version.
- **Which effort applies to a step on another model without an effort of its own?** The effort of the session, passed explicitly from `CLAUDE_EFFORT`.
- **What applies the order of the values?** A script, from a JSON file.
- **How does a run notice a value the settings do not allow?** Try out each value at the start, and check the subagents of the steps as well.
- **Is an effort that is capped a value that cannot be used?** Yes, stop the run.
- **Where is the override of a run kept?** In a file of its own, in the format of the configuration.
- **How does an override take back a configured value?** With the value `session`.

### Execution

- **Which steps does the script list to try out when a run is resumed?** Those of the stages given with `--stage`.
- **Is a `--set` of another stage than the given ones an error in a run?** Only without `--keep`, which means for a single stage. A run keeps the value instead.
- **How does a trial subagent reach the metrics?** Name the id of the item in its description.

## Checks for the user

- **An interactive run with an override**, since the trial runs were headless only:
  - Do: after the merge, start `/snap-pipeline <item-id>` in the step by step mode with values that differ from the session, such as `--set plan.work.effort=low --set plan.reviews.model=sonnet`. Give feedback on the plan when asked to approve it.
  - Expect: `metrics.md` of the item shows the effort `low` for every make and resolve step of Plan, including the one that resolves the feedback, and Sonnet with the effort of the session for its reviews and checks.

## Learnings

- **`metrics.py` misses the start of a run.** It counts the main session only from the first tool call after the begin of the run that names the item.
  - **Evidence**: In a trial run, one command recorded the begin and called `step-values.py`. The command itself is older than the begin it records, so it did not count, and the next calls, which started the subagents that try out a value, did not name the item. They were missing in `metrics.md`.
  - **What is left**: Naming the item in the description of these subagents starts the count at the first of them. Only the turns between the begin and the first call that names the item are still missed, which are few, so the change may not be worth it.
  - **Change**: In the session that started the run, count from the recorded begin, in `agents/skills/snap-pipeline/scripts/metrics.py`.
