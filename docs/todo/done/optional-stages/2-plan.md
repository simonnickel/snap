# Plan: Optional Stages

## Approach

- A level leaves out the Plan stage with `"plan": "skip"` in place of its values. The copy in the item's folder, `step-values.json`, shows it the same way.
- `step-values.py` is the only place that reads it. For a skipped stage, it prints the line ``Skipped by the level `<name>`.`` instead of a limit and parameters. `"skip"` works only for the Plan stage. For any other stage the script fails, which already ends the run.
- `snap-pipeline-stage` calls the script before the first step anyway. When it gets this line, it writes the document of the stage with its title and the line, unless there already is one, and starts no subagent. There is nothing to review or approve.
- `snap-pipeline` does not change. It commits the document like that of every stage and continues with the first stage without a committed document. So a skipped stage counts as done, whichever level a resumed run gets.
- `metrics.py` recognizes a skipped stage by its document, not by `step-values.json`, since a resumed run can replace that file.
- One rule in `pipeline-overview.md` covers what is missing: a stage that needs something from a skipped stage decides it itself and records it in its own document. For the Execution stage, this is the approach and the checks that verify the result.

## Steps

### 1. Levels and values

- `agents/skills/snap-pipeline-stage/scripts/step-values.py`: for a stage that can be skipped and has the value `"skip"`, print only the line for the document.
- `agents/skills/snap-pipeline-stage/scripts/step-values-test.py`:
  - A skipped Plan stage prints exactly that line.
  - `"skip"` for Task, Execution or Handover fails.
  - A committed level can have `"skip"` for the Plan stage. Every other stage needs its complete values.
- `agents/workflow/pipeline/levels/basic.json`: `"plan": "skip"`, and `when` says that the level leaves out the Plan stage. `standard.json` and `extended.json` stay unchanged.
- `agents/workflow/pipeline/step-values.md`:
  - A level sets which stages run, how it leaves one out and for which stage this works.
  - To run a skipped stage after all, give it values in the item's `step-values.json` and run the stage on its own.

### 2. Metrics

- `agents/skills/snap-pipeline/scripts/metrics.py`: a stage whose document has the line directly below its title shows `skipped` in the column **Iterations** of the summary, and the explanation above the table covers it. The other columns stay as they are, so the cost of a stage that was started before it was skipped is still counted. `evaluate.py` of `snap-experiments` needs a number in **Findings** and accepts a word in **Iterations**.
- `agents/skills/snap-pipeline/scripts/metrics-test.py`: a skipped stage without a step is listed as `skipped`. A stage whose document contains the line only further down is not.

### 3. Stage definitions

- `agents/workflow/pipeline/pipeline-overview.md`:
  - `## Stages`: the level can leave out the Plan stage, and the numbers stay the same.
  - `### Working on a stage`: the rule for what a stage needs from a skipped one.
  - `## Documents`: what the document of a skipped stage contains, with the exact line.
- `agents/workflow/pipeline/stages/3-execution.md`, so each part also holds without a plan:
  - The introduction, `## Input` and `## Output` start from the documents of the earlier stages. The change reaches the goal of the task, as the plan describes if there is one.
  - `### Document`: a section `## Approach`, required only without a plan, with the chosen way to reach the goal. `## Verification` has the checks of the plan, or without one its own checks that the goal is reached and each requirement is met, with their results.
  - `## Review criteria`: **Failed verification** also applies to the document's own checks, and without a plan to a requirement that no check covers. **Beyond the plan** does not flag a part only because there is no plan.
- `agents/workflow/pipeline/stages/1-task.md`: `## Approach` leaves how to reach the goal to the later stages instead of the Plan stage.

### 4. Skills

- `agents/skills/snap-pipeline-stage/SKILL.md`: what to do for a skipped stage, as described in [Approach](#approach).
  - It continues with the report, which names the level that skipped the stage, and says so if it kept an existing document.
  - A document of the stage that already exists, such as a plan the user made before the run and did not commit, stays as it is, and the later stages use it.
- `agents/skills/snap-pipeline-review/SKILL.md`: the review of the Execution stage does the checks of the plan, or without one those in `3-execution.md`. The description matches.
- `agents/skills/snap-pipeline-3-execution/SKILL.md`: the description no longer requires a plan.

### 5. TODO list

- `docs/todo/ideas.md`: **Approach in a task** quotes that `stages/1-task.md` leaves the approach to the Plan stage. Adjust it to the new text.

## Verification

### Scripts

- `step-values-test.py` and `metrics-test.py` pass.
- For a folder with a copy of each level, `step-values.py` prints the line for the Plan stage with `basic`, and the same output as at the start commit for every other stage and level.

### Trial runs

Headless, in a temporary clone of this branch. `setup-project.sh` of the clone, called with the clone as the folder, links its skills to the clone itself. The item is a small one made for the trial, with a committed `1-task.md`, such as one sentence to add to a document.

1. **Run with `--level basic --autonomous`** reaches the handover:
   - `2-plan.md` has only its title and the line, and is committed. No subagent ran for the Plan stage and there is no `2-plan-findings.md`.
   - `3-execution.md` has an `## Approach`, and a check with its result for each requirement of the task.
   - `metrics.md` shows the Plan stage as `skipped`.
   - The documents are numbered as before, and `step-values.json` in `done/` has `"plan": "skip"`.
2. **Resume with another level**: a run with `--level standard --autonomous` starts with the Execution stage and leaves `2-plan.md` unchanged.
   - It works in a fresh clone of the one of run 1, since a copied worktree still points to the repository it was copied from. The clone gets the item's branch at the commit of the skipped `2-plan.md`, a worktree for it and its own `setup-project.sh`.
   - The prompt says to continue in that worktree, since a headless run cannot answer the question.
   - The run can be stopped once the make step of Execution has started. `metrics.py`, called then, still shows the Plan stage as `skipped`, although `step-values.json` has values for it.
3. **Existing plan**: with an uncommitted `2-plan.md` that has content and `basic` in the item's folder, `snap-pipeline-2-plan` leaves the file unchanged and reports that the stage is skipped and the document was kept.
4. **Running a skipped stage after all**: with the `2-plan.md` of a skipped stage and the values of `standard` for the Plan stage in the item's folder, `snap-pipeline-2-plan` starts the make step, which replaces the document with a plan.

### Reading

- Each match of `git grep -niw plan -- agents README.md docs/documentation.md docs/suite` also holds for an item without a plan, or is about the Plan stage itself.

## Out of scope

- **Leaving out other stages**: Task, Execution and Handover always run. [design-stage](../../design-stage/) adds its own stage to the ones that can be skipped.
- **`snap-experiments`**: its `docs/questions.md` links to the folder of this item, which moves to `done/`. It is another repository, so the handover names it for the user.

## Decisions

### How does a level leave out a stage?

- **Options**:
  - A: It has no entry for the stage.
  - B: The entry of the stage is `"skip"`.
- **Choice**: B
- **Reason**: The file of an item says that the stage is left out. With A, an entry that is missing by mistake would silently skip the stage, while it fails now.

### What happens when the user runs a skipped stage on its own?

- **Options**:
  - A: It is skipped as in a run, and the user gives it values in `step-values.json` to run it.
  - B: It runs, with the values of `standard`.
- **Choice**: A
- **Reason**: The file of the item always says what happens, and the stage works the same with and without a run. B needs a second source for the values and a way to tell both cases apart. The cost is an extra edit in a rare case. An item without the file is not affected, since `standard` applies to it.

### What happens to a plan that already exists when the level skips the stage?

- **Overrides**: the requirement in [1-task.md](1-task.md) that the document of a stage that is left out only says that it was skipped.
- **Options**:
  - A: The document of the skipped stage replaces it.
  - B: It stays, and the later stages use it.
- **Choice**: B
- **Reason**: The plan can be uncommitted, such as one the user made before the run, so A would lose it for good. `metrics.md` then does not show the stage as skipped, which is right, since there is a plan. This also keeps the draft of a run that was interrupted in the Plan stage and resumed with a level that skips it. It can be unfinished or have open findings, which is accepted: the case is rare, the report names the kept document, and Execution is still reviewed against the task.

### How often does `basic` review the Execution stage, now that no plan is reviewed before it?

- **Options**:
  - A: At most once, as before.
  - B: More often, such as 3 times as in `standard`.
- **Choice**: A
- **Reason**: The level is for items whose approach is clear, and B would spend part of what leaving out the plan saves. The combination is not tested: the runs without a plan in the experiment had a limit of 3. A mistake in the approach is found only in the one review of the finished change, and the fix for it gets only a check.
