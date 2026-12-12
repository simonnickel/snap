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
  - Runs a refinement loop for each stage, as described in `refinement-loop.md`: create its document or resolve its findings, and check it with `workflow-check` in a fresh subagent, until no finding is left.
  - Caps the number of iterations. At the cap, the user decides how to proceed where the mode requires an approval. Otherwise, the run moves on with the findings recorded as open.
  - Ends each stage with the user's approval where the mode requires it.
  - Returns the item to the Task stage when a question changes the task itself.
- `workflow-pick` picks an item:
  - Takes optional criteria, such as a scope or a size, and considers only the items and ideas that match.
  - Lists the items and ideas that can be picked, skipping items that wait for an open item, and marks items that are in progress.
  - Recommends one, preferring one that is not in progress, then one that unblocks others. The user confirms or chooses another.
- `workflow-1-refine-task` creates or refines `task.md` with the user, in the main session. The agent researches what it can find out itself and asks the user for the rest, with options and a recommendation. It can also drop an idea, which ends the run.
- `workflow-branch` sets up where an item is worked on:
  - Creates a branch named `<type>/<id>`, such as `feature/error-handling`, with `<type>` as described in `git.md`. The branch shows that the item is in progress.
  - Another run on an item in progress is allowed, such as one that tries different decisions. Its branch adds a suffix that describes how it differs, such as `feature/error-handling-typed-throws`.
  - Creates a worktree for the branch, so parallel runs don't share a working tree.
  - Every worktree of a clone sees a branch right away. Another clone sees it once pushed.
- `workflow-2-plan` reads the task and the code and documentation it touches, answers the questions the steps depend on itself and writes `plan.md`.
- `workflow-3-implement` reads the task and the plan, reproduces a bug before fixing it, follows the plan, builds and tests, and writes `implementation.md`, including its metrics. It also decides how to resolve each finding of the check and resolves it.
- `workflow-3-review` reviews the change against the conventions and common development knowledge, such as correctness, edge cases and maintainability, in a fresh subagent. It records its findings in the document of the stage and changes nothing else. It leaves out findings that a decision or an earlier rejected finding in `implementation.md` already covers, unless the reason does not hold.
- `workflow-check` checks the document of a stage against the stage file's blockers and the shared blockers, and records the ones that apply as findings in the document. It changes nothing else. For the Implementation stage, this covers the change, including a review with `workflow-3-review`.
- `workflow-4-handover` writes `handover.md` in the main session:
  - Summarizes the change and presents the decisions to check.
  - Presents the findings that are still open.
  - Moves the item to `done/` once the user approves.
  - Does nothing more for now, as [handover-scope](../handover-scope/) covers.
- A run has a mode that sets where the user approves:
  - **Step by step**: the user approves the document of each stage before the next stage starts, or sends it back with feedback.
  - **Autonomous**: Plan and Implementation run without an approval. The user approves only the task and the handover.
  - The user chooses the mode when approving the task. At each later approval, the user can switch to autonomous for the rest of the run.
- Within Plan and Implementation, in both modes:
  - The agent answers the questions that come up itself.
  - Changes are applied without asking, only on the item's branch.
  - The app is not run.
- Commits:
  - Each stage commits its document once it is done, without asking. For Implementation, this follows the commits of the change.
  - A new task is the first commit on the item's branch. A change to a task that already exists on the start branch is committed there, before the item's branch is created.
  - Implementation splits the change into commits as described in `git.md`.
  - Resolving a finding of `workflow-3-review` or `workflow-check` amends the commit it belongs to, unless it is a change of its own or the commit is already pushed.
  - `git.md` is extended where the existing rules don't cover these cases, such as amending a commit that isn't the last one.
- Only adds new skills. The existing skills stay unchanged, as [workflow-skill-cleanup](../workflow-skill-cleanup/) covers them.

## References

- [pipeline-draft.md](pipeline-draft.md) — An early draft of the workflow.
- [workflow-overview.md](../../workflow/workflow-overview.md)
- [refinement-loop.md](../../workflow/refinement-loop.md)
- [skills.md](../../suite/skills.md)
- [action-modes-settings](../action-modes-settings/)
- [workflow-cleanup](../workflow-cleanup/) — What happens to the branch and the worktree after the handover.

