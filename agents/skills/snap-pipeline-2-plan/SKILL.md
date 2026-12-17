---
name: snap-pipeline-2-plan
description: Write the 2-plan.md of an item of the TODO list of the current project, as described in the Plan stage of the pipeline. Answers the questions the steps depend on itself and records the decisions. Use for requests to plan an item of the TODO list.
argument-hint: <item-id> [--brief]
---

## Phase 1: Gather context

- Read `snap/agents/workflow/pipeline/pipeline-overview.md`, `snap/agents/workflow/recording-decisions.md` and `snap/agents/workflow/pipeline/stage-documents/2-plan.md`.
- Read the item's `1-task.md` and every file and item it references.
- Read the code and documentation the task touches.
- When resolving findings, read the existing `2-plan.md` and the open findings in its `## Findings`.

## Phase 2: Analyze

- Find the questions the steps depend on, such as the scope of a step or a choice between valid approaches.
- Answer each one, weighing the options against the conventions and principles.
- Verify the assumptions the plan relies on where possible, such as how a tool or an API behaves.
- Record each decision as described in `snap/agents/workflow/recording-decisions.md`.
- When resolving findings, resolve each open finding as described in `snap/agents/workflow/resolving-findings.md`.

## Phase 3: Write

- Write `2-plan.md` as described in `snap/agents/workflow/pipeline/stage-documents/2-plan.md`.
- Cover each requirement of the task by a step and a verification.
- Record the resolution of each finding and what resolving the findings changed in `## Findings`, as described in `snap/agents/workflow/recording-findings.md`.

## Phase 4: Report

- With `--brief`, reply `done`, or why the plan could not be finished.
- Otherwise, report the approach, the decisions and how each finding was resolved.

## Constraints

- Changes only `2-plan.md`, and the TODO list for a finding that is out of scope.
- Does not ask the user.
- Does not commit.
