# Handover: Optional Stages

## Summary

- Not every item needs the Plan stage. In an experiment, runs without it cost about a quarter less and passed every check. A change with design decisions had more problems without it, which can be chance. A level can now leave it out, which also shows what the stage is worth before it is removed for every run.
- `basic` has `"plan": "skip"` in place of the values of the stage. `standard` and `extended` are unchanged. Task, Execution and Handover always run, and a level that skips one of them makes `step-values.py` fail.
- For a skipped stage, `snap-pipeline-stage` starts no subagent. It writes the document of the stage with its title and the line ``Skipped by the level `<name>`.`` The run commits it, so the stage counts as done, also for a resumed run with another level. The numbers of the documents and the skills stay the same.
- `metrics.md` shows `skipped` in the column **Iterations**. `metrics.py` recognizes it by the document of the stage.
- The Execution stage works without a plan: it decides the approach and records it in `## Approach`, and verifies the goal and each requirement with checks of its own. It does the same for whatever a plan does not hold. The review of the stage does these checks.
- A document that already exists, such as a plan the user made, is kept and used. To run a skipped stage after all, its `"skip"` in the item's `step-values.json` is replaced with values, as described in [step-values.md](../../../../agents/workflow/pipeline/step-values.md).
- With `basic`, the approach is not reviewed before the change is made.
- Reversed behavior:
  - A run with `basic` planned the item and reviewed the plan at most once. It now skips the Plan stage.
  - Every committed level had values for every stage, as `step-values-test.py` checked. A level can now have `"skip"` for the Plan stage.
  - The Execution stage made the change that the plan describes. It now reaches the goal of the task, following the plan if there is one.
- The tests of both scripts pass, and headless trial runs confirmed the behavior of the skills, as [3-execution.md](3-execution.md) records. They did not try out the Execution stage with an unfinished plan that is kept, and are older than the last changes to the wording of `3-execution.md`, `step-values.md` and `snap-pipeline-review`.
- In the TODO list, the idea "Approach in a task" in [ideas.md](../../ideas.md) follows the new text of the Task stage, and [design-stage](../../design-stage/) notes that its stage can be added to the ones a level can leave out.

## Decisions to check

### Task

- **How does a run mark a stage that was left out?** Its document says that it was skipped.

### Plan

- **How does a level leave out a stage?** The entry of the stage is `"skip"`.
- **What happens when the user runs a skipped stage on its own?** It is skipped as in a run, and the user gives it values in `step-values.json` to run it.
- **What happens to a plan that already exists when the level skips the stage?** It stays, and the later stages use it.
- **How often does `basic` review the Execution stage, now that no plan is reviewed before it?** At most once, as before.

## Checks for the user

- **`docs/questions.md` of `snap-experiments`**, which is in another repository:
  - Do: after the merge, look at the question "Is the Plan stage worth its cost?".
  - Expect: its answer still says that `snap/docs/todo/optional-stages/` plans to leave out the stage in `basic`. The change does that and moves the folder to `snap/docs/todo/done/`, so the sentence needs an update there.
