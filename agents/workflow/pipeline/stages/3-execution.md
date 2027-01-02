# Execution

Makes the change that reaches the goal of the task, as the plan describes if there is one.

## Input

- The documents of the earlier stages and the item's branch.
- There is no plan if `2-plan.md` only says that the Plan stage was skipped. This stage decides the approach and the checks that the plan does not hold, which are all of them without a plan.

## Output

- The change, in commits on the item's branch.
- `3-execution.md` is written in the folder of the item, as described in [Document](#document).

### Document

Accompanies the change, with how it was verified, the decisions made while making it and how the run went.

- **`## Approach`** (required if no plan states it)
  - The chosen way to reach the goal.
- **`## Verification`** (required)
  - The result of each check, and the checks left to the user.
  - The checks are those of the plan, and this stage's own for the goal and each requirement of the task that the plan has no check for.
- **`## Metrics`** (required)
  - How the run went, so that recurring problems point to what the conventions, the earlier documents or the pipeline lack.
  - **Build and test failures**: the number of failed builds and test runs, and their causes.

## Approach

- Decide the approach and the checks that the plan does not hold before making the change.
- Build and test after each step that affects the build, since the metrics count the failures.
- State the limits that users of the change can run into in the documentation, also those that the documents of the item mention only in passing, such as in a decision or as out of scope.

## Review criteria

- **Failed verification**: a check of the plan or of `3-execution.md` fails or was not done, or no check covers the goal or a requirement of the task.
- **Unmet requirement**: the change does not meet a requirement of the task.
- **Beyond the plan**: a part of the change that the task, the plan and the conventions do not call for. Without a plan, a part that the approach needs to reach the goal is not one.
- **Untested part**: a part of the new or fixed behavior can be removed without a test failing.
- **Undocumented limit**: the change has a limit that its users can run into and the documentation does not state.
