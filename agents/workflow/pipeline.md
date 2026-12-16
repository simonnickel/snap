# Pipeline

The pipeline defines how to move an item of the TODO list from an idea to a finished change.

## Goals

- **Resumable** — The work can be continued from the documents alone.
- **Verifiable** — The result of each stage can be checked against the documents of the earlier stages.
- **Traceable** — Decisions are recorded with their reasons.
- **Self-improving** — Knowledge gained while working flows back into the documentation.

## Stages

An item moves through the stages in order.

1. **Task** — Define what to do and the necessary context.
2. **Plan** — Decide how to reach the goal of the task.
3. **Implementation** — Make and document the change that the plan describes.
4. **Handover** — Clean up and present the finished change to the user.

## Documents

Each stage writes a document (such as `2-plan.md`) in the folder of the item. Its definition in [`pipeline/documents/`](pipeline/documents/) describes the content and review criteria. Read it before working on the stage. Further sections can be added where needed.

### Shared sections

Additional sections for each stage.

- **`## Decisions`** (optional, not in `1-task.md`) — Each decision made in the stage, as described in [pipeline/decisions.md](pipeline/decisions.md).
- **`## Findings`** (optional) — The findings of each review, as described in [review-findings.md](review-findings.md#record), so that recurring problems point to what the documentation lacks.

### Shared review criteria

What a review checks in every document, in addition to the review criteria in its definition:

- **Missing section**: a required section is missing.
- **Open question**: the document has an open question, other than one the item exists to answer.
- **Missing context**: the document cannot be understood without context it does not contain or reference.
- **Self-contradiction**: parts of the document contradict each other.
- **Contradicts earlier stage**: the document contradicts the documents of earlier stages, and no decision records why.
- **Missing decision**: a decision worth recording, as described in [pipeline/decisions.md](pipeline/decisions.md), is missing from `## Decisions`, or its reason does not hold.
