# Task: Pipeline Levels

## Goal

- The user chooses a level when starting a pipeline run, which sets how much effort the run puts into the item.
- Each level has one configuration with everything it sets.

## Motivation

- Items differ in how much effort they need. A small fix needs fewer reviews than a change with design decisions.
- Right now, adjusting a run to its item is limited and laborious. The number of review iterations is the same for every run, and models and efforts have to be set one by one with `--set`.
- With a level, a single choice sets all of them.

## Requirements

- The file of a level contains:
  - when to choose the level, which the run shows when it asks
  - the number of review iterations of each stage, which `snap-pipeline-stage` sets now
  - the model and the effort of each stage, for its work and its reviews
- There are three levels to start with. Their names and values can change later:
  - **`basic`**: for an item whose approach is clear. It is like `standard`, with fewer review iterations.
  - **`standard`**: for most items. It is the pipeline as it is now, with a cheaper model for the Handover.
  - **`extended`**: for an item where quality matters more than cost. It is like `standard`, with a higher effort for Plan and Execution.
- The level is a parameter of `snap-pipeline`, such as `--level basic`. Without it, the run asks for the level at the start, as it does for the mode. A run that cannot ask, such as a headless one, uses `standard`.
- The level is kept with the item, so a resumed run and a stage run on its own use it. A stage of an item without a level uses `standard`.
- A `--set` for a run or a stage wins over the level.
- Every level has all stages. Leaving out the Plan stage is the idea "Run without a plan" in [ideas.md](../../ideas.md).
- `metrics.md` records the name of the level and the overrides of the run, so runs with the same configuration can be compared. The configuration of the level itself can be looked up with the pipeline commit that `metrics.md` already records.

## References

- [pipeline-overview.md](../../../../agents/workflow/pipeline/pipeline-overview.md) describes the stages.
- [step-values.md](../../../../agents/workflow/pipeline/step-values.md) describes how the model and the effort are configured now.
- [snap-pipeline-stage](../../../../agents/skills/snap-pipeline-stage/SKILL.md) sets the limit of review iterations of each stage now.
- `docs/questions.md` in `snap-experiments` holds what the experiments show about the stages, reviews, models and efforts.

## Decisions

### Who decides how much effort an item gets?

- **Source**: user
- **Options**:
  - A: The pipeline judges the size of the item.
  - B: The user chooses a level.
- **Choice**: B
- **Reason**: The size of a change is a poor sign of what it needs, since a small one can still have a design flaw.

### Where are the levels configured?

- **Source**: user
- **Options**:
  - A: One file for all levels.
  - B: One file per level. Together, they replace `step-values.json`.
  - C: A file with defaults, and one with what differs per level.
- **Choice**: B
- **Reason**: A file shows everything its level does, and a level is added without touching the others. Comparing levels takes several files, which is fine for a few short ones.
