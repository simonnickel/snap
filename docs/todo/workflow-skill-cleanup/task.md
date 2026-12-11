# Workflow Skill Cleanup

## Goal

- The existing skills no longer define parts of the workflow themselves.

## Motivation

- Skills such as `snap-generic-pick-todo` define where plans are recorded or in which order items are picked, which the workflow and its skills now cover.

## Requirements

- Each of `snap-generic-pick-todo`, `snap-generic-create-plan`, `snap-generic-analyze-todos` and `snap-generic-check-docs` is either removed in favor of a workflow skill, or references `docs/workflow/` instead of defining parts of the workflow.

## References

- Waits for [agent-workflow](../agent-workflow/).
- [workflow-overview.md](../../workflow/workflow-overview.md)
