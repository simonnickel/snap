---
name: snap-generic-workflow-3-review
description: Review a change in the current project against the conventions and common development knowledge, such as the implementation of an item of the TODO list. Records its findings in the item's implementation.md, or reports them without an item, and changes nothing else. Use for requests to review a change, a branch or the implementation of an item of the TODO list.
argument-hint: [item-id] [start-commit]
---

## Change

The change is the commits since the start commit and the uncommitted changes. Without a start commit, the commits since the current branch diverged from the default branch.

## Phase 1: Gather context

- For an item, read its `task.md`, `plan.md` and `implementation.md`.
- Read the change and the code around it that is needed to understand it.

## Phase 2: Analyze

Review the change for:

- **Conventions**: a violation of a loaded convention.
- **Correctness**: wrong or incomplete behavior, a missed edge case, error handling or concurrency.
- **Maintainability**: code that is hard to follow, logic that is repeated or more complexity than the problem needs.
- **Tests**: behavior the change adds or fixes without a test, or a test that states the current behavior instead of the intended one.
- **Documentation**: documentation or a comment the change makes outdated.

Then:

- Leave out a finding that a recorded decision or an earlier rejected finding already covers, unless its reason does not hold. Then report it with why the reason does not hold.
- Check each finding against the source. Drop one that turns out to be intentional.

## Phase 3: Report

- For an item, record the findings in `## Findings` of its `implementation.md`, as described in `workflow-overview.md`, with each resolution open. Run as part of another step, record them in that step's round. Otherwise, start a new round.
- Without an item, report the findings in the same format.
- Or report that there is no finding.

## Constraints

- Changes nothing apart from `## Findings`.
