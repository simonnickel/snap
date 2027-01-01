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

- **Undecided step**: a step depends on a decision worth recording that the plan does not make.
- **Uncovered requirement**: a requirement of the task is covered by no step, or no check of `## Verification` fails when it is not met.
- **Unverified part**: a part of the approach could be missing or broken without anyone noticing, neither by a check of `## Verification` nor when reading the change.
- **Failing situation**: the approach does not meet a requirement in an unusual situation.
- **Wrong statement**: something the change is to document, from the task or the plan, does not hold with the approach.
- **Outdated documentation**: no step updates documentation that the change makes outdated.
- **Unrelated changes**: the plan combines unrelated changes.
- **Prescribed detail**: a step prescribes a detail the Execution stage can decide on its own, such as the wording of a comment.
- **Beyond the goal**: a part of the approach or a step that the goal and the requirements of the task do not call for.
