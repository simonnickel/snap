# Agent Workflow

## Goal

- Skills take an item of the TODO list through the stages of the workflow, as described in `docs/workflow/`.

## Motivation

- `docs/workflow/` defines what each stage produces and when it is ready, but not how a stage is approached.

## Requirements

- Skills are named `snap-generic-workflow-<name>`. A skill for one stage carries its number, such as `snap-generic-workflow-2-plan`.
- `workflow` coordinates an item through the stages:
  - Takes the id of an item, a rough task description or criteria for picking one. With criteria or without input, it runs `workflow-pick`.
  - Starts every run with the Task stage, refining the task of an item or creating it first.
  - Runs `workflow-branch` once the task is refined, and works in its worktree from the Plan stage on.
  - Runs in the main session and starts a subagent for each autonomous step. The documents of the item are the handover between them.
  - Runs each stage as a cycle: create its document, check it with `workflow-check` in a fresh subagent and refine it until no blocker applies.
  - Runs the Implementation stage as a cycle of `workflow-3-implement` and `workflow-3-review` until the review has no finding left, before `workflow-check` checks the stage.
  - Caps the number of rounds of each cycle before the user is involved.
  - Ends each stage with a gate that decides when it is ready: the check, and the user's approval where the mode requires it.
  - Returns the item to the Task stage when a question changes the task itself.
- `workflow-pick` picks an item:
  - Takes optional criteria, such as a scope or a size, and considers only the items and ideas that match.
  - Lists the items and ideas that can be picked, skipping items that wait for an open item, and marks items that are in progress.
  - Recommends one, preferring one that is not in progress, then one that unblocks others. The user confirms or chooses another.
- `workflow-1-refine-task` creates or refines `task.md` with the user, in the main session. The agent researches what it can find out itself and asks the user for the rest, with options and a recommendation. It can also drop an idea, which ends the run.
- `workflow-branch` sets up where an item is worked on:
  - Creates a branch named `<type>/<id>`, such as `feature/error-handling`, with `<type>` as described in `git.md`. The branch shows that the item is in progress.
  - Another run on an item in progress is allowed, such as one that tries different decisions. Its branch adds a suffix, such as `feature/error-handling-2`.
  - Creates a worktree for the branch, so parallel runs don't share a working tree.
  - Every worktree of a clone sees a branch right away. Another clone sees it once pushed.
- `workflow-2-plan` reads the task and the code and documentation it touches, answers the questions the steps depend on itself and writes `plan.md`.
- `workflow-3-implement` reads the task and the plan, reproduces a bug before fixing it, follows the plan, builds and tests, and writes `implementation.md`, including its metrics. In a later round, it decides how to resolve each finding of the review and resolves it.
- `workflow-3-review` reviews the change against the conventions and common development knowledge, such as correctness, edge cases and maintainability, in a fresh subagent. It reports findings and changes nothing itself. It leaves out findings that a decision in `implementation.md` already rejects, unless the reason does not hold.
- `workflow-check` checks the document of a stage against the stage file's blockers and the shared blockers, and reports the ones that apply, with findings. It changes nothing itself. For the Implementation stage, this covers the change.
- `workflow-4-handover` writes `review.md` in the main session:
  - Summarizes the change and presents the decisions to check.
  - Goes through the documents of the item for knowledge that outlives it, such as an approach or a decision, and recommends where it belongs, as described in `documentation.md`.
  - Presents the recommendations, carries out the outcomes the user decides and moves the item to `done/`.
- A run has a mode that sets where the user approves:
  - **Step by step**: the user approves the document of each stage before the next stage starts, or sends it back with feedback.
  - **Autonomous**: Plan and Implementation run without an approval. The user approves only the task and the handover.
  - The user chooses the mode when starting a run, with step by step as the default. At each approval, the user can switch to autonomous for the rest of the run.
- Within Plan and Implementation, in both modes:
  - The agent answers the questions that come up itself.
  - Changes are applied without asking, only on the item's branch.
  - The app is not run.
- Commits:
  - A stage other than Implementation commits its document once it passes its gate.
  - A new task is the first commit on the item's branch. A change to a task that already exists on the start branch is committed there, before the item's branch is created.
  - Implementation splits the change into commits as described in `git.md`.
  - Resolving a finding of `workflow-3-review` or `workflow-check` amends the commit it belongs to, unless it is a change of its own or the commit is already pushed.
  - `git.md` is extended where the existing rules don't cover these cases, such as amending a commit that isn't the last one.
- Only adds new skills. The existing skills stay unchanged, as [workflow-skill-cleanup](../workflow-skill-cleanup/) covers them.

## References

- [pipeline-draft.md](pipeline-draft.md) — An early draft of the workflow.
- [workflow-overview.md](../../workflow/workflow-overview.md)
- [skills.md](../../suite/skills.md)
- [action-modes-settings](../action-modes-settings/)
- [workflow-cleanup](../workflow-cleanup/) — What happens to the branch and the worktree after the handover.

