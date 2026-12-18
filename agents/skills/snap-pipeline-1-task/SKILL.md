---
name: snap-pipeline-1-task
description: Create or refine the 1-task.md of an item of the TODO list of the current project with the user, or on its own with --autonomous, as described in the Task stage of the pipeline. Turns an idea or a rough description into an item, or drops an idea. Use for requests to create, refine or define the task of an item of the TODO list.
argument-hint: <item-id | idea | task description> [--autonomous] [--brief]
---

## Phase 1: Gather context

- Read `snap/agents/workflow/pipeline/pipeline-overview.md`, `snap/agents/workflow/recording-decisions.md` and `snap/agents/workflow/pipeline/stage-documents/1-task.md`.
- Determine what the input names:
  - **An item**: read every file in its folder.
  - **An idea**: its bullet in `ideas.md`.
  - **A rough task description**: a new item.
- For an item, read the open findings in `## Findings` of its `1-task.md`.
- Research what the task touches: the code, the documentation, related items and the history of the repository.

## Phase 2: Analyze

- Draft the task as described in `snap/agents/workflow/pipeline/stage-documents/1-task.md`, using what the research found.
- For a new item without a given id, choose its id: a short slug, as described in `snap/docs/documentation.md`.
- Resolve the open findings as described in `snap/agents/workflow/resolving-findings.md`.
- For an idea, decide whether it is worth doing. Recommend dropping one that is resolved, obsolete or not worth its cost.

## Phase 3: Clarify

With `--autonomous`:

- Decide what the research cannot settle, such as the scope, a priority or a choice between outcomes, weighing the options against the conventions and principles.
- If dropping the idea is recommended, report the recommendation and end without changing anything.

Otherwise:

- Ask the user about what the research cannot settle, such as the scope, a priority or a choice between outcomes.
- If the user decides to drop the idea:
  - Remove its bullet from `ideas.md`.
  - Report that the idea was dropped and end.

## Phase 4: Write

- Write `docs/todo/<id>/1-task.md`. Keep the other files of the item.
- Record each decision, including those of the user, as described in `snap/agents/workflow/recording-decisions.md`.
- For an idea, remove its bullet from `ideas.md`.

## Phase 5: Report

- With `--brief`, reply `done`, or why the task could not be finished.
- Otherwise, present the task in full.

## Constraints

- Without `--autonomous`, runs in the main session, since it asks the user.
- Changes only the item's folder and `ideas.md`.
