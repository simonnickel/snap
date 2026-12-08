# Workflow

How outstanding work in a repository moves from an idea to a finished change.

<!-- TODO-todo-structure: Describe the stages of the workflow and the files of an item. -->

## TODO list

Outstanding work lives in `docs/todo/` of each repository.

- **`ideas.md`** — Rough ideas that still need refining, one bullet each.
- **`<id>/`** — One item. Its id is a short slug, such as `error-handling`.
  - A place it relates to mentions its id when someone working there should know about the item.
    - In source, as a `// TODO-<id>:` comment.
    - In documentation, as a link to the folder, such as `see [error-handling](docs/todo/error-handling/)`.
  - Removed once done, along with its mentions.
    - Knowledge that outlives the item moves to the repository's documentation first.
  - **`todo.md`** — What to do and why, actionable without the conversation that produced it.
    - Names the items it waits for.
  - **`plan.md`** — The steps to reach the goal, once the item needs more than a few bullets.
  - Further files as the work on the item needs them.
