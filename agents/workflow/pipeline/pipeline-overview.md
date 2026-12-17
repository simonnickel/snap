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
4. **Handover** — Finalize the item and present the finished change to the user.

## Documents

Each stage writes a document (such as `2-plan.md`) in the folder of the item. Its definition in [stage-documents/](stage-documents/) describes its content and review criteria. Read it before working on the stage. Further sections can be added where needed.

The result of each stage is reviewed against the review criteria of its definition and the [shared review criteria](#shared-review-criteria).

### Shared sections

Sections the document of any stage can contain.

- **`## Decisions`** (optional) — Each decision made in the stage, as described in [recording-decisions.md](../recording-decisions.md).
- **`## Findings`** (optional) — The findings of each review, as described in [recording-findings.md](../recording-findings.md), so that recurring problems point to what the documentation lacks.

### Shared review criteria

What a review checks in every document, in addition to the review criteria in its definition:

- **Missing section**: a required section is missing.
- **Open question**: the document has an open question, other than one the item exists to answer.
- **Contradicts earlier stage**: the document contradicts the documents of earlier stages, and no decision records why.
- **Missing decision**: a decision worth recording, as described in [recording-decisions.md](../recording-decisions.md), is missing from `## Decisions`.
- **Weak reason**: the reason of a recorded decision does not hold.
