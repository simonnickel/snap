---
name: snap-pipeline-1-task
description: Create or refine the task of an item of the TODO list of the current project, as defined in the Task stage of the pipeline. Turns an idea or a rough description into an item, or drops an idea. Use for requests to create, refine or define the task of an item of the TODO list.
argument-hint: <item-id | idea | task description> [--brief]
---

## Phase 1: Work

- Work on the Task stage as described in `snap/agents/workflow/pipeline/stages/1-task.md`.

## Phase 2: Report

- With `--brief`, reply `done`, or why the task could not be finished.
- Otherwise, present the task in full.
