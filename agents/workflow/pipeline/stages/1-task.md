# Task

Defines what to do and the context needed for it.

## Input

- An item of the TODO list, an idea of `ideas.md` or a rough description of a task.

## Output

- A new item has an id, as described in `snap/docs/documentation.md`.
- An idea the item is made from is removed from `ideas.md`, and each link to it points to the folder of the item instead.
- `1-task.md` is written in the folder of the item, as described in [Document](#document).

### Document

- **`## Goal`** (required)
  - What to achieve.
- **`## Motivation`** (optional)
  - Why it is worth doing.
- **`## Requirements`** (optional)
  - What a solution has to meet, such as constraints or acceptance criteria.
- **`## References`** (optional)
  - Further context for working on the task, such as related code, existing approaches to build on, documentation, links or the items it waits for.

## Approach

- Research what the task touches: the code, the documentation, related items and the history of the repository.
- Prefer one rule that covers several situations over a requirement for each of them.
- Handle a rare situation or an error in proportion to the harm it does, such as only reporting a setting that has no effect.
- Leave how to reach the goal to the later stages. An approach the user chooses is recorded as a decision with the user as its source.

## Review criteria

- **Vague goal**: the goal is too vague to tell when it is reached.
- **Unrelated outcomes**: the goal combines unrelated outcomes.
- **Waits for item**: the task waits for another item that is not done yet.
- **Uncovered situation**: the goal applies to a situation that no requirement covers, and no decision leaves it out.
