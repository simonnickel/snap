---
name: snap-pipeline
description: Take an item of the TODO list of the current project through the stages of the pipeline, from the task to the handover, with a subagent for each autonomous step. Use for requests to work on an item or idea of the TODO list with the pipeline, or to start a pipeline run.
argument-hint: [item-id | task description | criteria]
---

The stages of the pipeline are described in `snap/agents/workflow/pipeline/pipeline-overview.md` and the definitions it links to, the TODO list in `snap/docs/documentation.md`. This skill defines how a run takes an item through them.

## Mode

The mode sets where the user approves:

- **Step by step**: the user approves the result of each stage before the next stage starts, or sends it back with feedback.
- **Autonomous**: the user approves only the task, since every later stage is checked against it.

The user chooses the mode when approving the task.

## Subagents

- The run itself stays in the main session, since only the main session can ask the user and start subagents.
- Each autonomous step runs in a subagent:
  - The subagent that makes a stage also resolves its findings, since it knows the reasons behind its choices.
  - If it is no longer available, a fresh one continues from the documents.
- The prompt of a subagent names:
  - The skill to run.
  - The id of the item and the path of the item's worktree, which is the only place it changes.
  - The start commit of the item's branch, for the steps that read the change.
  - Whether it makes the result or resolves its open findings.
  - As its first line, `Pipeline step: <item-id>, <stage>, <step>`, with the stage `Task`, `Plan`, `Execution` or `Handover` and the step `make`, `review` or `resolve`, so `metrics.py` can assign its usage. A message that continues a subagent for another step starts with its own step line, such as `Pipeline step: <item-id>, Plan, resolve`.
  - The [rules for Plan and Execution](#rules-for-plan-and-execution), for a step of these stages.
  - The argument `--brief`, so it replies only with what the run needs.
- The documents of the item are the handover between the steps, including the findings to resolve. A report of a subagent is not passed on.
- The main session reads only what decides the next step, such as which findings are open after the latest review, and leaves the documents and the stage definitions to the subagents.

## Rules for Plan and Execution

In both modes:

- The agent answers the questions that come up itself.
- Changes to the code are applied and committed without asking, only on the item's branch.
- The stage's document stays uncommitted, since the run commits it at the end of the stage.

## Phase 1: Start

- Take the item from the arguments:
  - **The id of an item or an idea**: that item or idea.
  - **A rough task description**: a new item.
  - **Criteria or no input**: run `snap-pipeline-pick` with the criteria.
- For an idea or a rough task description, choose the id of the new item, as described in `snap/docs/documentation.md`.
- Set up the branch with `snap-pipeline-branch` in the main session, given the id of the item.
- Work in the worktree for the rest of the run.

## Phase 2: Stages

Take the item through the stages in the order of `pipeline-overview.md`. Each stage runs the skill `snap-pipeline-<n>-<stage>`, with the number and the name of the stage in lowercase, such as `snap-pipeline-2-plan`.

For each stage:

1. Run the stage's skill in a subagent, given the id of the item, to write the stage's document and make its changes.
2. Refine the document and the changes with `snap-refinement-loop` with this setup:
   - **Subject**: the document and the changes of the stage.
   - **Review**: `snap-pipeline-review`.
   - **Resolve**: the stage's skill.
   - **Record**: `## Findings` of the stage's document.
3. If the mode requires the user to approve the stage:
   - Present the stage's document without its `## Findings`, the changes of the stage with their commits, its open findings and whether the loop reached its limit.
   - Record the user's feedback as findings. The user decides how to handle them, such as only resolving them or running the loop again.
   - Continue only once the user approves the stage.
4. Otherwise, don't ask the user. Open findings stay recorded, and the run moves on.
5. Write `metrics.md` in the item's folder with `scripts/metrics.py` of this skill, given the item's folder and the start commit of the item's branch.
6. Commit the remaining changes of the stage without asking. Until then, no step commits the document. Make, review and resolve leave it uncommitted.

The Task stage differs:

- Its skill runs in the main session, since it asks the user.
- If its skill drops the idea, commit the removal and end the run.
- Present a finding that refining cannot resolve, such as an item the task waits for, to the user right away.
- The user always approves it and chooses the mode for the rest of the run at that approval.

## Phase 3: Report

- Report the item's branch and worktree, the commits of the run and `4-handover.md` without its `## Findings`.
- End the report with the `## Summary` table of `metrics.md`, so the cost and the reviews of the run can be judged at a glance.
- Leave the branch and the worktree in place. The run does not merge, push or clean up.
