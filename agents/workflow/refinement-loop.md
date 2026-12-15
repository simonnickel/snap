# Refinement Loop

A loop that improves an existing result, such as a document or a code change, by alternating two steps: a review finds problems without changing the result, and resolve answers them. It ends when a review finds nothing new or a limit is reached. The setup defines what the loop refines and against which criteria.

## Setup

Whoever runs the loop, such as a person, a skill or an instruction, sets up:

- **Review**: who reviews the result, and the criteria it reviews against.
- **Resolve**: who resolves the open findings.
- **Record**: where the findings are recorded, such as a section of a document.
- **Limit** (optional): the most iterations the loop runs, 3 by default.
- **End** (optional): what happens with the result and its open findings once the loop ends. Without one, the open findings are presented to the user, who decides how to proceed.

## Iteration

If the record holds open findings when the loop starts, resolve answers them before the first review. Each iteration then runs:

1. **Review** the result and record the findings, even when the review finds nothing.
2. **Resolve** the findings, unless the review finds nothing new.

Findings from another source, such as feedback of the user, are recorded like those of a review and resolved. Then the loop continues with a review, and the limit starts over.

## Rules

- **The record holds the state.** Each step reads the record before it acts. Nothing passes between the steps apart from the result and the record, so each step can run in a fresh context.

### Review

- **Is independent.** It runs in a context that did not make or resolve the result, so it does not share their assumptions.
- **Records a finding once.** It leaves out a finding that is still open, or that a resolution already covers or, where the result records decisions, a decision. It records the finding again, with the reason, only if its fix did not work or the reason of its resolution or decision does not hold.

### Resolve

- **Resolves every open finding.** It fixes the finding, rejects it with the reason or, where the result records decisions, records a decision. It decides itself where a finding leaves a choice.
- **Keeps a finding outside the result.** A finding that applies to something outside the result is rejected as out of scope and recorded where outstanding work is kept, such as the TODO list.

## End

The loop ends once a review finds nothing new, or once it has run as many iterations as its limit.

Nothing new means no findings, or only repeats of the previous review's findings.

## Record

The record holds one section per review. A new loop on the same record continues its numbering, but starts its own limit. The headings assume a record in a `##` section of a document, and shift with it.

- **`### Review <n>`** — The findings of one review and their resolution.
  - **Source** (only for findings from another source than a review): the source, such as `user`.
  - **Found**: a line on what the review found, or "nothing", added by the review.
  - **Resolved**: a line on what resolving the findings changed, added by resolve, so it shows whether the iterations made progress.
  - **`#### <review>.<n> <Finding>`** — The id of the finding and a headline that names the problem, such as `2.1 Empty input is not handled`.
    - **Kind**: the name of the review criterion it fails, such as `correctness`.
    - **Location**: where it applies, such as a file and line or a section.
    - **Problem**: what is wrong and why, so that it can be resolved without the context it was found in.
    - **Suggestion**: how to resolve it.
    - **Repeats** (only for a finding recorded again): the id of the latest finding it repeats.
    - **Resolution**: open, until resolve records how it resolved the finding.
