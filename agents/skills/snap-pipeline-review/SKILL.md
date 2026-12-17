---
name: snap-pipeline-review
description: Review the result of a stage of an item of the TODO list of the current project against the review conventions, the review criteria of the stage's document and, for the Implementation stage, the task and the plan, or review a change without an item. Records the findings in the stage's document, or reports them without an item, and changes nothing else. Use for requests to review a stage of an item of the TODO list, a change or a branch, or to check whether a stage is ready.
argument-hint: [item-id stage] [start-commit] [scope] [--brief]
---

## Change

The change is the commits since the start commit and the uncommitted changes. Without a start commit, the commits since the current branch diverged from the default branch.

## Phase 1: Gather context

- Read `snap/agents/workflow/recording-findings.md`.
- For an item:
  - Read `snap/agents/workflow/pipeline/pipeline-overview.md`, `snap/agents/workflow/recording-decisions.md` and the definition of the stage's document.
  - Read the document of the stage, including the findings of earlier reviews, and the documents of the earlier stages.
  - For the Task stage, look up whether each item the task waits for is in `done/`.
- For the Implementation stage, or without an item, read the change and the code around it that is needed to understand it.
- For the Handover stage, read the change, since the document summarizes it.
- For the Implementation stage:
  - Build and run the tests.
  - Do every check of the plan's `## Verification`.

## Phase 2: Analyze

- Limit this phase to the scope from the arguments, if one is given.
- Review as described in `snap/docs/conventions/review.md`:
  - For an item, the document of the stage as written content.
  - For the Implementation stage, or without an item, the change: its code and the written content it changes.
  - For the Handover stage, the uncommitted changes, such as the removed mentions of the item.
- For an item, go through the shared review criteria of `snap/agents/workflow/pipeline/pipeline-overview.md` and the review criteria of the document's definition, and collect a finding for each one that applies.
- For the Implementation stage, collect a finding for each check of the plan's `## Verification` that fails or was not done, and for each requirement of the task that the change does not meet.
- Record a problem that several criteria find only once.
- Leave out a finding that is already recorded, as described in `snap/agents/workflow/recording-findings.md`.

## Phase 3: Report

- For an item, record the findings as one new review in `## Findings` of the stage's document, as described in `snap/agents/workflow/recording-findings.md`, with each resolution open. Without a finding, record the review without findings.
- Without an item, report the findings in the same format, or report that there is no finding.
- With `--brief`, reply only with the `Found` summary of the review and the ids of all open findings, including those of earlier reviews.

## Constraints

- Changes nothing apart from `## Findings` of the stage's document and the output of a build or test run.
