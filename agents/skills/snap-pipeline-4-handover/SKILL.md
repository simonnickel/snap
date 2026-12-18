---
name: snap-pipeline-4-handover
description: Hand over the finished change of an item of the TODO list of the current project to the user, as described in the Handover stage of the pipeline. Writes 4-handover.md and moves the item to done/. Use for requests to hand over or finish an item of the TODO list.
argument-hint: <item-id> [start-commit] [--brief]
---

## Change

The change is the commits since the start commit and the uncommitted changes. Without a start commit, the commits since the current branch diverged from the default branch.

## Phase 1: Gather context

- Read `snap/agents/workflow/pipeline/pipeline-overview.md` and `snap/agents/workflow/pipeline/stage-documents/4-handover.md`.
- Read every document of the item and the change.
- If `4-handover.md` exists, read the open findings in its `## Findings`.

## Phase 2: Write

- Write `4-handover.md` as described in `snap/agents/workflow/pipeline/stage-documents/4-handover.md`.
- When making the handover:
  - Remove the mentions of the item, such as `TODO-<id>` comments and the lines of other items that wait for it.
  - Move the item's folder to `done/` and fix the relative links it contains.
- Resolve the open findings as described in `snap/agents/workflow/resolving-findings.md`, only those of `4-handover.md` itself.

## Phase 3: Report

- With `--brief`, reply `done`, or why the handover could not be finished.
- Otherwise, present `4-handover.md`.

## Constraints

- Does not commit.
- Does not merge, push or clean up the branch.
