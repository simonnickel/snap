# Task Migration

## Goal

- Every item of a TODO list in the suite describes its task as `agents/workflow/pipeline/stage-documents/1-task.md` defines it.

## Requirements

- Covers `snap/` and every package.
- The `todo.md` of each item is renamed to `1-task.md`, and its sections are aligned with `stage-documents/1-task.md`.
  - A "Waits for" line moves to `## References`.
  - A section `stage-documents/1-task.md` does not list is kept.
- What an item says stays the same.

## References

- [stage-documents/1-task.md](../../../agents/workflow/pipeline/stage-documents/1-task.md)
