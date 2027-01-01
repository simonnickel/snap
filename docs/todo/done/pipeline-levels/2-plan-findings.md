# Plan Findings: Pipeline Levels

## Review 1

- **Found**: 5 findings
- **Resolved**: The script handles an unreadable file of the item and an unreadable `--set` itself, so a stage keeps its level and limit. `metrics.md` lists whole configurations and is written at the start of every run. The trial of `basic` has to use the limit.

### 1.1 A run that cannot keep its level does not continue with `standard`

- **Kind**: failing situation
- **Location**: `## Steps`, `### 3. Skills`, "If the level cannot be kept, the run continues with `standard` and reports it"
- **Problem**: The stages read the level from the item's `step-values.json` through the script, so what they use does not follow from what the run decides. The statement is wrong in both situations in which keeping fails:
  - The item's `step-values.json` cannot be read, such as after a broken manual edit. The script then fails for each stage as well (tried with the current script: a `JSONDecodeError`). By the plan's own fallback, each stage runs with the limit 3 of `snap-refinement-loop` and without parameters, so Task and Handover get up to three reviews and the Handover runs on the model of the session. That is not `standard`.
  - A resumed run with `--level extended` cannot write the file, which still holds `basic`. The stages use `basic`, while the run reports `standard`.
- **Suggestion**: Describe what the stages really use, or make the statement true, such as by letting the script fall back to `standard` with a note when the item's file cannot be read. Then the fallback of `snap-pipeline-stage` is left for a script that cannot run at all.
- **Resolution**: Fixed, by letting the script use `standard` with a note when the file cannot be read. Where the level cannot be written, the run reports the level the script prints, which is the one the stages use.

### 1.2 A `--set` that cannot be read loses the level of a single stage

- **Kind**: failing situation
- **Location**: `## Steps`, `### 3. Skills`, `snap-pipeline-stage`, "If the script fails"
- **Problem**: `snap-pipeline-stage` passes each `--set` in the same call that gets the parameters and the limit. With a value the script cannot parse, such as `--set work.model`, it exits with an error and prints nothing (tried with the current script). The stage then runs without the level kept with the item and with the default limit 3, so a Plan stage of an item with `basic` can get three reviews instead of one. The task requires that a stage run on its own uses the level. The plan avoids the same problem for `snap-pipeline` with a separate call, but not here. Until now, only overrides were lost this way.
- **Suggestion**: Let the stage call the script again without the `--set` values when the call with them fails, and report the values left out.
- **Resolution**: Fixed, but in the script instead of the skill, see the decision "What happens with a `--set` that cannot be read?".

### 1.3 How several sets of overrides are listed in `metrics.md` is open

- **Kind**: undecided step
- **Location**: `## Steps`, `### 2. Metrics`, "the earlier values that `metrics.md` lists stay before the new ones"
- **Problem**: The level is one value, so a list of levels shows their order. The overrides are a list already, so appending does not show where the earlier set ends. `plan.work.model=haiku`, `plan.work.model=sonnet`, `task.work.effort=high` can be one or two changes, and it stays unclear whether an override that is only in the earlier part still applied after the resume. A change from no override to one is not covered either: `–` followed by a value, or only the value, which looks like a run with a single configuration. The decision for option B says that the point is to see that a run is a mix.
- **Suggestion**: State that each set of overrides is listed as a whole and is recognizable as one, including the empty set and a run without a level, and cover both in `metrics-test.py`.
- **Resolution**: Fixed. One field `Configuration` replaces `Level` and `Overrides`, with each combination of a level and its overrides as one value, also without overrides or a level. The tests cover the changes between them.

### 1.4 A level or an override of an interrupted stage can be missing in `metrics.md`

- **Kind**: failing situation
- **Location**: `## Steps`, `### 2. Metrics` and `### 3. Skills`, "Both come before the first `metrics.md`"
- **Problem**: `snap-pipeline` writes `metrics.md` at the start only for a new branch, and otherwise after each stage. A run resumed with `--level extended`, interrupted within its first stage and resumed again with `--level basic` never writes `extended`, although its subagents ran with it and their steps count in the metrics. The run then looks like one without `extended`, which the decision on a changed level wants to prevent. This is rare, since it takes two changes with an interruption between them.
- **Suggestion**: Write `metrics.md` also at the start of a resumed run, after the level and the overrides are kept, without `--begin now`.
- **Doubt**: The table of the steps still shows the efforts and models of these subagents, and the situation is rare enough that documenting it may do.
- **Resolution**: Fixed as suggested. Trial run 3 checks it.

### 1.5 The trial of `basic` can pass without the limit being used

- **Kind**: unverified part
- **Location**: `## Verification`, `### Trial runs`, run 1
- **Problem**: "No stage has a second full review, also when its first one has findings" is the only check that `snap-pipeline-stage` passes the printed limit to the loop. The loop also ends after a first review without findings, which is likely for a change of one sentence. If the first reviews of Plan and Execution find nothing, the check passes even when the skill ignores the limit. Task and Handover cannot show it either, since the task is committed and the Handover had the limit 1 before.
- **Suggestion**: Require that the first review of Plan or Execution has a finding, such as with an item that has a flaw the review will report, and repeat the run otherwise.
- **Doubt**: Most first reviews find something, so the trial probably shows it anyway. The changed instruction is also short enough to check by reading.
- **Resolution**: Fixed as suggested. The trial is repeated with a flawed task when neither first review has a finding.

## Review 2

- **Scope**: the changes of the resolve of review 1 to the plan and how they fit the rest of it
- **Found**: 2 findings
- **Resolved**: The run and the stage both report what they could not use before their first step, and trial runs 4 and 5 check it before they are interrupted.

### 2.1 A `--set` of a run that is left out is not reported

- **Kind**: failing situation
- **Location**: `## Steps`, `### 3. Skills`, `snap-pipeline`
- **Problem**: The script now leaves out a `--set` it cannot read with a note and succeeds. Only `snap-pipeline-stage` is told to report the notes. A `--set` given to `snap-pipeline`, such as `--set plan.reviews=haiku`, is left out when the run keeps the overrides, so it is not in the item's file and no later stage gets a note about it. By the plan, the run does not say that the override is missing, and the configuration in `metrics.md` looks as intended. Until now, the failing call at least showed the error.
- **Suggestion**: Let `snap-pipeline` report the notes of its own calls as well, and check it in a trial run, such as run 4 with an additional unreadable `--set`.
- **Resolution**: Fixed as suggested.

### 2.2 Trial run 5 is interrupted before the stage reports

- **Kind**: unverified part
- **Location**: `## Verification`, `### Trial runs`, run 5, "the stage reports the one left out"
- **Problem**: Each run of 5 is interrupted once its first review has started, but `snap-pipeline-stage` reports in its last phase, and the step does not say that the note is reported earlier. The check then fails or cannot be done, although the skill is right.
- **Suggestion**: Let the stage report the notes right after it gets the parameters, or let this one run finish.
- **Resolution**: Fixed, with the first option: the stage reports the notes right after it gets the parameters. The same holds for the run, since trial run 4 is interrupted early as well.

## Review 3

- **Found**: 2 findings
- **Resolved**: The plan states what `extended` does in a session at and above `high`, and the search for the removed configuration can find a leftover.

### 3.1 In a session with effort `high`, `extended` is the same as `standard`

- **Kind**: wrong statement
- **Location**: `## Steps`, `### 4. Documentation`, "in a session with an effort above `high`, `extended` lowers the effort of Plan and Execution", and the reason of "Which effort does `extended` use?"
- **Problem**: The limit to document starts above `high`. In a session that runs with `high` itself, every step of `extended` gets the model, the effort and the iterations it gets with `standard`, so the user chooses the level for more quality and gets the same run, while `metrics.md` lists two different configurations. The task describes `extended` as "like `standard`, with a higher effort for Plan and Execution", which does not hold there. The recorded runs use `medium`, so the situation is uncommon.
- **Suggestion**: Add to the documented limit that `extended` raises the effort only in a session below `high` and changes nothing at `high`, and name it in the reason of the decision as well.
- **Resolution**: Fixed as suggested.

### 3.2 The search for the removed configuration finds nothing even before the change

- **Kind**: unverified part
- **Location**: `## Verification`, `### Reading`, "`git grep` finds no mention of `agents/workflow/pipeline/step-values.json`"
- **Problem**: Nothing outside of `docs/todo/` spells out this path, so a search for it already finds nothing now (tried with `git grep`). `step-values.md` names the file as `step-values.json` and links it relatively, and `step-values.py` and its test join the path from parts. The check passes even when such a leftover remains, such as the link in `step-values.md`. A search for `step-values.json` alone also finds the file of an item, which stays.
- **Suggestion**: Search for `step-values.json` and check that each match outside of `docs/todo/` means the file in the item's folder.
- **Doubt**: Whoever does the check may search for the file name anyway, and the broken link would probably show when reading `step-values.md`.
- **Resolution**: Fixed as suggested. The check also covers the scripts, which join the path from parts, and the limits by stage are a check of their own.

## Review 4

- **Scope**: the changes of the resolve of review 3 to the plan and how they fit the rest of it
- **Found**: nothing
