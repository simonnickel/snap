---
name: snap-pipeline
description: Take an item of the TODO list of the current project through the stages of the pipeline, from the task to the handover, with a subagent for each autonomous step. Use for requests to work on an item or idea of the TODO list with the pipeline, or to start a pipeline run.
argument-hint: [item-id | task description | criteria]
---

The stages of the pipeline are described in `snap/agents/workflow/pipeline.md` and the definitions it links to, the TODO list in `snap/docs/documentation.md`. This skill defines how a run takes an item through them.

## Run

### Mode

The mode sets where the user approves:

- **Step by step**: the user approves the result of each stage before the next stage starts, or sends it back with feedback.
- **Autonomous**: the user approves only the task.

The user chooses the mode when approving the task. At each later approval, the user can switch to autonomous for the rest of the run.

### Refinement loop

Each stage runs its own skill, then `snap-refinement-loop` with this setup:

- **Subject**: the document and the changes of the stage.
- **Review**: `snap-pipeline-review`.
- **Resolve**: the stage's skill.
- **Record**: `## Findings` of the stage's document.

After the loop:

- If the mode requires the user to approve the stage:
  - Present the result, its open findings and whether the loop reached its limit.
  - Record the user's feedback as findings.
- Otherwise, don't ask the user. Open findings stay recorded, and the run moves on.
- After the steps its phase adds at the end of the stage, the run writes `metrics.md` in the item's folder with `scripts/metrics.py` of this skill, given the item's folder and the start commit of the item's branch.
- The run commits the remaining changes of the stage without asking. Then the next stage starts.
- Until then, no step commits the document. Make, review and resolve leave it uncommitted.

### Subagents

- The run itself stays in the main session, since only the main session can ask the user and start subagents.
- Each autonomous step runs in a subagent:
  - The subagent that makes a stage also resolves its findings, since it knows the reasons behind its choices.
  - If it is no longer available, a fresh one continues from the documents.
- The prompt of a subagent names:
  - The skill to run.
  - The id of the item and the path of the item's worktree, which is the only place it changes.
  - The start commit of the item's branch, for the steps that read the change.
  - Whether it makes the result or resolves its open findings.
  - As its first line, `Pipeline step: <item-id>, <stage>, <step>`, with the stage `Task`, `Plan`, `Implementation` or `Handover` and the step `make`, `review` or `resolve`, so `metrics.py` can assign its usage. A message that continues a subagent for another step starts with its own step line, such as `Pipeline step: <item-id>, Plan, resolve`.
  - The rules of [Plan and Implementation](#plan-and-implementation), for a step of these stages.
  - For a step that resolves findings, the rule to reject a finding outside the item as out of scope and add it to the TODO list.
  - The argument `--brief`, so it replies only with what the run needs.
- The documents of the item are the handover between the steps, including the findings to resolve. A report of a subagent is not passed on.
- The main session reads only what decides the next step, such as which findings are open after the latest review, and leaves the documents and the stage definitions to the subagents.

### Plan and Implementation

In both modes:

- The agent answers the questions that come up itself.
- Changes to the code are applied and committed without asking, only on the item's branch.
- The stage's document stays uncommitted, since the run commits it at the end of the stage.

### Return to the task

When feedback of the user at an approval changes the task itself, such as its goal or requirements:

- The run stops the current stage and returns to [Phase 3](#phase-3-task).
- The run continues with the Plan stage, revising the existing documents and resolving their open findings.

## Phase 1: Start

- Take the item from the arguments:
  - **The id of an item or an idea**: that item or idea.
  - **A rough task description**: a new item.
  - **Criteria or no input**: run `snap-pipeline-pick` with the criteria.
- For an idea or a rough task description, choose the id of the new item, as described in `snap/docs/documentation.md`.

## Phase 2: Branch

- Run `snap-pipeline-branch` in the main session.
- Work in the worktree for the rest of the run.

## Phase 3: Task

- Make and refine the task with `snap-pipeline-1-refine-task` in the main session, with the id of the item:
  - If it drops the idea, commit the removal and end the run.
  - Present a finding that refining cannot resolve, such as an item the task waits for, to the user right away.
- At the end, ask the user to approve the task and to choose the mode for the rest of the run, in both modes.

## Phase 4: Plan

- Make and refine the plan with `snap-pipeline-2-plan` in a subagent.

## Phase 5: Implementation

- Make and refine the change and its `3-implementation.md` with `snap-pipeline-3-implement` in a subagent.
- At an approval, present the commits of the change along with `3-implementation.md`.

## Phase 6: Handover

- Make and refine the handover with `snap-pipeline-4-handover` in a subagent.
- At an approval and in the report, present `4-handover.md` without its `## Findings`.

## Phase 7: Report

- Report the item's branch and worktree, the commits of the run and the handover, as described in [Phase 6](#phase-6-handover).
- End the report with the `## Summary` table of `metrics.md`, so the cost and the reviews of the run can be judged at a glance.
- Leave the branch and the worktree in place. The run does not merge, push or clean up.
