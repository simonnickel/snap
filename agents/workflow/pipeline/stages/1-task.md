# Task

Defines what to do and the context needed for it.

## Input

- An item of the TODO list, an idea of `ideas.md` or a rough description of a task.

## Output

- A new item has an id, as described in `snap/docs/documentation.md`.
- An idea the item is made from is removed from `ideas.md`.
- `1-task.md` is written in the folder of the item, as described in [Document](#document).

### Document

- **`## Goal`** (required)
  - What to achieve.
- **`## Motivation`** (optional)
  - Why it is worth doing.
- **`## Requirements`** (optional)
  - What a solution has to meet, such as constraints or acceptance criteria.
- **`## References`** (optional)
  - Further context for working on the task, such as related code, documentation, links or the items it waits for.

## Approach

- Research what the task touches: the code, the documentation, related items and the history of the repository.
- For an idea, decide whether it is worth doing. Recommend dropping one that is resolved, obsolete or not worth its cost.
- Only the user drops an idea. Without the user, report the recommendation and change nothing.

## Review criteria

- **Vague goal**: the goal is too vague to tell when it is reached.
- **Unrelated outcomes**: the goal combines unrelated outcomes.
- **Waits for item**: the task waits for another item that is not done yet.
