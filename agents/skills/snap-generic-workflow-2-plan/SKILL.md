---
name: snap-generic-workflow-2-plan
description: Write the 2-plan.md of an item of the TODO list of the current project, as described in the Plan stage of the workflow. Answers the questions the steps depend on itself and records the decisions. Use for requests to plan an item of the TODO list.
argument-hint: <item-id>
---

## Phase 1: Gather context

- Read `workflow-overview.md`, `decisions.md` and `documents/2-plan.md`.
- Read the item's `1-task.md` and every file and item it references.
- Read the code and documentation the task touches.
- When resolving findings, read the existing `2-plan.md` and the open findings in its `## Findings`.

## Phase 2: Analyze

- Find the questions the steps depend on, such as the scope of a step or a choice between valid approaches.
- Answer each one, weighing the options against the conventions and principles.
- Verify the assumptions the plan relies on where possible, such as how a tool or an API behaves.
- Record each decision as described in `decisions.md`.
- When resolving findings, resolve each one.
- Stop at a question that changes the task itself, such as its goal or requirements, and report it instead of answering it.

## Phase 3: Write

- Write `2-plan.md` as described in `documents/2-plan.md`.
- Cover each requirement of the task by a step and a verification.
- Record the agent of this step, the resolution of each finding and what resolving the findings changed in `## Findings`, as described in `refinement-loop.md`.

## Phase 4: Report

- Report the approach, the decisions and how each finding was resolved.
- Or report the question that changes the task.

## Constraints

- Changes only `2-plan.md`.
- Does not ask the user.
- Does not commit.
