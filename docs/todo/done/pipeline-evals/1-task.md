# Task: Pipeline Experiments

## Goal

- A change to the pipeline, such as to a stage definition, a skill, a convention or the model of a step, can be evaluated by running an experiment: runs of the pipeline started from different commits, such as before and after the change, compared side by side.
- A script starts the runs of an experiment, each in a headless session of its own, given the run to do, such as an idea, an item id or a task description, the model, the effort and the number of runs.
- A second script compares the runs of an experiment in one table, with what each ran with, its `metrics.md`, the `## Checks for the user` of its `4-handover.md` and a link to its handover, so their cost and their results can be judged side by side. How the runs join an experiment is left to the Plan stage.

## Motivation

- In the inert modifier baseline runs, cost and time differed by less than 10% between runs, while the findings per stage and the design of the result varied widely. The metrics alone show what a change costs, but not whether it made the result better.
- The baseline runs were started and compared by hand: a `claude -p` command per run with its own branch and session id, and the `## Summary` tables of each `metrics.md` copied into a table. Repeating this after each change to the pipeline is slow and easy to get wrong, such as by starting a run from a session that already holds context (issue 5 of the test run notes).

## Requirements

- The scripts only coordinate the runs and their comparison, as decided in `### How far do the experiments go?` and `### How is the result of a run judged?`. A check a script can do, such as a build or a required section, may be added later and is not required.
- Each run starts in a fresh headless session, on a branch of its own, in the autonomous mode, so runs do not share context and their `metrics.md` stays separate (issues 4 and 5 of the test run notes).
- Each run branches from the commit the script is started from, as decided in `### From which state does a run start?`.
- A run records what it ran with: the input, the model, the effort and the commit it started from, so runs before and after a change can be told apart. The item id in `metrics.md` does not show the input, since the Task stage sets the id.
- The comparison reads only the files of the runs, `metrics.md`, `4-handover.md` and the record of what each run ran with, so it does not depend on the transcripts.
- The record of an experiment lives in a folder of its own in `docs/pipeline/experiments/`, and the scripts live in `scripts/` of `snap-pipeline`, as decided in `### Where does an experiment live?`. The layout within the folder of an experiment is left to the Plan stage.

## References

- [snap-pipeline](../../../../agents/skills/snap-pipeline/SKILL.md) — The skill a run starts, and its mode.
- [metrics.py](../../../../agents/skills/snap-pipeline/scripts/metrics.py) — Writes the `metrics.md` that the comparison reads, including the sessions, the start commit and the end of a run.
- [4-handover.md](../../../../agents/workflow/pipeline/stages/4-handover.md) — Defines `## Checks for the user` of the handover document.
- [execution-metrics](../../execution-metrics/) — Checks the metrics of `3-execution.md` against real runs.
- `pipeline-test-runs.md` in the workspace folder, outside the repository — Notes of the inert modifier baseline runs: how they were started, their results and the issues they found. Notes of this kind become part of the record of an experiment.
- Branches `pipeline/inert-modifier-reference-baseline-2` and `pipeline/inert-modifier-reference-baseline-3` — Two baseline runs started headless, as an example of a run and its documents. They are not input to a comparison, since a fresh baseline starts once the scripts exist, and their `metrics.md` is in the format of an earlier `metrics.py`.

## Decisions

### How far do the experiments go?

- **Source**: user
- **Options**:
  - Minimal: a script that starts runs and a script that compares them, with the result judged by hand.
  - An LLM judge that rates the result of each run.
  - A redesign of `snap-pipeline` that runs each stage in a headless session of its own, which also tests that a stage resumes from the documents alone and gives exact metrics per stage.
- **Choice**: Minimal.
- **Reason**: The metrics already track cost, time and process health reliably, and a judgment by hand covers the quality of the result. A session per stage needs a second run driver, makes the step by step mode hard and ties runs to Claude Code. An LLM judge adds its own variance to results that already vary widely between runs.

### What does a run take as input?

- **Source**: user
- **Options**:
  - The run to do, given per call, such as an idea, an item id or a task description.
  - A fixed set of eval items kept in the repository, rerun after each change.
- **Choice**: The run to do, given per call.
- **Reason**: A change is tested on the run it matters to, without a set to keep up. A fixed set also has no place in the TODO list, since a finished run removes its idea from `ideas.md` and moves its item to `done/`.

### How is the result of a run judged?

- **Source**: user
- **Options**:
  - By hand, from the handover and the change of each run, with the `## Checks for the user` of each handover shown in the comparison and a link to the whole handover.
  - Against a checklist per input of what a good result has.
- **Choice**: By hand, from the handover.
- **Reason**: The scripts only coordinate. The design of a result is described in `## Summary` and `## Decisions to check` of the handover, which a link keeps out of the table. Without a fixed set of inputs, a checklist per input has no place to live and would be written anew for each experiment.

### From which state does a run start?

- **Source**: user
- **Options**:
  - The commit the script is started from.
  - The latest commit of `main`.
  - A fixed commit per input.
- **Choice**: The commit the script is started from.
- **Reason**: The runs use the pipeline under test, such as a change on a branch not merged yet. A fixed commit holds an old pipeline, as `de1cf4e` of the baseline runs did. This accepts that an input is only valid until its result is merged, since a later run would start from that result.

### Where does an experiment live?

- **Source**: user
- **Options**:
  - The record of an experiment in a folder of its own in `docs/pipeline/experiments/`, the scripts in `scripts/` of `snap-pipeline`.
  - Everything in `scripts/` of `snap-pipeline`.
  - Outside the repository, as the notes of the baseline runs.
- **Choice**: `docs/pipeline/experiments/` for the records, `scripts/` of `snap-pipeline` for the scripts.
- **Reason**: The record of an experiment is documentation about the pipeline and is kept for reference, while the scripts belong to the skill whose runs they start, next to `metrics.py`. Notes outside the repository cannot be followed from another machine.

## Findings

### Review 1

- **Found**: 4
- **Resolved**: The user's choice of the minimal form is recorded as a decision, the comparison reads a record of what each run ran with, and the reference to the baseline metrics states their earlier format. One finding rejected.

#### 1.1 The minimal form chosen by the user is not recorded as a decision

- **Kind**: missing decision
- **Location**: `## Requirements`, first bullet
- **Problem**: The user chose the minimal form, without an LLM judge and without a redesign of `snap-pipeline` that runs each stage in a session of its own. The Task stage records an approach the user chooses as a decision with the user as its source, but the document states the choice only as a requirement, without the options considered or the reason, such as that a session per stage would need a second run driver and a hard step-by-step mode.
- **Suggestion**: Add `## Decisions` with a decision such as `### How far do the evals go?`, with `user` as its source, the options (minimal evals, an LLM judge, a session per stage) and the reason. Keep the requirement short or refer to the decision.
- **Resolution**: Fixed as suggested. The requirement refers to the decision and keeps only that script checks are not required.

#### 1.2 The record of what a run ran with is not where the comparison reads

- **Kind**: self-contradiction
- **Location**: `## Requirements`, bullets on what a run records and on what the comparison reads
- **Problem**: A run records the eval item, the model, the effort and the commit of the pipeline it started from, while the comparison reads only what `metrics.md` already records. `metrics.md` holds the model and the effort per step and the start commit of the item's branch, but not the eval item nor the commit of the pipeline. The two commits only match if a run starts from the pipeline commit, which the open question **Start state** may change, such as a run from an old repository state with the current pipeline. The item id can also differ from the eval item, since the Task stage sets it. As written, the comparison cannot tell runs before and after a change apart from what it reads.
- **Suggestion**: State that the run record is part of what the comparison reads, such as a section `metrics.py` writes into `metrics.md` from arguments, or allow the comparison to read a record the start script writes next to it.
- **Resolution**: Fixed. The comparison reads `metrics.md` and the record of what each run ran with, and the requirement states why `metrics.md` alone does not show it. Where the record lives is left to the Plan stage.

#### 1.3 The referenced baseline metrics are in a format the script no longer writes

- **Kind**: outdated
- **Location**: `## References`, branches `pipeline/inert-modifier-reference-baseline-2` and `pipeline/inert-modifier-reference-baseline-3`
- **Problem**: The `metrics.md` on both branches was written by the earlier `metrics.py`, with a `Start` row, a `Commits` column counted from git commands and no `Main session` row. The current script, which the comparison reads, counts the main session as a whole, so the committed baseline files do not match the format a comparison of new runs reads, and the regenerated metrics of the test run notes are not on the branches. The reference reads as if the branches held comparable input.
- **Suggestion**: State that the `metrics.md` on the branches is in the earlier format and is to be regenerated with the current `metrics.py` before it serves as input, or reference the regenerated metrics instead.
- **Resolution**: Fixed with the first option.

#### 1.4 The motivation and the start state rest on notes outside the repository

- **Kind**: missing context
- **Location**: `## Motivation` and `## Open questions`, references to issues 4 and 5 of the test run notes
- **Problem**: The document refers to issues of `pipeline-test-runs.md` in the workspace folder by number, which is part of no repository. A later stage on another machine, or after the notes are cleaned up, cannot follow the references, which goes against the goal that the work can be continued from the documents alone.
- **Suggestion**: State the content of issues 4 and 5 in a few words where they are referenced, so the numbers are only a pointer.
- **Doubt**: The document already summarizes both issues in the same sentences, and the notes exist on the only machine the suite is worked on.
- **Resolution**: Rejected. The doubt holds: each reference to issue 4 or 5 already states its content, a run sharing context with a session and the metrics of two runs mixing, so the numbers are only a pointer.

### Review 2

- **Scope**: The changes of the resolve of review 1 and how they fit the rest of the document.
- **Found**: 1
- **Resolved**: The baseline branches are referenced as an example of a run, not as input to a comparison.

#### 2.1 The reference to the baseline branches states a step to take

- **Kind**: misplaced
- **Location**: `## References`, branches `pipeline/inert-modifier-reference-baseline-2` and `pipeline/inert-modifier-reference-baseline-3`
- **Problem**: The fix of 1.3 says the `metrics.md` on the branches "is regenerated with the current script ... before it serves as input to a comparison". That is a step of the work, not context, and `## References` holds only further context. It also leaves out that a regeneration depends on the transcripts of the sessions, which `metrics.py` leaves out with a warning once they are deleted after `cleanupPeriodDays`, so the regenerated file can silently lack usage. Whether the baseline runs serve as input at all is open, since the test run notes drop the comparison and start a fresh baseline once the eval scripts exist.
- **Suggestion**: Keep the reference to the format only, such as "is in the format of an earlier `metrics.py` ... and needs regenerating, which depends on the transcripts of its sessions, before a comparison can read it", or drop the branches as input and refer to them only as an example of how runs were started.
- **Doubt**: The sentence is short and a Plan stage would find the format difference anyway. Whether the baseline is reused is decided later.
- **Resolution**: Fixed with the second option, since the user abandoned the comparison of these runs and starts a fresh baseline once the eval scripts exist. The format is kept as a note, so the files are not taken as a model of the current one.

### Review 3

- **Source**: user
- **Found**: 4
- **Resolved**: The task describes experiments that take the run to do as input, start from the current commit, are judged by hand from the handover and are recorded in `docs/pipeline/experiments/`. The open questions are replaced by four decisions of the user, and the checklist is dropped.

#### 3.1 The input of a run is given per call, not a fixed eval set

- **Kind**: user feedback
- **Location**: `## Goal`, first bullet, and `## Open questions`, **Eval set** and **Location of eval items**
- **Problem**: The user wants the script to take the run to do as its input, such as an idea or an item id, instead of rerunning a fixed set of eval items kept in the repository. The goal, the open questions about the eval set and where eval items live, and the item's title rest on a fixed set.
- **Suggestion**: State in the goal that the run script takes the run to do as input, together with the model, the effort and the number of runs. Remove the open questions **Eval set** and **Location of eval items**, and record the choice as a decision with the user as its source. Consider a title that does not promise evals of a fixed set, such as "Pipeline Experiments".
- **Resolution**: Fixed as suggested, in `### What does a run take as input?`. The title is "Pipeline Experiments" and the goal speaks of experiments, matching `docs/pipeline/experiments/`.

#### 3.2 The checklist is dropped

- **Kind**: user feedback
- **Location**: `## Goal`, last bullet, and `## Open questions`, **Checklist format**
- **Problem**: The user wants the scripts to only coordinate: start the runs and compare them. Without a fixed eval set, a checklist per item has no place. The quality of a result is judged by hand from the handover of each run.
- **Suggestion**: Remove the checklist from the goal and the open questions. State that the comparison shows the `## Checks for the user` of each run's handover next to its metrics, so the runs can be judged by hand side by side. Record the choice as a decision with the user as its source, and adjust the reason of `### How far do the evals go?`, which names the checklist.
- **Resolution**: Fixed as suggested, in `### How is the result of a run judged?`. The decision of review 1 is renamed to `### How far do the experiments go?` and no longer names the checklist. The comparison also reads `4-handover.md`.

#### 3.3 A run starts from the commit the script is started from

- **Kind**: user feedback
- **Location**: `## Open questions`, **Start state**
- **Problem**: The user decided that a run branches from the commit the script is started from, not necessarily `main`, and accepts that an input is only valid until its result is merged.
- **Suggestion**: Replace the open question with a requirement and a decision with the user as its source.
- **Resolution**: Fixed as suggested, in `### From which state does a run start?`. With no open question left, `## Open questions` is removed.

#### 3.4 Experiments are recorded in `docs/pipeline/experiments/`

- **Kind**: user feedback
- **Location**: `## Requirements`, the record of what a run ran with
- **Problem**: The user decided that the record of an experiment lives in `docs/pipeline/experiments/`, one folder per experiment, holding what each run ran with, the comparison and notes such as those of `pipeline-test-runs.md`. The scripts stay in `scripts/` of `snap-pipeline`, next to `metrics.py`.
- **Suggestion**: Add a requirement for the location and a decision with the user as its source. Where the records of the runs themselves go within an experiment's folder is left to the Plan stage.
- **Resolution**: Fixed as suggested, in `### Where does an experiment live?`.

### Review 4

- **Scope**: The changes of the resolve of review 3 and how they fit the rest of the document.
- **Found**: 3
- **Resolved**: The goal states that an experiment compares runs from different commits, and the comparison links to each handover. The id stays.

#### 4.1 The goal no longer says how runs before and after a change are compared

- **Kind**: vague goal
- **Location**: `## Goal`, first and third bullets, and `## Requirements`, the record of what a run ran with
- **Problem**: The goal evaluates a change by "several runs of the pipeline, compared side by side", and the comparison covers "the runs of an experiment". Since a run branches from the commit the script is started from, all runs of one start share one pipeline, so they only show the variance of that pipeline. Telling a change apart needs runs from before and after it, which the requirement on the record of a run assumes ("so runs before and after a change can be told apart"), but the goal does not say whether an experiment holds runs started from several commits, or whether the comparison reads several experiments. Without it, the goal cannot tell when a change "can be evaluated".
- **Suggestion**: State in the goal that an experiment collects runs started from different commits, such as before and after a change, and that the comparison shows them in one table with what each ran with. Leave how the runs join an experiment to the Plan stage.
- **Resolution**: Fixed as suggested. The comparison also shows what each run ran with.

#### 4.2 `## Checks for the user` does not show the design of a result

- **Kind**: missing
- **Location**: `## Goal`, third bullet, and `### How is the result of a run judged?`
- **Problem**: The motivation is that the design of the result varied widely between runs, such as the inert value and the previews chosen. `## Checks for the user` of `4-handover.md` is optional and holds only the checks the agent could not do, such as whether an animation runs smoothly, so it can be empty and does not describe the design. The design and the choices made are in `## Summary` and `## Decisions to check` of the handover, and in the change itself. Judging the results side by side from the checks alone misses what the motivation names.
- **Suggestion**: Let the comparison show, or link to, `## Summary` and `## Decisions to check` of each handover next to its metrics, or state that the result is judged by hand from the whole handover and the change of each run, with the checks as one part.
- **Doubt**: The user chose the checks of the handover as the basis, and showing more sections may make the table too large to read. A link per run to its handover may be enough.
- **Resolution**: Fixed with a link per run to its handover, as the doubt proposes. The result is judged from the whole handover and the change, and the table keeps only the checks.

#### 4.3 The title of the item no longer matches its id

- **Kind**: inconsistent terms
- **Location**: Title, and the id `pipeline-evals` of the item's folder and branch
- **Problem**: The title is "Pipeline Experiments", while the folder, the branch `pipeline/pipeline-evals` and the removed idea still say "evals". The document no longer uses "eval" anywhere, so a later stage or a link `docs/todo/pipeline-evals/` names a concept the item dropped.
- **Suggestion**: Rename the id to `pipeline-experiments`, including the folder and the branch, or accept the mismatch since the id only needs to be unique.
- **Doubt**: Renaming the branch and worktree in the middle of a run costs more than the mismatch, and the id is not shown to consumers.
- **Resolution**: Rejected. The doubt holds: the id only needs to be unique, and renaming the branch and the worktree of a running item costs more than the mismatch.
