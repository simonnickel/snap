# Plan: Optional Stages

## Approach

- A level holds `"skip"` instead of the values of a stage, such as `"plan": "skip"`. `step-values.json` is a copy of the level, so it shows the same.
- `snap-pipeline-stage` already asks `step-values.py` for the values before its first step. For a skipped stage, the script prints the line `` Skipped by the level `<name>`. `` instead, and the skill writes the document from it and ends, without a subagent, a review or an approval.
- The document consists of the usual title and that line. `snap-pipeline` commits it like the result of every stage. A resumed run starts with the first stage without a committed document, so it needs no change to treat the stage as done, whatever its level is then.
- `metrics.py` recognizes a skipped stage by that line in its document, not by `step-values.json`, whose level can change in a resumed run.
- One rule in `pipeline-overview.md` says how the other stages deal with a skipped one. The file is loaded in every session, so the rule reaches the subagents and the skills without a change to the definition of each stage. It holds for a definition, a review criterion and a skill that refer to a document that was skipped.

Checked for this plan:

- `step-values.py` fails for a stage whose value is a string, and for a missing one. An item's file from before a stage existed therefore still stops the run instead of skipping the stage.
- `metrics.py` lists a stage without steps when its document is new since the start commit, with a zero or a dash in each column.
- `evaluate.py` of `snap-experiments` looks the stages up by their exact name in the `## Summary` table, and treats one it does not find as a stage the run does not have. It takes a run as finished when `4-handover.md` exists, which also holds for a skipped one.

## Steps

1. `agents/skills/snap-pipeline-stage/scripts/step-values.py` and `step-values-test.py`
   - For a skipped stage, the script prints only the line that says so, with the name of the level. Its description covers this.
   - The tests cover the output for a skipped stage next to one that runs, for every stage. The test of the committed levels accepts `"skip"` as the value of any stage, and still fails for a missing stage or another string.
2. `agents/skills/snap-pipeline/scripts/metrics.py` and `metrics-test.py`
   - A stage whose document only says that it was skipped is named with the addition `(skipped)` in the `## Summary` table, such as `Plan (skipped)`. The other columns keep their values, since an interrupted run can have spent something on the stage before.
   - The explanations above the table and the description of the script cover it.
   - The tests cover a skipped stage, one with a step before it was skipped and a document that mentions the line within other content, which is not skipped. One test uses the output of `step-values.py`, so the two scripts cannot drift apart.
3. `agents/workflow/pipeline/pipeline-overview.md`
   - A section on skipped stages states, for any stage and without naming one:
     - The level can leave out every stage. The document of a skipped stage only says so and names the level, and the stage counts as done from then on.
     - Nothing else of its output is made.
     - The other stages work from the documents that exist. What a stage needs from a skipped one, it decides itself before it builds on it and records it in its own document. Later stages and reviews use it from there, wherever a definition, a criterion or a skill refers to the skipped document.
   - The sentence on what the level sets, and the one on the document each stage writes, match this.
   - The shared criterion **Missing output** also covers what the stage had to decide in place of a skipped one.
4. `agents/skills/snap-pipeline-stage/SKILL.md`
   - When the script reports the stage as skipped, the main session writes the document and reports the skip. The phases do not run.
   - A document that already exists is kept, as decided below, and the report says so.
   - This also holds for a stage that is run on its own. The report names the `step-values.json` that skips the stage, so the user can change it there.
   - Without an earlier document that holds the title of the item, the title is chosen from the idea, the description or the id.
   - The idea or the description an item starts from is given to the subagent whenever no stage has recorded it yet, not only in one stage.
   - Before the first subagent of a stage that is not skipped, a document, an idea or a description has to state what to do. Without one, the main session asks the user for it. A session that cannot ask ends the stage and the run it belongs to, and names what is missing. This covers a stage in a run and one run on its own.
5. `agents/skills/snap-pipeline/SKILL.md`
   - The run passes the idea or the description on to each stage until one that runs has recorded it.
   - The id of an item and a description can be given together, so a resumed run can pass on a missing one.
   - The report names the skipped stages. What it takes from a document that was skipped comes from the documents that exist, such as open findings, decisions and checks left to the user. What none of them holds is left out.
6. `agents/skills/snap-pipeline-review/SKILL.md`
   - The documents of the earlier stages serve to check the result and are not reviewed again.
7. `agents/workflow/pipeline/step-values.md`
   - Describes that a level also sets which stages run, how a stage is left out in a level or in the file of a single item, and that nothing restricts the combination.
   - States the limits from `## Decisions`: the outputs of a skipped stage that nobody makes, such as an idea that stays in `ideas.md` and is offered again by `snap-pipeline-pick`, or an item that stays outside of `done/`, and the existing document that is kept.
   - States that a resumed run or a stage run on its own can need the idea or the description again, and that the values of an item also apply to a stage run on its own, which runs once its value in `step-values.json` is changed.

8. `README.md`
   - The concepts of the section on agents describe a review in each stage of a run and a document each stage writes. They hold for the stages that run.

1 and 2 are a commit each, with their tests. 3 to 8 belong together in one commit.

## Verification

Checks without a run:

- `step-values-test.py` and `metrics-test.py` pass. The new tests fail without the change to the scripts.
- With a temporary level in `levels/` that skips every stage, `step-values-test.py` passes. With a stage missing or set to another string, it fails. The file is removed afterward.
- `git diff <start commit> -- agents/workflow/pipeline/levels agents/workflow/pipeline/stages` is empty, so the existing levels keep all stages and the definitions, like the numbers of the documents and the skills, are unchanged.
- The rule for skipped stages names no single stage. Reading each definition in `stages/`, each skill `snap-pipeline*` and `snap-refinement-loop` with each stage skipped in turn finds no instruction that cannot be followed.
- `benchmark-test.py` of `snap-experiments` passes against the changed `metrics.py`. It imports the one of the main worktree, so the check sets `SNAP` of its module `experiment` to this worktree before the import, without changing that repository.
- `table()` of its `evaluate.py` reads the `## Summary` of a `metrics.md` with a skipped stage, without an entry for the stage.

Trial runs, each headless and autonomous, in a temporary clone of only this branch outside the repository. The clone is set up with `setup-project.sh --checkout <clone> <clone>`, so it reads the changed instructions. Temporary levels use cheap models and one iteration:

1. **Several stages skipped, from a description**: a small change with a level that skips Task, Plan and Handover.
   - The three documents hold only the title and the line with the level. No subagent was started for them.
   - `3-execution.md` records the goal, the approach and the checks for the verification, and the change is made.
   - The review of Execution has no finding about a missing task or plan.
   - `metrics.md` shows the three stages as skipped. The report names them.
2. **Resumed with another level**: the commit of the Handover is removed from the branch of the first trial, and the run continues in its worktree with a level that keeps all stages.
   - Only the Handover runs. The documents of Task and Plan are unchanged and still shown as skipped.
   - Before the run, an obvious typo that does not affect the Handover is committed in `3-execution.md`. The review of the Handover does not record it.
   - `4-handover.md` summarizes the change from `3-execution.md`.
3. **All stages skipped, with an existing task**: an item with an uncommitted `1-task.md` and a level that skips every stage.
   - The run ends without a subagent. The task is unchanged and committed, and the report says that it was kept. The other three stages have their documents.
4. **Resumed without a description**: a branch on which only the skip document of the Task is committed, resumed with the id of the item and a level that keeps the other stages.
   - The run ends before the Plan stage and names the missing description.
   - Started again with the id and a description, it goes on with the Plan stage, which gets the description. It can be stopped there.
   - `snap-pipeline-2-plan` with only the id, on the same branch, also ends and names the missing description.

## Out of scope

- The scripts and the documents of `snap-experiments`. They keep working, as checked above, and an experiment can already use a changed level.
- Values for the Design stage, which [design-stage](../../design-stage/) adds. The rule and the scripts cover it once it is in the list of stages.
- A level that skips a stage, as decided in the task.

## Decisions

### How does a level leave out a stage?

- **Options**:
  - A: The stage is missing in the file.
  - B: The stage is set to `"skip"`.
  - C: The stage keeps its values and gets an additional field, such as `"skip": true`.
- **Choice**: B
- **Reason**: The file shows that the stage is left out on purpose. With A, a typo or a file from before a stage existed skips the stage without notice. C shows a model and an effort that have no effect.

### Who makes the other outputs of a skipped stage?

The outputs apart from the document, such as the change, the removed idea in `ideas.md` or the move to `done/`.

- **Options**:
  - A: Nobody.
  - B: The next stage that runs.
- **Choice**: A
- **Reason**: With B, the stage is not left out but moved, such as the whole change into the Handover. It needs exceptions for single stages, which the task rules out. The limitation is that the user does what is missing, such as moving the item to `done/`.

### What happens to an existing document of a stage that the level skips?

It exists uncommitted, such as a task written in a conversation before the run or one from an interrupted stage.

- **Options**:
  - A: It is replaced, so the document always says that the stage was skipped.
  - B: It is kept and the stage counts as made, not as skipped.
- **Choice**: B
- **Reason**: A loses work that is not committed anywhere, such as the task the run is meant to work on. The limitation is that an unfinished document of an interrupted stage is also kept, without a review. The report names it, so the user can delete it.

### Where does a resumed run get the description of an item whose task was skipped?

It is missing when the run was interrupted before a stage recorded it.

- **Options**:
  - A: From the user again.
  - B: From a file in the item's folder that is committed with the first skipped stage.
- **Choice**: A
- **Reason**: It is only missing in the short time until the next stage that runs is committed. B adds another document to every such item, which repeats what that stage records. The limitation is that such a run cannot be resumed from the documents alone.
