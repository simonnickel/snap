# Execution: Optional Stages

## Verification

### Scripts

- Passed: `step-values-test.py` (10 tests) and `metrics-test.py` (18 tests). Without the part of `metrics.py` that shows a stage as skipped, `test_skipped_stage` fails.
- Passed: `step-values.py` prints ``Skipped by the level `basic`.`` for the Plan stage with `basic`. For every other stage and level, its output is the same as that of the script and the levels at the start commit.

### Trial runs

Headless sessions in temporary clones of the branch, with a made-up item `setup-note` that adds one bullet to `docs/suite/skills.md`.

They ran before the last changes to the wording of `3-execution.md`, `step-values.md` and `snap-pipeline-review`, and were not repeated. For a skipped plan, these changes ask for the same approach and checks. An unfinished plan that is kept was not tried out in the Execution stage.

1. **Run with `--level basic --autonomous`** — Passed. It reached the handover for 1.97 USD:
   - `2-plan.md` has only its title and the line, and is committed. `metrics.md` lists no step for the Plan stage, and there is no `2-plan-findings.md`.
   - `3-execution.md` has an `## Approach`, and a check with its result for the goal and each requirement.
   - `metrics.md` shows `skipped` for the Plan stage.
   - The documents have the numbers 1 to 4, and `step-values.json` in `done/` has `"plan": "skip"`.
2. **Resume with `--level standard`** — Passed. In a fresh clone at the commit of the skipped plan, the run started with the make step of Execution and left `2-plan.md` unchanged. Stopped after that, `metrics.py` showed `skipped` for the Plan stage, while `step-values.json` had the values of `standard`.
3. **Existing plan** — Passed. `snap-pipeline-2-plan` left the uncommitted plan unchanged, started no subagent and reported that the level skipped the stage and the plan was kept.
4. **Running a skipped stage after all** — Passed. With values in the item's file, `snap-pipeline-2-plan` replaced the document of the skipped stage with a plan and reviewed it.

### Reading

- Passed: each match of `git grep -niw plan -- agents README.md docs/documentation.md docs/suite` holds for an item without a plan, or is about the Plan stage, a level's values for it or the separate skill `snap-create-plan`.

No check is left to the user.

## Metrics

- **Build and test failures**: 1 failed test run. Two cases of the new test for a skipped stage failed, since each call of `metrics.py` keeps the end of the run that an earlier case recorded in `metrics.md`. The test now removes the file before each case.
