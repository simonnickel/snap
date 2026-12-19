# Task Migration

## Goal

- Every item of a TODO list in the suite describes its task as `agents/workflow/pipeline/stages/1-task.md` defines it.

## Requirements

- Covers `snap/` and every package.
- The `todo.md` of each item is renamed to `1-task.md`, and its sections are aligned with `stages/1-task.md`.
  - A "Waits for" line moves to `## References`.
  - A section `stages/1-task.md` does not list is kept.
- The title of each `1-task.md` follows `## Documents` of `agents/workflow/pipeline/pipeline-overview.md`, with the stage and the title of the item.
- What an item says stays the same.

## References

- [stages/1-task.md](../../../agents/workflow/pipeline/stages/1-task.md)
