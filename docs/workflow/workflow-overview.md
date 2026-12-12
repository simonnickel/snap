# Workflow

How outstanding work in a repository moves from an idea to a finished change.

- The work lives in the TODO list in `docs/todo/` of each repository:
  - **`ideas.md`** — Rough ideas, one bullet each. The Task stage turns an idea into an item, or drops it.
  - **`<id>/`** — One item, with a short slug as its id, such as `error-handling`. It holds the document of each stage, and further documents as the work on the item needs them.
  - **`done/`** — Finished items, kept for reference.
- The workflow moves each item through [stages](#stages).

## Goals

- **Resumable** — The work can be continued from the documents alone, without the conversation that produced them.
- **Verifiable** — The result of each stage can be checked against the documents of the earlier stages.
- **Traceable** — The reasons behind the change can be followed from the task through the decisions.
- **Self-improving** — Knowledge gained while working flows back into the documentation of the repository.

## Stages

An item moves through the stages in order.

1. **Task** — Defines what to do and the context needed for it.
2. **Plan** — Decides how to reach the goal of the task.
3. **Implementation** — Makes and documents the change that the plan describes.
4. **Handover** — Hands the finished change over to the user, moves the item to `done/` and removes its mentions.

## Documents

Each stage writes a document named after its number and name, such as `2-plan.md` for the Plan stage, in the folder of the item. [`documents/`](documents/) holds the definition of each document under the same name, describing its content and review criteria. Read it before working on the stage.

### Shared sections

In addition to the sections of its definition, every document can add these sections after its own, in this order. It can also add further sections as it needs them.

- **`## Decisions`** (optional, not in `1-task.md`) — Each decision made in the stage, as described in [decisions.md](decisions.md).
- **`## Findings`** (optional) — The findings of each review, as described in [refinement-loop.md](refinement-loop.md#record), so that recurring problems point to what the documentation lacks.

### Shared review criteria

What a review checks in every document, in addition to the review criteria in its definition:

- A required section is missing.
- The document has an open question, other than one the item exists to answer.
- The document changes the task, such as its goal or requirements, unless it is `1-task.md`.
- The document cannot be understood without context it does not contain or reference.
- Parts of the document contradict each other or the documents of earlier stages.
- A decision worth recording, as described in [decisions.md](decisions.md), is missing from `## Decisions`, or its reason does not hold.
