# Pipeline Skill Cleanup

## Goal

- The existing skills no longer define parts of the pipeline themselves.

## Motivation

- Skills such as `snap-pick-todo` define where plans are recorded or in which order items are picked, which the pipeline and its skills now cover.

## Requirements

- Each of `snap-pick-todo`, `snap-create-plan`, `snap-analyze-todos` and `snap-check-docs` is either removed in favor of a pipeline skill, or references `agents/workflow/` instead of defining parts of the pipeline.

## References

- [pipeline-overview.md](../../../agents/workflow/pipeline/pipeline-overview.md)
