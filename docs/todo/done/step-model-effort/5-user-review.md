# User Review: Model and Effort per Step

## Review 1

- **Source**: user
- **Found**: 1
- **Resolved**: A `--set` for a single stage leaves out the stage.

### 1.1 `--set` for a single stage asks for a stage the skill already knows

- **Kind**: conventions
- **Location**: the `argument-hint` of `snap-pipeline-stage` and of the skills of the four stages, `parse_set` in `agents/skills/snap-pipeline-stage/scripts/step-values.py` and `### For one stage` of `agents/workflow/pipeline/step-values.md`
- **Problem**: The hint asks for `<stage>.<work|reviews>.<model|effort>=<value>`, although each of these skills works on one stage and the script rejects every other one. `/snap-pipeline-2-plan error-handling --set execution.work.model=sonnet` stops with an error. `api-design.md` asks to rule out wrong usage by design instead of at runtime.
- **Suggestion**: Leave out the stage where the skill knows it, such as `--set reviews.model=sonnet`, and keep it for `snap-pipeline`, whose values can be for any stage.
- **Resolution**: Fixed as suggested, see the decision "Does a `--set` name the stage?".

## Decisions

### Does a `--set` name the stage?

- **Source**: user
- **Overrides**: the form of `--set` in [2-plan.md](2-plan.md), which names the stage in every call, and the decision "Is a `--set` of another stage than the given ones an error in a run?" in [3-execution.md](3-execution.md).
- **Options**:
  - Yes, in every call, and a value of another stage is an error for a single stage.
  - Only for a run, which takes values of several stages.
- **Choice**: Only for a run.
- **Reason**: A single stage already knows which stage it is, so naming it again adds nothing and allows a value of another stage. A run keeps the values for the whole item, and a resumed one can repeat those it was started with, also of a stage that is already finished.
