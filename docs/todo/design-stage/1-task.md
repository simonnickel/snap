# Task: Design Stage

## Goal

- The pipeline has a Design stage between Task and Plan. It decides how the solution works, before the Plan stage decides how to build it.

## Motivation

- In the runs of `step-model-effort` and `pipeline-levels`, the user review replaced whole mechanisms, which had already been planned, built and reviewed.
- The plan is no good place to judge a design. In both runs, its approach took about 250 of 2,400 words.
- No stage compares different approaches or shows how complex they are.

## Requirements

- The stage works like every other one: the mode of the run decides who approves it, and it has a skill, a findings file, its values in each level and its part in `metrics.md`.
- Its document compares the different ways to reach the goal, with how complex each one is and what makes it complex. It states the chosen one and the reason.
- The Plan stage works from the design and no longer decides the approach, so nothing is decided twice.
- The numbers of the documents and the skills follow the new order. The documents of finished items stay unchanged.
- A design made from the original task of `pipeline-levels`, at commit `434be90`, shows that the overrides make the solution complex.

## References

- A level can leave out a stage, as described in [step-values.md](../../../agents/workflow/pipeline/step-values.md). So far, this works only for the Plan stage, and the Design stage can be added to those it works for.
- [definition-draft.md](definition-draft.md) is a draft of the stage's definition, agreed with the user but not tried yet.
- [stages/2-plan.md](../../../agents/workflow/pipeline/stages/2-plan.md) is the definition to adjust.
- The user reviews of [step-model-effort](../done/step-model-effort/5-user-review.md) and [pipeline-levels](../done/pipeline-levels/5-user-review.md) show what was replaced.
- The scripts of `snap-experiments` that evaluate runs name the stages. They need a change of their own afterward, and still have to read the recorded runs.

## Decisions

### Does the Design stage replace the Plan stage?

- **Source**: user
- **Options**:
  - A: Yes, in one change.
  - B: No, it is added.
- **Choice**: B
- **Reason**: With A, nobody could tell whether a difference comes from the design or from the missing plan.

### Where does the design belong?

- **Source**: user
- **Options**:
  - A: In the document of the Task stage, which the user often reviews before a run.
  - B: In a stage of its own.
- **Choice**: B
- **Reason**: The task defines what to do, not how. The user can still review both before an autonomous run, by running the two stages on their own first.

### Can an option leave out a requirement?

- **Source**: user
- **Options**:
  - A: Yes, when it is simpler and names the requirement.
  - B: No.
- **Choice**: B
- **Reason**: The options stay comparable, and no requirement becomes optional without the user. An option names what makes it complex, so the user can still question a requirement.
