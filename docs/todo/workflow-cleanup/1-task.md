# Workflow Cleanup

## Goal

- The workflow defines what happens to the branch and the worktree of an item after its handover.

## Motivation

- The workflow ends with moving the item to `done/`. The branch and the worktree of the item stay behind.
- Cleaning up is a task of its own, separate from setting up where an item is worked on.

## Requirements

- Defines how the branch reaches the branch it started from, preferring a merge commit, so the change shows as one set of commits that belong together.
- Covers removing the worktree, deleting the branch and pushing.
- Decides whether the cleanup is a stage of the workflow or a step after it.

## References

- [pipeline-draft.md](../agent-workflow/pipeline-draft.md) — Ends with `cleanup git`.
- Waits for [agent-workflow](../agent-workflow/).
