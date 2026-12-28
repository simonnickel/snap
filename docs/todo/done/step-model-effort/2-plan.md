# Plan: Model and Effort per Step

## Approach

- The model and the effort are passed as the parameters `model` and `effort` of the Agent tool when a subagent is started. A subagent continued with a message keeps both, so only its start matters.
- The configuration is a JSON file next to the stage definitions. An override of a run has the same format, holds only the values it changes and lies in the item's folder.
- A script combines the override and the configuration and prints the parameters for each step, so the main session does not work out the order itself. With no value set, it prints that there are none, and every subagent is started as now.
- The same script compares a subagent's transcript with the configured values, since Claude Code replaces a blocked model or a capped effort without telling the session.
  - At the start of a run, a throwaway subagent tries out each distinct pair of model and effort. With a model, it is of the type `Explore`, which starts with less context. An effort without a model is tried out with the type the steps use, since `Explore` can run on another model than they do.
  - During the run, the check is repeated for each subagent the stage starts.
  - Without a configured value, neither happens.

The behavior of Claude Code this relies on is recorded in [claude-code-subagents.md](claude-code-subagents.md), which separates what was tried out from what only the documentation states.

## Steps

### 1. Configuration and script

- `agents/workflow/pipeline/step-values.json`: the configuration. For each stage, `work` and `reviews`, each with `model` and `effort`, all `null`.
- `agents/skills/snap-pipeline-stage/scripts/step-values.py`, for the Python 3.9 of macOS and without dependencies. It finds the configuration through its own real path, so it reads the checkout the session reads.
  - **Input**: the item's folder, which can be missing for a new item and can have moved to `done/`, optionally one stage, and any number of `--set <stage>.<work|reviews>.<model|effort>=<value>`.
  - **Order**: `--set`, the override of the item, the configuration. The value `session` in `--set` and in the override takes back a value of a lower layer, so the step follows the main session.
  - **Keep**: with `--keep`, it merges the values of `--set` into `step-values.json` in the item's folder, value by value.
  - **Output**: the parameters for the work and the reviews of each stage, or that there are none.
    - A model without an effort gets the effort of the session from `CLAUDE_EFFORT`, unless `CLAUDE_CODE_SUBAGENT_EFFORT` is set, which then applies by itself. Claude Code does not set `CLAUDE_EFFORT` when the model of the session has no effort, and then none is passed.
    - With `CLAUDE_CODE_SUBAGENT_MODEL_FORCE` it leaves out the model, and with `CLAUDE_CODE_EFFORT_LEVEL` the effort. It names the variable that wins over a configured value.
  - **Errors**: it stops with an error that names the value and where it comes from, and keeps nothing, for an unknown key, model or effort, for a file it cannot read, and for a `--set` of another stage than the given one. The models are `sonnet`, `opus`, `haiku` and `fable`, the efforts `low`, `medium`, `high`, `xhigh` and `max`.
  - **Check of a subagent**: given an agent id, a stage and `work` or `reviews`, it reads the first turn in the subagent's transcript and stops with an error when the model is not of the configured family or the effort differs. It checks only values set in the configuration or an override that no environment variable wins over, not the effort taken from the session, and also fails when it finds no transcript or no turn.
- `agents/skills/snap-pipeline-stage/scripts/step-values-test.py` covers each point above, with transcripts and configurations in a temporary folder.

### 2. Skills

- `snap-refinement-loop`: an optional setting for the model and the effort of the subagents of the review and the resolve step. By default, none is passed, so a direct call behaves as now.
- `snap-pipeline-stage`:
  - Accepts `--set` and names it in the `argument-hint`. It does not keep the values.
  - Gets the parameters of its stage from the script before the first step and passes them when it starts a subagent: those of the work for the subagent that makes the stage and a fresh one that replaces it, those of the reviews for each review through the setting of `snap-refinement-loop`. The check of a resolve continues the subagent of the review.
  - Checks each subagent it started with configured values once it returns, before the next step.
  - When the user calls it directly, tries out the values of its stage first, as described for the run.
  - Stops with the message of the script when a value cannot be used, also when starting a subagent fails because of it, and reports it to its caller.
- `snap-pipeline-1-task`, `snap-pipeline-2-plan`, `snap-pipeline-3-execution` and `snap-pipeline-4-handover`: `--set` in the `argument-hint`. They already pass on their arguments.
- `snap-pipeline`:
  - Accepts `--set` and names it in the `argument-hint`, for a new run and a resumed one.
  - At the end of Phase 1, in the worktree and before the first stage, keeps the values of `--set` with the item. Then it tries out each distinct pair of the parameters for the remaining stages with one subagent of the type described in [Approach](#approach) and checks it with the script.
  - Stops when a value cannot be used, in every mode, and names it and how to resume with another one. The branch and the worktree stay, and the run does not commit the document of the stopped stage, so it resumes at that stage.
  - When the item has no `1-task.md` yet, the message also asks to repeat the idea or the description, since no document holds it. A resume accepts it together with the id of the item and passes it to the Task stage.

### 3. Documentation

- `agents/workflow/pipeline/step-values.md`: where the configuration and the override are, how to change them with an example, the order including `session`, the four environment variables and their effect, what happens with a value that cannot be used and the limits:
  - A model is a family name, not a version.
  - In a session on the same family, the family name selects the version of the session.
  - In a session whose model has no effort, a step on another model without an effort of its own gets the default of that model.
  - Trying out a value costs the start of a subagent, and more for an effort without a model.
- `agents/workflow/pipeline/pipeline-overview.md`: a link to it, and the override as a file of the item's folder.
- `docs/suite/claude-code-behavior.md`: the behavior of subagents the script and the skills rely on, with the tested version. Its introduction also covers the pipeline then.
- `docs/todo/ideas.md`: "Tools per step" no longer states that an agent definition could serve this item, but that the model and the effort are passed as parameters, which win over a definition. "Pipeline levels" states that a level can set them through the override.

## Verification

### Script

- `step-values-test.py` and `metrics-test.py` pass with `/usr/bin/python3`.
- With the committed configuration, the script reports no parameter for any step.

### Trial runs

In a clone of the branch in a temporary folder, set up to read itself as described in `docs/suite/agent-setup.md`, with a small item that changes one sentence of a document. The runs are headless, with `sonnet` as the session's model and the effort `low`. The parameters are read from the `.meta.json` of each subagent, the values it ran with from `metrics.md`.

1. **No value**: a run of the Task stage. No subagent has a requested `effort`, each has `modelNotNamed`, none was started to try out a value, and each ran with the model and the effort of the session.
2. **Configuration and override**: an autonomous run through all stages, with `reviews.model` of every stage set to `haiku` in the configuration and `--set` for `plan.work.model=haiku`, `execution.work.effort=medium`, `execution.reviews.effort=medium` and `handover.reviews.model=session`. It is interrupted after the first review of Execution and resumed in another session without `--set`, so a fresh subagent continues the work of that stage.
   - `metrics.md` shows Haiku with `low` for the reviews and checks of Task and Plan, Haiku with `medium` for those of Execution, and Sonnet with `low` for those of Handover.
   - For the work, which is every make and resolve step, it shows Haiku with `low` for Plan, Sonnet with `medium` for Execution, also after the resume, and Sonnet with `low` for Task and Handover.
   - The override is committed in the item's folder and moved to `done/` with it.
3. **Single stage**: `snap-pipeline-2-plan` on an item with a kept override and a `--set` for the same value. The value of `--set` applies, and the file of the override is unchanged.
4. **Unusable values**: with no value in the configuration, a run with `--set task.reviews.model=foo`, one with `--set task.reviews.model=haiku` and `--settings '{"availableModels":["sonnet"]}'`, one with `--set task.reviews.effort=max` and `--settings '{"maxEffortLevel":"medium"}'`, and the Task stage called directly with the second setup. Each stops before the make step with a message that names the value.
5. **Unusable later**: the second run of 4 again, with the instruction in its prompt to skip trying out the values, so the blocked model first shows in a step. It stops after the first review, before its findings are resolved.
6. **Resume after a stop**: the run stopped in 4 because of `availableModels` is resumed in another session with the same settings, the id of the item, the description the stop message asks for and `--set task.reviews.model=session`. It takes the Task stage to its end, and the kept value is replaced.
7. **Direct review**: `snap-refinement-loop` on a document with values set in the configuration starts its subagents without a model and an effort.

### Left to the user

- An interactive run in the step by step mode with an override: `metrics.md` shows the values of the override, also for a step that resolves the user's feedback. The trial runs and the tests of Claude Code are headless only.

### Reading

- The configuration is the only place that names a value for a step: no skill and no stage definition does.
- `step-values.md` answers where the configuration is, how to change it and how to override it for a run, and names each of the four variables.

## Out of scope

- **Full model ids**: the parameter does not take them, as decided in [Decisions](#how-does-a-subagent-get-its-model-and-effort).
- **`metrics.py`**: it already has the columns and the prices of the models the family names select now. A trial subagent has no step line, so it counts toward the main session, whose row then also lists the model and the effort of the trial.
- **Subagents a step starts itself**: they follow the subagent that starts them, as documented by Claude Code.

## Decisions

### How does a subagent get its model and effort?

- **Options**:
  - As parameters of the Agent tool.
  - Through agent definitions, one for the work and one for the reviews of each stage.
- **Choice**: As parameters of the Agent tool.
- **Reason**: An override of a run only changes a parameter, while a definition would have to be generated for each run. Definitions would also have to be linked into every project by the setup. They would allow full model ids, which no requirement needs. The limit is documented.

### Which effort applies to a step on another model without an effort of its own?

- **Options**:
  - The default of Claude Code for the model.
  - The effort of the session, passed explicitly.
- **Choice**: The effort of the session, passed explicitly from `CLAUDE_EFFORT`.
- **Reason**: The task asks for it if it is possible, and trying it out showed that it is. `CLAUDE_CODE_SUBAGENT_EFFORT` goes first, since a parameter would win over it and the task keeps the effect of the variables.

### What applies the order of the values?

- **Options**:
  - The main session, from a table in a document of the pipeline.
  - A script, from a JSON file.
- **Choice**: A script, from a JSON file.
- **Reason**: The table is simpler, but the order, `session`, the environment variables and the effort of the session have to be applied right in every run, and a mistake is not noticed, since the step runs anyway. A script can be tested. Comparing a subagent with its values needs one in any case, since only the transcript shows a replaced value. JSON can be read without a dependency by the Python of macOS, which has no reader for TOML.

### How does a run notice a value the settings do not allow?

- **Options**:
  - Read `availableModels` and `maxEffortLevel` from the settings files.
  - Try out each value with a small subagent and read its transcript.
  - Only check the subagents of the steps.
- **Choice**: Try out each value at the start, and check the subagents of the steps as well.
- **Reason**: The settings can also come from a flag, a server or the limits of an organization, which a script does not see, and it would have to repeat how Claude Code merges them. Checking only the steps would notice a blocked value of the last stage only after most of the run is paid for. Trying out costs about 15k to 17k tokens of context for each distinct pair with a model, the start of a full subagent for an effort without one, and nothing without a configured value.

### Is an effort that is capped a value that cannot be used?

- **Options**:
  - Accept the lower effort.
  - Stop the run.
- **Choice**: Stop the run.
- **Reason**: The settings do not allow the value, and the task stops the run for such a value instead of continuing with another one.

### Where is the override of a run kept?

- **Options**:
  - In `metrics.md`, which already keeps values of the run.
  - In a file of its own in the item's folder.
- **Choice**: In a file of its own, in the format of the configuration.
- **Reason**: `metrics.md` is generated as a whole and only written by its script, so it would have to carry values it does not measure. The same format lets the script read both files the same way.

### How does an override take back a configured value?

- **Options**:
  - Not at all, an override can only name another model or effort.
  - With the value `session`.
- **Choice**: With the value `session`.
- **Reason**: Otherwise a run could not let a step follow the main session once the configuration sets a value for it, since naming the model of the session would have to change with every session.
