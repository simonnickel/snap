---
name: snap-generic-workflow-review
description: Review the result of a stage of an item of the TODO list of the current project against the review conventions and the stage's blockers, or review a change without an item. Records the findings in the stage's document, or reports them without an item, and changes nothing else. Use for requests to review a stage of an item of the TODO list, a change or a branch, or to check whether a stage is ready.
argument-hint: [item-id stage] [start-commit]
---

## Change

The change is the commits since the start commit and the uncommitted changes. Without a start commit, the commits since the current branch diverged from the default branch.

## Phase 1: Gather context

- Read `refinement-loop.md`.
- For an item:
  - Read `workflow-overview.md` and the stage file of the stage.
  - Read the document of the stage, including the findings of earlier iterations, and the documents of the earlier stages.
  - For the Task stage, look up whether each item the task waits for is in `done/`.
- For the Implementation stage, or without an item, read the change and the code around it that is needed to understand it.
- For the Implementation stage:
  - Build and run the tests.
  - Do every check of the plan's `## Verification` that needs no app run.

## Phase 2: Analyze

- Review as described in `review.md`:
  - For an item, the document of the stage as written content.
  - For the Implementation stage, or without an item, the change: its code and the written content it changes.
- For an item, go through the shared blockers of `workflow-overview.md` and the blockers of the stage file, and collect a finding for each one that applies.
- Record a problem that several criteria find only once.
- Leave out a finding that is already recorded, as described in `refinement-loop.md`.

## Phase 3: Report

- For an item, record the findings as one new iteration in `## Findings` of the stage's document, as described in `refinement-loop.md`, with each resolution open. Without a finding, record the iteration without findings.
- Without an item, report the findings in the same format, or report that there is no finding.

## Constraints

- Changes nothing apart from `## Findings` of the stage's document and the output of a build or test run.
