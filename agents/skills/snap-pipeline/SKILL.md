---
name: snap-pipeline
description: Take an item of the TODO list of the current project through the stages of the pipeline to the handover, with a subagent for each step of a stage. Starts from the item's task, or makes the task from an idea or a rough description. Use for requests to start a pipeline run on an item or idea of the TODO list. Not for discussing or drafting an item in the conversation.
argument-hint: [item-id | idea | task description | criteria] [--autonomous] [--set <stage>.<work|reviews>.<model|effort>=<value> ...]
---

The stages of the pipeline are described in `snap/agents/workflow/pipeline/pipeline-overview.md` and the definition of each stage in `snap/agents/workflow/pipeline/stages/`, the TODO list in `snap/docs/documentation.md`. This skill defines how a run takes an item through them.

## Mode

The mode sets where the user approves:

- **Step by step**: the user approves the result of each stage before the next stage starts, or sends it back with feedback.
- **Autonomous**: the user approves no stage. Recommended for an approved and committed task.

## Phase 1: Start

- Take the item from the arguments:
  - **The id of an item or an idea**: that item or idea.
  - **A rough task description**: a new item.
  - **Criteria or no input**: run `snap-pipeline-pick` with the criteria.
- If a worktree already works on the item or idea, ask the user whether to continue there or to start a new branch.
- For an idea or a rough task description, choose the id of the new item, as described in `snap/docs/documentation.md`.
- With `--autonomous`, or when the run cannot ask, such as a headless one, use the autonomous mode. Otherwise, ask the user to choose the mode.
- For a new branch, set it up with `snap-pipeline-branch` in the main session, given the id of the item.
- Work in the worktree for the rest of the run.
- For a new branch, write `metrics.md` in the item's folder with `scripts/metrics.py` of this skill, given the item's folder, the start commit of the item's branch and `--begin now`, so the work on the item before the run is left out.
- Keep each `--set` of the arguments with `scripts/step-values.py` of `snap-pipeline-stage`, given the item's folder and `--keep`, as described in `snap/agents/workflow/pipeline/step-values.md`. If the script fails, continue without them.

## Phase 2: Stages

Take the item through the stages in the order of `pipeline-overview.md`, up to the Handover, starting with the first stage whose document is not committed on the item's branch. For each stage:

1. Run `snap-pipeline-stage` in the main session, given the stage, the id of the item and, for a new item, the idea or the description it starts from, the start commit of the item's branch and, in the autonomous mode, `--autonomous`.
2. Write `metrics.md` in the item's folder with `scripts/metrics.py` of this skill, given the item's folder and the start commit of the item's branch.
3. Commit the remaining changes of the stage without asking.

## Phase 3: Report

Report:

- The item's branch and worktree.
- The text of `## Summary` in `4-handover.md`, and a link to the document.
- The open findings of the Handover stage, which `4-handover.md` cannot list itself.
- The learnings of `4-handover.md`, if any, for the user to decide.
- The `## Summary` table of `metrics.md`.
- Each step in `metrics.md` that ran with another model or effort than it was supposed to.

Leave the branch and the worktree in place. The run does not merge, push or clean up.

End the report by naming the optional next step: the User Review with `snap-pipeline-5-user-review`.
