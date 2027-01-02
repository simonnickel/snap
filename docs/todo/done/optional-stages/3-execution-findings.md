# Execution Findings: Optional Stages

## Review 1

- **Found**: 2
- **Resolved**: The hints of the three skills name the idea or the description. A test covers a step of an unknown stage in the summary.

### 1.1 The skills of the single stages do not name the description as an argument

- **Kind**: conventions
- **Location**: frontmatter `argument-hint` of `agents/skills/snap-pipeline-2-plan/SKILL.md`, `agents/skills/snap-pipeline-3-execution/SKILL.md` and `agents/skills/snap-pipeline-4-handover/SKILL.md`
- **Problem**: `step-values.md` says that a stage run on its own needs the idea or the description again when no document states what to do, and `snap-pipeline-stage` ends the stage without one when it cannot ask. The three skills that run a single stage pass their arguments on, but their `argument-hint` offers only the id of the item, the start commit and `--autonomous`. `docs/suite/skills.md` asks for a skill to name the arguments it takes. The hint of `snap-pipeline` was extended for the same case. In a trial, `snap-pipeline-2-plan` with only the id ended and told the user to run it again with a description, which its hint does not show as possible.
- **Suggestion**: Add `[idea | task description]` after the id in the three hints, as in the hint of `snap-pipeline-stage`.
- **Doubt**: It is only needed when the Task stage was skipped and no stage has recorded the goal yet. An interactive session asks for the description, and the arguments are passed on whatever the hint says.
- **Resolution**: Fixed as suggested.

### 1.2 No test covers a step of an unknown stage in the summary

- **Kind**: untested part
- **Location**: `agents/skills/snap-pipeline/scripts/metrics.py`, `render`, the condition `stage in DOCUMENTS and is_skipped(folder, stage)`
- **Problem**: With `stage in DOCUMENTS and` removed, every test of `metrics-test.py` still passes. The condition keeps `is_skipped` from failing with a `KeyError` for a step line that names a stage outside of `DOCUMENTS`, which `TAG` accepts and `stage_index` sorts to the end. Without it, such a step line, for example with a misspelled stage, ends the script without a `metrics.md`.
- **Suggestion**: Add a test with a step of an unknown stage that expects its row in the summary. Alternatively, let `is_skipped` return `False` for a stage without a document, and cover that.
- **Doubt**: The condition is correct, and a step line with an unknown stage is rare, since the skill lists the names to use.
- **Resolution**: Fixed with the test, which fails without the condition.

## Review 2

- **Scope**: the changes made for review 1 and how they fit the rest of the change
- **Found**: 1
- **Resolved**: The verification names the added test and when it fails.

### 2.1 The verification leaves out that the added test passes with the earlier script

- **Kind**: outdated
- **Location**: `3-execution.md`, `## Verification`, the row "The new tests fail without the change to the scripts"
- **Problem**: The row describes each new test and names `test_stage_is_not_skipped_by_mistake` as the one that also passes with the earlier script. `test_step_of_an_unknown_stage`, added for 1.2, is missing. It passes with the earlier `metrics.py` too and only fails when the condition `stage in DOCUMENTS` is removed from the changed one. The count of 20 tests in the row above was updated, so the row reads as if it covered all new tests.
- **Suggestion**: Add to the row that `test_step_of_an_unknown_stage` also passes with the earlier script and fails without the condition.
- **Resolution**: Fixed as suggested.
