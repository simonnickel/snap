# Execution Findings: Optional Stages

## Review 1

- **Found**: 1 (correctness)
- **Resolved**: The Execution stage decides whatever the plan does not hold, so the same rule covers a skipped, an unfinished and a complete plan.

### 1.1 A kept plan without checks leaves the Execution stage without a verification

- **Kind**: correctness
- **Location**: `agents/workflow/pipeline/stages/3-execution.md`, `## Input`, `### Document` and **Failed verification**, together with `### Skipped stage` of `agents/workflow/pipeline/pipeline-overview.md`
- **Problem**: A document that already exists stays when the level skips the Plan stage, "even if it is unfinished", and the later stages use it like the result of the stage. Such a plan was not reviewed by the stage, so it can lack `## Verification` or cover only some requirements, such as the draft of an interrupted run or a plan made with `snap-create-plan`, which requires no such section. `3-execution.md` ties its own checks only to "without a plan", and there is no plan only if `2-plan.md` says that the stage was skipped. With a kept plan, the checks are "those of the plan's `## Verification`", which can be none, and **Failed verification** does not flag a requirement that no check covers. The task requires that what is missing from a stage that was left out, such as how the result is verified, is still decided and recorded.
- **Suggestion**: Tie the stage's own approach and checks to what the plan lacks instead of to a missing plan, such as "What the plan does not hold, or everything without one, this stage decides itself", and let **Failed verification** flag an uncovered requirement in both cases.
- **Doubt**: The case is rare. The rule in `### Working on a stage`, that a stage decides what it needs from a skipped stage, can be read to cover it, and **Unmet requirement** still checks the change against the task. The plan accepts that a kept plan can be unfinished, but not what this means for the checks.
- **Resolution**: Fixed as suggested. The approach and the checks of `3-execution.md` follow from what the plan lacks, and **Failed verification** flags a goal or a requirement without a check in every case. `snap-pipeline-review` does the checks of both documents.

## Review 2

- **Scope**: the changes of the resolve of review 1 and how they fit the rest of the stage's output
- **Found**: nothing
