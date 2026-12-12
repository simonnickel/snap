# Refinement Loop

A loop that improves an existing result, such as a document or a code change, until a review finds nothing more to change.

## Setup

Whoever runs the loop, such as a person, a skill or an instruction, sets up:

- **Review**: who reviews the result, and the criteria it reviews against.
- **Resolve**: who resolves the open findings.
- **Record**: where the findings are recorded, such as a section of a document.
- **Limit** (optional): the most iterations the loop runs. Without one, the limit is 6.
- **End** (optional): what happens with the result and its open findings once the loop ends. Without one, the open findings are presented to the user, who decides how to proceed.

## Iteration

If the record holds open findings when the loop starts, resolve answers them before the first review. Each iteration then runs:

1. **Review** the result and record the findings, even when the review finds nothing.
2. **Resolve** the findings, unless the loop ends.

Findings from another source, such as feedback of the user, are recorded like those of a review and resolved. Then the loop continues with a review, and the limit starts over.

## Rules

- **The record holds the state.** Each step reads the record before it acts. Nothing passes between the steps apart from the result and the record, so each step can run in a fresh context.

### Review

- **Is independent.** It runs in a context that did not make or resolve the result, so it does not share their assumptions.
- **Records a finding once.** It leaves out a finding that is still open, or that a resolution already covers or, where the result records decisions, a decision. It records the finding again, with the reason, only if its fix did not work or the reason of its resolution or decision does not hold.

### Resolve

- **Resolves every open finding.** It fixes the finding, rejects it with the reason or, where the result records decisions, records a decision. It decides itself where a finding leaves a choice.
- **Leaves open what only the user can resolve.** A finding that changes the goal of the result stays open, with the reason it needs the user, unless resolve can ask the user.

## End

The loop ends once one of these applies:

- The review finds nothing.
- Resolve left open a finding that only the user can resolve, and the next review has run, so the other resolutions are reviewed.
- Each finding of the review repeats a finding that was itself a repeat, so resolve had two tries at each without progress.
- The loop reaches its limit. The limit counts the iterations of the current loop, not those of an earlier loop in the record.

## Record

If the result was made for the loop, the record starts with who made it, as **Made by**, added by the step that made it. A result made again adds a new **Made by** line before the next review.

The record then holds one section per review. A new loop on the same record continues its numbering. The headings assume a record in a `##` section of a document, and shift with it.

- **`### Review <n>`** — The findings of one review and their resolution.
  - **Reviewed by**: who reviewed, or the other source of the findings, such as `user`, added by the review.
  - **Found**: a line on what the review found, or "nothing", added by the review.
  - **Resolved by**: who resolved the findings, added by resolve.
  - **Resolved**: a line on what resolving the findings changed, added by resolve, so it shows whether the iterations made progress.
  - **`#### <review>.<n> <Finding>`** — The id of the finding and a headline that names the problem, such as `2.1 Empty input is not handled`.
    - **Kind**: such as an unmet criterion, conventions, correctness or feedback.
    - **Location**: where it applies, such as a file and line or a section.
    - **Problem**: what is wrong and why, so that it can be resolved without the context it was found in.
    - **Suggestion**: how to resolve it.
    - **Repeats** (only for a finding recorded again): the id of the latest finding it repeats.
    - **Resolution**: open, until resolve records how it resolved the finding.

A person is recorded by name, or as `user`. An agent is recorded as its context, model and effort, such as `subagent general-purpose, claude-opus-5-5, effort unknown`:

- **Context**: the main session, or the subagent and its type. A step runs in the main session unless its prompt names a subagent.
- **Model**: the model ID the step ran on.
- **Effort**: the reasoning effort if the step knows it, otherwise `unknown`.
