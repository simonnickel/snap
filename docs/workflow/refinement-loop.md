# Refinement Loop

A loop that improves any kind of result until a check finds nothing more to change.

## Binding

A skill that runs the loop binds it:

- **Make**: the step that creates the result, such as a skill or an instruction. Without it, the loop refines an existing result.
- **Check**: the step that finds problems in the result, and the criteria it checks against.
- **Resolve**: the step that resolves the open findings.
- **Context**: where each step runs, such as the main session or a subagent.
- **Record**: where the findings are recorded, such as a section of a document.
- **Limit**: the most iterations the loop runs.
- **End**: what happens with the result and the open findings once the loop ends.

Check, resolve, context and record are required. Limit and end have defaults below.

## Iteration

The loop starts with make, if the binding has it. If the record holds open findings, resolve answers them before the first check. Each iteration then runs:

1. Check the result and record the findings as a new iteration, even when the check finds nothing.
2. Resolve the findings, unless the loop ends.

Findings from another source, such as feedback of the user, are recorded as a new iteration and resolved. Then the loop continues with a check, and the limit starts over.

## Rules

- **The record holds the state.** Each step reads the record before it acts. Nothing passes between the steps apart from the result and the record, so each step can run in a fresh context.
- **The check is independent.** It runs in a context that did not make or resolve the result, so it does not share their assumptions. Make and resolve can share a context.
- **A recorded finding is not recorded again.** The check leaves out a finding that is still open, or that a resolution or a decision already covers. It records the finding again, with the reason, only if its fix did not work or the reason of its resolution or decision does not hold.
- **Resolve closes every finding.** Whenever resolve runs, it records a resolution for each open finding, and decides itself where the finding leaves a choice. A finding that only the user can resolve, such as one that changes the goal of the result, stops the loop, unless resolve can ask the user.

## End

The loop ends once one of these applies:

- The check finds nothing.
- Resolve stops at a finding that only the user can resolve.
- Each finding of the check repeats a finding that is itself a repeat, so resolve had a second try at each and the iterations make no progress.
- The loop reaches its limit. Without one in the binding, the limit is 6 iterations. The limit counts the iterations of the current loop, not those of an earlier loop in the record.

Without an end in the binding, the open findings are presented to the user, who decides how to proceed.

## Record

The record holds one section per iteration. A new loop on the same record continues its numbering.

The agent of a step is recorded as its context, model and effort, such as `subagent general-purpose, claude-opus-5-5, effort unknown`:

- **Context**: the main session, or the subagent and its type. A step runs in the main session unless its prompt names a subagent.
- **Model**: the model ID the step ran on.
- **Effort**: the reasoning effort if the step knows it, otherwise `unknown`.

- **`### Iteration <n>`** — The findings of one iteration and their resolution.
  - **Made by** (only in the first iteration of a loop with make): the agent of make, added by make, which starts the iteration.
  - **Checked by**: the agent of the check, added by the check.
  - **Found**: a line on what the iteration found, or "nothing", added by the step that records the findings.
  - **Resolved by**: the agent of resolve, added by resolve.
  - **Resolved**: a line on what resolving the findings changed, added by resolve, so it shows whether the iterations made progress.
  - **`#### <iteration>.<n> <Finding>`** — The id of the finding and a headline that names the problem, such as `2.1 Empty input is not handled`.
    - **Kind**: such as a blocker, conventions, correctness or feedback.
    - **Location**: where it applies, such as a file and line or a section.
    - **Problem**: what is wrong and why, so that it can be resolved without the context it was found in.
    - **Suggestion**: how to resolve it.
    - **Repeats** (only for a finding recorded again): the id of the latest finding it repeats.
    - **Resolution**: open, until resolve records how: fixed, rejected with the reason or, where the result records decisions, recorded as a decision with the decision's question. A finding that stopped the loop stays open, with the reason it needs the user.
