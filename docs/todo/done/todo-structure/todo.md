# TODO Structure

Document the workflow a TODO item goes through, from task to review, so humans and agents follow the same stages and [agent-workflow](../agent-workflow/) can coordinate them.

## Goal

- `docs/workflow/` describes the workflow: its stages, the files of an item and the guidelines for them.
- Each stage can be understood at a glance, and the stages are easy to compare.
- `docs/documentation.md` only points to `docs/workflow/`.
- Only an overview of the workflow is loaded in every project. It links to the other files, which are read when needed.

## Requirements

- The workflow has four stages: Task, Plan, Implementation and Review.
- Each stage has its own file, all in the same format. Each file states:
  - The content of what the stage produces
  - What blocks it from being ready.
- The stage files describe content, not how to approach a stage. That is defined by [agent-workflow](../agent-workflow/).
- The task defines a goal and can add what a solution has to meet, such as requirements or restrictions.
- A decision made after the Task stage is recorded in the file of its stage, with the options considered and the reason.
- The files of an item, such as `task.md` and `plan.md`, are described in `docs/workflow/`.
- Knowledge that outlives an item moves to the repository's documentation before the item is finished.

## Related

- Update `snap-generic-pick-todo`, `snap-generic-create-plan`, `snap-generic-analyze-todos` and `snap-generic-check-docs` to reference `docs/workflow/` instead of defining parts of the workflow themselves.
- Migrate each existing item in every repository: rename its `todo.md` to `task.md` and align its sections with `docs/workflow/1-task.md`.
