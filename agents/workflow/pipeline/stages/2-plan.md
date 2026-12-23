# Plan

Decides how to reach the goal of the task.

## Input

- `1-task.md`.

## Output

- `2-plan.md` is written in the folder of the item, as described in [Document](#document).

### Document

- **`## Approach`** (required)
  - The chosen way to reach the goal.
- **`## Steps`** (required)
  - The changes to make, in an order that lets the checks of `## Verification` run without undoing a step: the files and the behavior each one adds or changes. The wording of code, comments and text is left to the Execution stage.
- **`## Verification`** (required)
  - How to confirm that the goal is reached and the requirements are met.
- **`## Out of scope`** (optional)
  - What the plan leaves out on purpose, and why.

## Approach

- Verify the assumptions the plan relies on where possible, such as how a tool or an API behaves.

## Review criteria

- **Undecided step**: a step depends on a decision that is not recorded.
- **Uncovered requirement**: a requirement of the task is covered by no step, or has no verification.
- **Unrelated changes**: the plan combines unrelated changes.
- **Prescribed detail**: a step prescribes a detail the Execution stage can decide on its own, such as the wording of a comment.
- **Beyond the goal**: a part of the approach or a step that the goal and the requirements of the task do not call for.
