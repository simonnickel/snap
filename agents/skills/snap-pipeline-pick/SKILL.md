---
name: snap-pipeline-pick
description: Pick an item or idea of the TODO list of the current project to work on next, and recommend one. Takes optional criteria, such as a scope or a size. Use for requests to pick the next item of the TODO list.
argument-hint: [criteria]
---

## Phase 1: Gather context

- Take the criteria from the arguments, such as a scope or a size.
- Read `priorities.md`, if present, `ideas.md` and every item in `docs/todo/`, as described in `snap/docs/documentation.md`. Skip the items in `done/`.
- An item with a local or remote branch, named as described in `snap-pipeline-branch`, is in progress.
- An idea is in progress when such a branch removes its bullet from `ideas.md`.

## Phase 2: Analyze

- With criteria, keep only the items and ideas that match them.
- Skip an item that waits for an item that is not in `done/`.
- For each item, find the open items that wait for it.
- Recommend one, preferring:
  1. An item or idea that is not in progress.
  2. An item or idea that serves a priority in `priorities.md`, an earlier priority first.
  3. An item that others wait for.

## Phase 3: Present

- List the items and ideas that can be picked, each with a short summary.
  - Mark an item in progress with its branches.
  - Name the items that wait for it.
- State the recommendation and why.
- Ask the user to confirm it or choose another.
- If nothing can be picked, say why.

## Constraints

- Changes nothing.
