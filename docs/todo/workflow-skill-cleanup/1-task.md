# Workflow Skill Cleanup

## Goal

- The existing skills no longer define parts of the workflow themselves.

## Motivation

- Skills such as `snap-pick-todo` define where plans are recorded or in which order items are picked, which the workflow and its skills now cover.

## Requirements

- Each of `snap-pick-todo`, `snap-create-plan`, `snap-analyze-todos` and `snap-check-docs` is either removed in favor of a workflow skill, or references `agents/workflow/` instead of defining parts of the workflow.

## References

- [workflow-overview.md](../../../agents/workflow/workflow-overview.md)
