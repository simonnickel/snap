# Agent Workflow

Create a skill that takes one TODO item and guides through its work: refine, plan, implement and verify. Several workflows can run in parallel, each on its own branch or worktree.

## Scope

- Pick an item or an idea, and skip items that wait for an open item or are already taken.
- Refine an idea from `ideas.md` into an item folder, or delete it.
- Refine an item until all its open questions are answered. The agent researches what it can find out itself and asks the user for the rest.
- Gate planning and implementing on `## Open decisions` in the item's `todo.md`. While it lists a decision, the workflow prepares options and a recommendation for the user instead of moving on.
  - Define the section for `todo.md` in `docs/documentation.md`.
- Plan an item into `plan.md` when it needs more than a few bullets.
- Implement and verify the item. A bug needs a reproduction first, ideally a failing test.
- Finish the item: move knowledge that outlives it to the repository's documentation, then remove the folder and its mentions.

## Open decisions

- How to split this item into separate items, such as the item structure in `docs/documentation.md`, the decision gate and the skill itself.
- Mark an item as taken by a branch named after its id, such as `feature/xcode-mcp`. Every worktree sees a branch right away, while a status written in a file stays invisible until merged. If adopted, add the naming rule to `docs/conventions/git.md`.
- Which further files the workflow writes into an item folder and what each holds, such as:
  - `context.md` for findings gathered while refining
  - `decisions.md` for choices made during the work
  - `diagnostics.md` for the reproduction and analysis of a bug
- Where a resolved decision goes: into the rest of `todo.md`, the item's `decisions.md`, or `docs/decisions.md` when it outlives the item.
- Whether parallel workflows collect open decisions across items, so the user can answer them in one pass.
- Whether the skill replaces or reuses `snap-generic-pick-todo` and `snap-generic-create-plan`.

## Related

- Update `snap-generic-pick-todo`, `snap-generic-create-plan`, `snap-generic-analyze-todos` and `snap-generic-check-docs` to the folder per item.
