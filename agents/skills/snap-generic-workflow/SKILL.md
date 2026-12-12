---
name: snap-generic-workflow
description: Take an item of the TODO list of the current project through the stages of the workflow, from the task to the handover, with a subagent for each autonomous step. Use for requests to work on an item or idea of the TODO list with the workflow, or to start a workflow run.
argument-hint: [item-id | task description | criteria]
---

The TODO list and the stages of the workflow are described in `workflow-overview.md` and the stage files it links to. This skill defines how a run takes an item through them.

## Run

### Mode

The mode sets where the user approves:

- **Step by step**: the user approves the document of each stage before the next stage starts, or sends it back with feedback.
- **Autonomous**: Plan and Implementation run without an approval. The user approves only the task and the handover.

The user chooses the mode when approving the task. At each later approval, the user can switch to autonomous for the rest of the run.

### Refinement loop

Each stage runs a refinement loop, as described in `refinement-loop.md`. Its phase binds make and resolve. For every stage:

- **Check**: `snap-generic-workflow-check` in a fresh subagent for each iteration.
- **Record**: `## Findings` of the stage's document.
- **End**:
  - Where the mode requires it, the user approves the document. Feedback is recorded as findings and starts another iteration. Open findings are presented, and the user decides how to proceed.
  - Otherwise, open findings stay recorded, and the run moves on.
  - The run commits the document without asking, and the next stage starts.

### Subagents

- The run itself stays in the main session, since only the main session can ask the user and start subagents.
- Each autonomous step runs in a subagent:
  - A check runs in a fresh one, so it does not share the context the document or change was made in.
  - Make and resolve of a stage share one subagent, continued for each iteration. If it is no longer available, a fresh one continues from the documents.
- The prompt of a subagent names:
  - The skill to run.
  - The id of the item and the path of the item's worktree, which is the only place it changes.
  - The start commit of the item's branch, for the steps that read the change.
  - Whether it makes the document or resolves its open findings.
  - The rules of [Plan and Implementation](#plan-and-implementation), for a step of these stages.
- The documents of the item are the handover between the steps, including the findings to resolve. A report of a subagent is passed on only as a question for the user.

### Plan and Implementation

In both modes:

- The agent answers the questions that come up itself.
- Changes and commits are applied without asking, only on the item's branch.
- The app is not run.

### Return to the task

When a step reports a question that changes the task itself, such as its goal or requirements:

- The run stops the current stage and returns to [Phase 2](#phase-2-task), refining the task in the worktree.
- The changed task is committed on the item's branch once the user approves it.
- The run continues with the Plan stage, revising the existing documents and resolving their open findings.

## Phase 1: Start

- Take the item from the arguments:
  - **The id of an item or an idea**: that item or idea.
  - **A rough task description**: a new item.
  - **Criteria or no input**: run `snap-generic-workflow-pick` with the criteria.

## Phase 2: Task

- Run the refinement loop of the task:
  - **Make and resolve**: `snap-generic-workflow-1-refine-task` in the main session. If it drops the idea, commit the removal and end the run.
  - Present a finding that refining cannot resolve, such as an item the task waits for, to the user right away.
- At the end, ask the user to approve the task and to choose the mode for the rest of the run, in both modes.

## Phase 3: Branch

- For a task that exists on the start branch, commit its changes there.
- Run `snap-generic-workflow-branch` in the main session.
- For a new task, commit it in the worktree.
- Work in the worktree for the rest of the run.

## Phase 4: Plan

- Run the refinement loop of the plan:
  - **Make and resolve**: `snap-generic-workflow-2-plan` in a subagent.

## Phase 5: Implementation

- Run the refinement loop of the implementation:
  - **Make and resolve**: `snap-generic-workflow-3-implement` in a subagent.
  - The check includes a review of the change.
- At an approval, present the commits of the change along with `implementation.md`.

## Phase 6: Handover

- Run the refinement loop of the handover:
  - **Make and resolve**: `snap-generic-workflow-4-handover` in the main session, up to its approval.
- At the end, continue `snap-generic-workflow-4-handover` with its approval and finish, in both modes.

## Phase 7: Report

- Report the item's branch and worktree, and the commits of the run.
- Leave the branch and the worktree in place. The run does not merge, push or clean up.
