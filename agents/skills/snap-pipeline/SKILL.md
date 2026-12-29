---
name: snap-pipeline
description: Take an item of the TODO list of the current project through the stages of the pipeline to the handover, with a subagent for each step of a stage. Starts from the item's task, or makes the task from an idea or a rough description. Use for requests to start a pipeline run on an item or idea of the TODO list. Not for discussing or drafting an item in the conversation.
argument-hint: [item-id | idea | task description | criteria] [--level <name>] [--autonomous] [--set <stage>.<work|reviews>.<model|effort>=<value> ...]
---

The stages of the pipeline are described in `snap/agents/workflow/pipeline/pipeline-overview.md` and the definition of each stage in `snap/agents/workflow/pipeline/stages/`, the TODO list in `snap/docs/documentation.md`. This skill defines how a run takes an item through them.

## Mode

The mode sets where the user approves:

- **Step by step**: the user approves the result of each stage before the next stage starts, or sends it back with feedback.
- **Autonomous**: the user approves no stage. Recommended for an approved and committed task.

## Level

The level sets how much effort the run puts into the item, as described in `snap/agents/workflow/pipeline/step-values.md`. The first of these that applies sets it:

1. `--level`. For a resumed run, it replaces the kept level for the remaining stages.
2. The level kept with the item.
3. The choice of the user, also with `--autonomous`. Show each level of `snap/agents/workflow/pipeline/levels/` with its `when`.
4. `standard`, when the run cannot ask.

A level that does not exist or whose file cannot be read, given or kept, counts as none.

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
- Determine the [level](#level). `scripts/step-values.py` of `snap-pipeline-stage`, given the item's folder, prints the one kept with the item.
- Keep the level and the overrides with the same script, given the item's folder and `--keep`, in two calls, so neither is lost when the other fails:
  1. The level with `--level`, also when it is `standard`. If the call fails, continue with the level the script prints for the item without `--keep`, which is the one the stages use.
  2. Each `--set` of the arguments, if any. If the call fails, continue without them.
- Then write `metrics.md` in the item's folder with `scripts/metrics.py` of this skill, given the item's folder and the start commit of the item's branch, also for a resumed run, so it lists the level and the overrides even when the run is interrupted within a stage. Only for a new branch, add `--begin now`, so the work on the item before the run is left out.
- Report right away, before the first stage starts, what could not be used: a level that counts as none, a call that failed and each note the script printed.

## Phase 2: Stages

Take the item through the stages in the order of `pipeline-overview.md`, up to the Handover, starting with the first stage whose document is not committed on the item's branch. For each stage:

1. Run `snap-pipeline-stage` in the main session, given the stage, the id of the item and, for a new item, the idea or the description it starts from, the start commit of the item's branch and, in the autonomous mode, `--autonomous`.
2. Write `metrics.md` in the item's folder with `scripts/metrics.py` of this skill, given the item's folder and the start commit of the item's branch.
3. Commit the remaining changes of the stage without asking.

## Phase 3: Report

Report:

- The item's branch and worktree.
- What could not be used in Phase 1, if anything, since the user of a headless run may only see this report.
- The text of `## Summary` in `4-handover.md`, and a link to the document.
- The open findings of the Handover stage, which `4-handover.md` cannot list itself.
- The learnings of `4-handover.md`, if any, for the user to decide.
- The `## Summary` table of `metrics.md`.
- Each step in `metrics.md` that ran with another model or effort than it was supposed to.

Leave the branch and the worktree in place. The run does not merge, push or clean up.

End the report by naming the optional next step: the User Review with `snap-pipeline-5-user-review`.
