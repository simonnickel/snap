---
name: snap-generic-workflow-check
description: Check the document of a stage of an item of the TODO list of the current project against the blockers of the workflow, and the change for the Implementation stage, including a review of it. Records the findings in the stage's document and changes nothing else. Use for requests to check whether a stage of an item of the TODO list is ready.
argument-hint: <item-id> <stage> [start-commit]
---

## Change

The change is the commits since the start commit and the uncommitted changes. Without a start commit, the commits since the current branch diverged from the default branch.

## Phase 1: Gather context

- Read `workflow-overview.md` and the stage file of the stage.
- Read `refinement-loop.md`.
- Read the document of the stage, including the findings of earlier iterations, and the documents of the earlier stages.
- For the Task stage, look up whether each item the task waits for is in `done/`.
- For the Implementation stage:
  - Read the change.
  - Build and run the tests.
  - Do every check of the plan's `## Verification` that needs no app run.
  - Review the change as described in `snap-generic-workflow-3-review`.

## Phase 2: Analyze

- Go through the shared blockers of `workflow-overview.md` and the blockers of the stage file.
- For each blocker that applies, collect the findings: where it applies, why and how to resolve it.
- Leave out a finding that is already recorded, as described in `refinement-loop.md`.

## Phase 3: Report

- Record the findings of the blockers and, for the Implementation stage, of the review as one new iteration in `## Findings` of the stage's document, as described in `refinement-loop.md`, with each resolution open.
- Without a finding, record the iteration without findings.

## Constraints

- Changes nothing apart from `## Findings` of the stage's document and the output of a build or test run.
