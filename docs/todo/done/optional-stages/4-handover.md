# Handover: Optional Stages

## Summary

Not every item needs every stage, and experiments can only show what a stage is worth when a run can leave it out. A level, or the `step-values.json` of a single item, can now set any stage to `"skip"`, also several or all of them, as described in [step-values.md](../../../../agents/workflow/pipeline/step-values.md#skipping-a-stage). The existing levels keep all stages, and the definitions of the stages are unchanged.

What changes in behavior: until now, every run made and reviewed every stage. Now a stage that the level skips is neither made nor reviewed, and its document only says that it was skipped.

- `step-values.py` prints only `` Skipped by the level `<name>`. `` for a skipped stage. A missing stage or another value still fails, so a typo does not skip a stage.
- `snap-pipeline-stage` then writes the document with its title and that line, without a subagent, a review or an approval. A document that already exists is kept. The run commits the document like any other, so a resumed run treats the stage as done.
- `pipeline-overview.md` has one rule for every stage, in `### Skipped stages`: the other stages work from the documents that exist, and a stage decides and records what it needs from a skipped one.
- `snap-pipeline-review` uses the documents of the earlier stages to check a result, without reviewing them again.
- A stage that is not skipped starts only when a document, an idea or a description states what to do. An interactive session asks for a description otherwise, and one that cannot ask ends. The id of an item and a description can be given together, also to the skills of the Plan, Execution and Handover stages.
- `metrics.py` marks a skipped stage in the `## Summary` of `metrics.md`, such as `Plan (skipped)`, by the line in its document.
- The report of a run names the skipped stages.

Limits to know:

- Nobody makes the outputs of a skipped stage apart from its document. With the Handover skipped, the item stays outside of `done/`. With the Execution skipped, no stage makes the change.
- The scripts of `snap-experiments` are unchanged. `evaluate.py` leaves a skipped stage out of the stages of a run.

The tests of both scripts pass. Trial runs, headless and autonomous, covered several and all stages skipped, a resume with another level, a resume without a description and a skipped stage made after all, as listed in [3-execution.md](3-execution.md).

## Decisions to check

### Task

- **How does a run mark a stage that was left out?** Its document says that it was skipped.
- **Which stages can a level leave out?** Every stage.
- **Does an existing level leave out a stage?** No, until experiments show which stage is not worth its cost.

### Plan

- **How does a level leave out a stage?** The stage is set to `"skip"`.
- **Who makes the other outputs of a skipped stage?** Nobody.
- **What happens to an existing document of a stage that the level skips?** It is kept and the stage counts as made, not as skipped.
- **Where does a resumed run get the description of an item whose task was skipped?** From the user again.

## Checks for the user

- **The question for a missing description**, which no trial covers, since all of them were headless.
  - Do: in a temporary clone that uses the instructions of this branch, set up as described for the trial runs in [2-plan.md](2-plan.md), write a new item folder whose `1-task.md` holds only a title and the line `` Skipped by the level `basic`. ``. Run `snap-pipeline-2-plan` with only the id of the item in an interactive session.
  - Expect: it asks for a description before it starts a subagent, and `2-plan.md` of the item builds on the answer. The run can be stopped once the document is written.
