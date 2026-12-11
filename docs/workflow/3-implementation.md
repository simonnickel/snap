# implementation.md

Accompanies the change that the plan describes, with the decisions made while making it and how the run went.

## Content

- **`## Decisions`** (optional)
  - Each decision made while implementing, as described in [workflow-overview.md](workflow-overview.md#decisions).
- **`## Metrics`** (required)
  - How the run went, so that recurring problems point to what the conventions, the plan or the workflow lack.
  - **Review rounds**: the number of rounds of implementation and review until no finding was left.
  - **Findings**: the number of findings per round, grouped by kind, such as conventions or correctness, and how each was resolved: fixed, recorded as a decision or rejected.
  - **Build and test failures**: the number of failed builds and test runs, and their causes.
  - **Plan deviations**: the number of steps that were changed, added or left out.

## Blockers

- The change does not build, or builds with warnings.
- A test fails.
- A check from the plan's `## Verification` fails or was not done.
- A requirement of the task is not met.
- The change deviates from the plan or the conventions, such as a step that is not implemented, and no decision records why.
- A decision worth recording is missing, or its reason does not hold.
- A fixed bug has no test that reproduces it, and no decision records why.
- Documentation the change affects is outdated.
