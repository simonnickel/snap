# Agent Workflow

Create a skill that takes one TODO item through the stages of the workflow described in `docs/workflow/`. Several runs can work in parallel, each on its own branch or worktree.

## Goal

- `docs/workflow/` defines what each stage produces and when it is complete. The skill defines how each stage is approached.
- Other skills, such as `snap-generic-pick-todo` or `snap-generic-create-plan`, can facilitate part of a stage. They reference `docs/workflow/` for what it produces.
- An item moves through the stages with as little user involvement as its stage allows.

## Requirements

- Picks an item or an idea from `ideas.md`, skipping items that wait for an open item or are already being worked on.
  - Defines the order items are picked in, since the folders of the TODO list have no order.
- Refines the task interactively: the agent researches what it can find out itself and asks the user for the rest, with options and a recommendation.
- Runs the Plan and Implementation stages autonomously: the agent answers the questions that come up itself.
- Hands the change over in the Review stage: the user decides on each recommendation.
- Creates the document of a stage, reviews it against the stage file's blockers and the shared blockers, and refines it until none of them applies.
- Returns the item to the Task stage when a question changes the task itself.
- Works on an item after the Task stage on a branch named `<type>/<id>`, such as `feature/error-handling`, with `<type>` as described in `git.md`. The branch marks the item as taken.
  - Every worktree of a clone sees a branch right away. Another clone sees it once pushed.
  - A parallel run on the same item adds a suffix, such as `feature/error-handling-2`.
- Approaches each stage in steps, such as:
  - Task: refine an idea into an item or delete it, collect the open questions and answer them with the user.
  - Plan: start the item's branch, read the task and the code and documentation it touches, answer the questions the steps depend on.
  - Implementation: read the task and the plan, reproduce a bug before fixing it, follow the plan, build and test, review the change against the task, the plan and the conventions and fix each finding.
  - Review: summarize the change, present the decisions to check and the recommendations, carry out the outcomes the user decides, move the item to `done/`.
- Each run presents its own decisions. They are not collected across items.
- Updates `snap-generic-pick-todo`, `snap-generic-create-plan`, `snap-generic-analyze-todos` and `snap-generic-check-docs` to reference `docs/workflow/` instead of defining parts of the workflow themselves.

## Open questions

- How the autonomous stages relate to the modes of the recurring actions in `AGENTS-global.md`, such as Commit being "Ask each time".
