# Execution: Optional Stages

## Verification

Checks without a run:

| Check | Result |
|---|---|
| `step-values-test.py` and `metrics-test.py` pass | Passed, 10 and 20 tests |
| The new tests fail without the change to the scripts | Passed. `test_skipped_stage` of each file fails with the earlier script. `test_document_that_mentions_a_skipped_stage` fails when the line is searched anywhere in the document. `test_stage_is_not_skipped_by_mistake` also passes with the earlier script, since it keeps a mistake from skipping a stage. So does `test_step_of_an_unknown_stage`, which fails when the condition `stage in DOCUMENTS` is removed from the changed script. |
| `step-values-test.py` with a temporary level | Passed with every stage skipped. Failed, as expected, with a missing stage and with another string. The level is removed. |
| The levels and the definitions of the stages are unchanged since the start commit | Passed |
| The rule names no single stage, and every definition and skill can be followed with each stage skipped in turn | Passed, by reading them. With Execution skipped, the Handover hands over a run without a change, since no other stage makes it. |
| `benchmark-test.py` of `snap-experiments` with the changed `metrics.py` | Passed, 6 tests |
| `table()` of its `evaluate.py` reads a summary with skipped stages | Passed, with an entry only for the stage that ran |

Trial runs, each in a clone of only this branch without a remote, with Sonnet for the main session and the subagents:

| Trial | Result |
|---|---|
| 1: Task, Plan and Handover skipped, from a description | Passed. The three documents hold only the title and the line. `3-execution.md` records the goal, the approach and the checks, and the change is made with tests. The review has no finding about a missing task or plan. `metrics.md` and the report name the skipped stages. |
| 2: Resumed with a level that keeps all stages | Passed. Only the Handover ran. Task and Plan are unchanged and still shown as skipped. The review did not record the typo put into `3-execution.md`. `4-handover.md` summarizes the change. |
| 3: All stages skipped, with an existing uncommitted task | Passed. No subagent ran, the task is committed unchanged and reported as kept, and the other three stages have their documents. |
| 4: Resumed without a description | Passed. The run and `snap-pipeline-2-plan` both ended without a change and named the missing description. With a description, the Plan stage started, got it and recorded the goal. The run was stopped there. |
| Beyond the plan: a skipped stage made after all, since `step-values.md` describes it | Passed. After its value in the `step-values.json` of trial 3 was changed, `snap-pipeline-2-plan` replaced the document of the skipped Plan stage with a plan and reviewed it. |

No check is left to the user.

## Metrics

- **Build and test failures**: 1 failed test run. A new test of `metrics-test.py` expected the Task stage in a second call of `metrics.py` on the same folder, whose recorded end leaves out the step of that stage. The test now checks only the stage it is about.
