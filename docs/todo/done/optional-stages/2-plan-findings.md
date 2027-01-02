# Plan Findings: Optional Stages

## Review 1

- **Found**: 3
- **Resolved**: The plan covers a resumed run that lacks the description of the item, with a decision and a trial run, and a skipped stage that is run on its own. The check that earlier documents are not reviewed again can now fail.

### 1.1 A resumed run loses the description of an item whose task was skipped

- **Kind**: failing situation
- **Location**: `## Steps`, 4 and 5
- **Problem**: The run passes the idea or the description on "until one that runs has recorded it", but it only holds them in its arguments and its session. With a level that skips the Task stage, `1-task.md` is committed with only the skip line. If the run is interrupted before the next stage that runs has written its document, a run resumed with the id of the item finds no statement of what to do, only the title. An idea can still be looked up in `ideas.md`, a rough description is gone. The same holds when every stage is skipped. This breaks the goal **Resumable** of `pipeline-overview.md`, and neither the plan nor the limits of step 7 mention it. No check covers it, since the second trial run resumes after `3-execution.md` has recorded the goal.
- **Suggestion**: Decide what a resumed run does when no document states the goal. The simplest way is to take the idea or the description from the arguments of the resumed run again and to end with a message when it is missing, instead of letting a stage guess from the title. State the limit in `step-values.md`. Alternatively, keep the description in a file of the item's folder that is committed with the first skipped stage.
- **Resolution**: Fixed with the first option. The run asks for the missing description, or ends when it cannot ask, and `step-values.md` states the limit. A fourth trial run checks it. Decision: "Where does a resumed run get the description of an item whose task was skipped?".

### 1.2 No check fails when a review reviews the earlier documents again

- **Kind**: uncovered requirement
- **Location**: `## Verification`, trial run 2
- **Problem**: The requirement that a review uses the documents of the earlier stages without reviewing them again is checked only by "The review of the Handover records no finding about the documents of the earlier stages themselves". That also holds without step 6 whenever the earlier documents have no visible problem. In this trial, two of the three contain only the skip line, so the check says little about the changed skill.
- **Suggestion**: Before resuming, put an obvious problem of its own into `3-execution.md` that does not affect the Handover, such as a typo or a wording issue, and check that the review does not record it.
- **Resolution**: Fixed as suggested. The check replaces the earlier one in trial run 2.

### 1.3 A direct request to run a skipped stage only writes the skip document

- **Kind**: failing situation
- **Location**: `## Steps`, 4
- **Problem**: The skip is decided in `snap-pipeline-stage`, which the skills of the single stages, such as `snap-pipeline-2-plan`, also run. When the user asks for a stage that the `step-values.json` of the item skips, such as to plan an item after all, the skill writes or keeps the skip document and does not do what was asked. The plan does not say that this is intended or how the user gets the stage made.
- **Suggestion**: State in `step-values.md`, next to the other limits, that the values of the item also apply to a stage run on its own, and that changing the stage in `step-values.json` makes it run. Let the report of a skipped stage name the file.
- **Doubt**: It is rare, since an item has the file only after a run was started or the user wrote it, and the report already says that the stage was skipped.
- **Resolution**: Fixed as suggested. The doubt holds for how often it happens, but the fix is one sentence in the report and one in `step-values.md`.

## Review 2

- **Scope**: the changes made for review 1 and how they fit the rest of the plan
- **Found**: 1
- **Resolved**: The check for a missing description moved from the run to the stage, so one rule covers a run and a stage run on its own.

### 2.1 A stage run on its own does not notice that the description is missing

- **Kind**: failing situation
- **Location**: `## Steps`, 4 and 5
- **Problem**: The check that a document, an idea or a description states what to do is only part of `snap-pipeline`. Step 4 now also covers a stage that is run on its own, but not this case: when the Task stage was skipped and nothing has recorded the goal, `snap-pipeline-2-plan` with only the id starts the subagent without a statement of what to do. Its `argument-hint` names only the id, so the user is not told to add one. The subagent works without asking, so it guesses the goal from the title. This is rare, since it needs a skipped task and a stage started by hand before another one recorded the goal, but the result is work on a guessed goal.
- **Suggestion**: Move the check from step 5 to step 4, before the make step of a stage that is not skipped. `snap-pipeline-stage` runs in the main session and can ask the user, and the run uses it for every stage, so one rule covers both. Step 5 then only passes the idea or the description on and lets the id and a description be given together.
- **Resolution**: Fixed as suggested. The fourth trial run also checks a stage run on its own.
