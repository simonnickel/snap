---
name: snap-generic-workflow-3-review
description: Review a change in the current project against the conventions and common development knowledge, such as the implementation of an item of the TODO list. Records its findings in the item's implementation.md, or reports them without an item, and changes nothing else. Use for requests to review a change, a branch or the implementation of an item of the TODO list.
argument-hint: [item-id] [start-commit]
---

## Change

The change is the commits since the start commit and the uncommitted changes. Without a start commit, the commits since the current branch diverged from the default branch.

## Phase 1: Gather context

- For an item, read `refinement-loop.md` and its `task.md`, `plan.md` and `implementation.md`.
- Read the change and the code around it that is needed to understand it.

## Phase 2: Analyze

- Review the change as described in `review.md`: its code, and the written content it changes.
- Leave out a finding that is already recorded, as described in `refinement-loop.md`.

## Phase 3: Report

- For an item, record the findings in `## Findings` of its `implementation.md`, as described in `refinement-loop.md`, with each resolution open. Run as part of another step, record them in that step's iteration. Otherwise, start a new iteration.
- Without an item, report the findings in the same format.
- Or report that there is no finding.

## Constraints

- Changes nothing apart from `## Findings`.
