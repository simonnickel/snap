# Agent Workflow

Create a skill that takes one TODO item and guides through its work: refine, plan, implement and verify. Several workflows can run in parallel, each on its own branch or worktree.

## Scope

- Pick an item or an idea, and skip items that wait for an open item or are already taken.
- Refine an idea from `ideas.md` into an item folder, or delete it.
- Plan an item into `plan.md` when it needs more than a few bullets.
- Implement and verify the item. A bug needs a reproduction first, ideally a failing test.
- Finish the item: move knowledge that outlives it to the repository's documentation, then remove the folder and its mentions.

## Open decisions

- Mark an item as taken by a branch named after its id, such as `feature/xcode-mcp`. Every worktree sees a branch right away, while a status written in a file stays invisible until merged. If adopted, add the naming rule to `docs/conventions/git.md`.
- Which further files the workflow writes into an item folder and what each holds, such as:
  - `context.md` for findings gathered while refining
  - `decisions.md` for choices made during the work
  - `diagnostics.md` for the reproduction and analysis of a bug
- Whether the skill replaces or reuses `snap-generic-pick-todo` and `snap-generic-create-plan`.

## Related

- Migrate the package repositories from `docs/todo/todos.md` to a folder per item, as described in `docs/documentation.md`, including the `// TODO-<n>:` comments and the README links.
- Update `snap-generic-pick-todo`, `snap-generic-create-plan`, `snap-generic-analyze-todos` and `snap-generic-check-docs` to the folder per item.
