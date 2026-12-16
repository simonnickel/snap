---
name: snap-pipeline-3-implement
description: Implement the plan of an item of the TODO list of the current project and write its 3-implementation.md, as described in the Implementation stage of the pipeline. Also resolves the findings of a review. Use for requests to implement a planned item of the TODO list.
argument-hint: <item-id> [start-commit] [--brief]
---

## Change

The change is the commits since the start commit and the uncommitted changes. Without a start commit, the commits since the current branch diverged from the default branch.

## Phase 1: Gather context

- Read `snap/agents/workflow/pipeline/pipeline-overview.md`, `snap/agents/workflow/recording-decisions.md` and `snap/agents/workflow/pipeline/stage-documents/3-implementation.md`.
- Read the item's `1-task.md`, `2-plan.md` and the code the steps touch.
- When resolving findings, read `3-implementation.md`, the change and the open findings in `## Findings` of `3-implementation.md`.

## Phase 2: Implement

When implementing the plan:

- Reproduce a bug with a failing test before fixing it. If it cannot be reproduced, record a decision why.
- Follow the steps of the plan in order. Record a step that is changed, added or left out as a decision.
- Build and test after each step that affects the build. Fix each failure and note its cause.
- Update the documentation the change affects.
- Do every check of the plan's `## Verification`.
- Split the change into commits, as described in `snap/docs/conventions/git.md`.

## Phase 3: Resolve findings

When resolving findings, decide for each finding how to resolve it:

- **Fix**: change the code and amend the commit it belongs to, as described in `snap/docs/conventions/git.md`. For a deviation that only lacks a decision, keep the code and record the decision.
- **Reject**: record why the finding does not hold or is not worth the change as its resolution, so a later review leaves it out. Record an accepted limitation as a decision.

Then build and test again.

## Phase 4: Document

- Write `3-implementation.md` as described in `snap/agents/workflow/pipeline/stage-documents/3-implementation.md`.
- Record the resolution of each finding and what resolving the findings changed in `## Findings`, as described in `snap/agents/workflow/recording-findings.md`.

## Phase 5: Report

- With `--brief`, reply `done`, or why the change could not be finished.
- Otherwise, report the commits, the decisions and how each finding was resolved.

## Constraints

- Does not commit `3-implementation.md`.
- Does not push.
