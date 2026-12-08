# TODO Structure

Document the workflow a TODO item goes through, from task to review, so humans and agents follow the same stages and [agent-workflow](../agent-workflow/) can coordinate them.

## Goal

- `docs/workflow/` describes the workflow: its stages, the files of an item and the guidelines for them.
- Each stage can be understood at a glance, and the stages are easy to compare.
- `docs/documentation.md` only points to `docs/workflow/`.

## Requirements

- The workflow has four stages: Task, Plan, Implementation and Review.
- Each stage has its own file, all in the same format. Each file states:
  - What the stage produces
  - Whether it is worked on interactively or autonomously
  - What has to be defined before the next stage can start
- Task is refined interactively with the user.
  - The task is a rough overview: goal, intention and requirements. It does not cover details of the solution.
- Plan, Implementation and Review run autonomously.
  - A question that comes up is answered by the agent and recorded in `decisions.md`, with the options considered and the reason.
- The files of an item, such as `todo.md`, `plan.md` and `decisions.md`, are described in `docs/workflow/`.
- Parallel runs on the same item, each on its own branch, do not conflict.
- Knowledge that outlives an item moves to the repository's documentation before the item is removed.

## Open questions

- Whether the requirement to start the next stage is strict or relaxed.
- Whether an item is marked as taken, for example by a branch named `<type>/<id>`.
- Whether `docs/conventions/git.md` moves to `docs/workflow/`.
- Whether `docs/workflow/` is loaded in every project, like the conventions, or read when needed.

## Related

- Update `snap-generic-pick-todo`, `snap-generic-create-plan`, `snap-generic-analyze-todos` and `snap-generic-check-docs` to reference `docs/workflow/` instead of defining parts of the workflow themselves.
