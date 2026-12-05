# TODO Structure

Define the files of a TODO item that hold the output of a workflow stage or a gate, so [agent-workflow](../agent-workflow/) can coordinate the work on an item.

## Scope

- In `docs/documentation.md`, define the files of an item folder:
  - `todo.md`: what the task is and why. States the outcome of the decisions that define the task, such as its scope.
    - `## Open questions` lists the questions to answer before the item can be worked on. While it lists one, the item is neither planned nor implemented.
    - A question whose answer is the goal of the item is part of its scope, not an open question.
  - `plan.md`: unchanged.
  - `decisions.md`: each decision made on the item while refining, planning or implementing, with the options considered and the reason.
    - Answering an open question moves it from `todo.md` to `decisions.md`, so a question is either open or decided.
    - Each run on its own branch records its own decisions, so parallel runs with different approaches do not conflict.
  - Further files stay free-form.
- Before an item is removed, review the overall solution for topics worth documenting, not only its `decisions.md`.
- Mark an item as taken by a branch named `<type>/<id>`, such as `feature/xcode-mcp`.
  - Every worktree of a clone sees a branch right away, while a status written in a file stays invisible until merged.
  - Add the naming rule to `docs/conventions/git.md`.

## Related

- Update `snap-generic-pick-todo`, `snap-generic-create-plan`, `snap-generic-analyze-todos` and `snap-generic-check-docs` to the folder per item, including the gate and the taken marker.
