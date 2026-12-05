# Agent Workflow

Create a skill that takes one TODO item and coordinates its work: refine, plan, implement, verify and finish. Several workflows can run in parallel, each on its own branch or worktree.

Waits for [todo-structure](../todo-structure/).

## Scope

- Coordinate the stages and their gates. Define as little as possible about how a stage is done, and reference the skill or documentation that defines it.
  - Picking: `snap-generic-pick-todo`
  - Planning: `snap-generic-create-plan`
- Pick an item or an idea, and skip items that wait for an open item or are taken.
- Refine an idea from `ideas.md` into an item folder, or delete it.
- Refine an item until all its open questions are answered, moving each answer to `decisions.md`. The agent researches what it can find out itself and asks the user for the rest.
- Gate planning and implementing on `## Open questions` in the item's `todo.md`. While it lists a question, the workflow prepares options and a recommendation for the user instead of moving on.
  - Each workflow presents its own decisions. They are not collected across items.
- Plan an item into `plan.md` when it needs more than a few bullets.
- Implement and verify the item. A bug needs a reproduction first, ideally a failing test.
  - Record the decisions made while solving the item in its `decisions.md`.
- Finish the item: review the overall solution for topics worth documenting and move them to the repository's documentation, then remove the folder and its mentions.

## Open questions

- Where refining an idea, implementing, verifying and finishing are defined, since no existing skill or documentation covers them.
