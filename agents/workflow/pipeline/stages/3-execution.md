# Execution

Makes the change that the plan describes.

## Input

- `2-plan.md` and the item's branch.

## Output

- The change the plan describes, in commits on the item's branch.
- `3-execution.md` is written in the folder of the item, as described in [Document](#document).

### Document

Accompanies the change, with how it was verified, the decisions made while making it and how the run went.

- **`## Verification`** (required)
  - The result of each check of the plan's `## Verification`, and the checks left to the user.
- **`## Metrics`** (required)
  - How the run went, so that recurring problems point to what the conventions, the plan or the pipeline lack.
  - **Build and test failures**: the number of failed builds and test runs, and their causes.

## Approach

- Build and test after each step that affects the build, since the metrics count the failures.
- State the limits that users of the change can run into in the documentation, also those that the task and the plan mention only in passing, such as in a decision or as out of scope.

## Review criteria

- **Failed verification**: a check of the plan's `## Verification` fails or was not done.
- **Unmet requirement**: the change does not meet a requirement of the task.
- **Beyond the plan**: a part of the change that the task, the plan and the conventions do not call for.
- **Untested part**: a part of the new or fixed behavior can be removed without a test failing.
- **Undocumented limit**: the change has a limit that its users can run into and the documentation does not state.
