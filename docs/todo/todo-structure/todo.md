# TODO Structure

Define the files of a TODO item that hold the output of a workflow stage or a gate, so [agent-workflow](../agent-workflow/) can coordinate the work on an item.

## Scope

- In `docs/documentation.md`, define the files of an item folder:
  - `todo.md`: what the task is and why. Decisions that define the task, such as its scope, go here.
    - `## Open decisions` lists the decisions the user still has to make. While it lists one, the item is neither planned nor implemented.
  - `plan.md`: unchanged.
  - `decisions.md`: how the item is solved. Each choice made while planning or implementing, with the options considered and the reason.
  - Further files stay free-form.
- Before an item is removed, review the overall solution for topics worth documenting, not only its `decisions.md`.
- Mark an item as taken by a branch named `<type>/<id>`, such as `feature/xcode-mcp`.
  - Every worktree of a clone sees a branch right away, while a status written in a file stays invisible until merged.
  - Add the naming rule to `docs/conventions/git.md`.

## Related

- Update `snap-generic-pick-todo`, `snap-generic-create-plan`, `snap-generic-analyze-todos` and `snap-generic-check-docs` to the folder per item, including the gate and the taken marker.
