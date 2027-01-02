---
name: snap-pipeline-review
description: Review the result of a stage of an item of the TODO list of the current project against the review conventions, the review criteria of the stage's definition and, for the Execution stage, the task and the plan, or review a change without an item. Records the findings in the findings file of the stage, or reports them without an item, and changes nothing else. Use for requests to review a stage of an item of the TODO list, a change or a branch, or to check whether a stage is ready.
argument-hint: [item-id stage] [start-commit] [scope] [--brief]
---

## Change

The change is defined in `snap/agents/workflow/pipeline/pipeline-overview.md`.

## Phase 1: Gather context

- Read `snap/agents/workflow/recording-findings.md`.
- For an item:
  - Read `snap/agents/workflow/pipeline/pipeline-overview.md`, `snap/agents/workflow/recording-decisions.md` and the stage's definition in `snap/agents/workflow/pipeline/stages/`.
  - Read the stage's output, as its definition describes, including the findings of earlier reviews in its document, and the documents of the earlier stages.
  - For the Task stage, look up whether each item the task waits for is in `done/`.
- For the Execution stage, or without an item:
  - Read the change and the code around it that is needed to understand it.
  - Build and run the tests.
- For the Execution stage, do every check of the plan's `## Verification`.

## Phase 2: Analyze

- Limit this phase to the scope from the arguments, if one is given.
- Use the documents of the earlier stages only to check the result. Do not review them again, also where the change contains them.
- Review as described in `snap/docs/conventions/review.md`:
  - For an item, the document of the stage as written content.
  - For the Execution stage, or without an item, the change: its code and the written content it changes.
  - For the Handover stage, the uncommitted changes, such as the removed mentions of the item.
- Go through each criterion of these lists and collect a finding for each problem it applies to:
  - The criteria of `snap/docs/conventions/review.md` for the kind of subject, code or written content.
  - For an item, the shared review criteria of `snap/agents/workflow/pipeline/pipeline-overview.md` and the review criteria of the stage's definition.
- Without an item, if the change contains the documents of one, check that it meets each requirement of the task.
- Confirm a suspected problem in code by running it, where possible without changing the project.
- Record a problem that several criteria find only once.
- Leave out a finding that is already recorded, as described in `snap/agents/workflow/recording-findings.md`.

## Phase 3: Report

- For an item, record the findings as one new review in the findings file of the stage, described in `## Documents` of `snap/agents/workflow/pipeline/pipeline-overview.md`, as `snap/agents/workflow/recording-findings.md` describes, with each resolution open. Without a finding, record the review without findings.
- Without an item, report the findings in the same format, or report that there is no finding.
- With `--brief`, reply only with the `Found` summary of the review and the ids of all open findings, including those of earlier reviews.

## Constraints

- Changes nothing apart from the findings file of the stage and the output of a build or test run.
