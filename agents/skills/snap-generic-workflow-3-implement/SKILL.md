---
name: snap-generic-workflow-3-implement
description: Implement the plan of an item of the TODO list of the current project and write its 3-implementation.md, as described in the Implementation stage of the workflow. Also resolves the findings of a review. Use for requests to implement a planned item of the TODO list.
argument-hint: <item-id> [start-commit]
---

## Change

The change is the commits since the start commit and the uncommitted changes. Without a start commit, the commits since the current branch diverged from the default branch.

## Phase 1: Gather context

- Read `workflow-overview.md`, `decisions.md` and `documents/3-implementation.md`.
- Read the item's `1-task.md`, `2-plan.md` and the code the steps touch.
- When resolving findings, read `3-implementation.md`, the change and the open findings in `## Findings` of `3-implementation.md`.

## Phase 2: Implement

When implementing the plan:

- Reproduce a bug with a failing test before fixing it. If it cannot be reproduced, record a decision why.
- Follow the steps of the plan in order. Record a step that is changed, added or left out as a decision.
- Build and test after each step that affects the build. Fix each failure and note its cause.
- Update the documentation the change affects.
- Do every check of the plan's `## Verification`.
- Split the change into commits, as described in `git.md`.

## Phase 3: Resolve findings

When resolving findings, decide for each finding how to resolve it:

- **Fix**: change the code and amend the commit it belongs to, as described in `git.md`.
- **Record**: keep the code and record the limitation or deviation as a decision.
- **Reject**: record the reason the finding does not hold as its resolution, so a later review leaves it out.
- **Stop**: for a finding that changes the task, leave it open with the reason, and report the question.

Then build and test again.

## Phase 4: Document

- Write `3-implementation.md` as described in `documents/3-implementation.md`.
- Record the agent of this step, the resolution of each finding and what resolving the findings changed in `## Findings`, as described in `refinement-loop.md`.

## Phase 5: Report

- Report the commits, the decisions and how each finding was resolved.
- Or report a question that changes the task, such as its goal or requirements, instead of answering it.

## Constraints

- Does not commit `3-implementation.md`.
- Does not push.
