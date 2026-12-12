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

1. **[Task](1-task.md)** — What to do, in `task.md`.
2. **[Plan](2-plan.md)** — How to do it, in `plan.md`.
3. **[Implementation](3-implementation.md)** — The change, with its decisions in `implementation.md`.
4. **[Handover](4-handover.md)** — The handover of the change to the user, in `handover.md`. Once it is ready, the item moves to `done/` and its mentions are removed.

Each stage produces a document, described in its stage file. Read it before working on the stage.

- **Content** — The sections or parts the document is expected to contain, each marked as required or optional. Further sections can be added as the document needs them.
- **Blockers** — What keeps the document from being ready, in addition to the [shared blockers](#shared-blockers). The next stage starts only once none of them applies.

### Shared blockers

Apply to the document of every stage:

- A required section or part is missing.
- The document has an open question, other than one the item exists to answer.
- The document changes the task, such as its goal or requirements, unless it is `task.md`.
- The document cannot be understood without context it does not contain or reference.
- Parts of the document contradict each other or the documents of earlier stages.

### Decisions

A decision made after the Task stage is recorded in the `## Decisions` section of its stage's document.

- **Record** a decision someone else working on the item could reasonably have made differently, such as one that:
  - Changes behavior, public API or how the code is structured.
  - Adds a dependency.
  - Is hard to reverse.
  - Deviates from the plan or the conventions.
  - Rejects the option that looks obvious.
  - Accepts a limitation, such as a performance cost or an unsupported case.
- **Skip** a decision that:
  - Is already settled by the task, the plan or the conventions.
  - Affects only a local detail, such as the name of a private helper.
  - Follows common practice for the language or framework.
  - Is replaced by a later decision in the same stage.

A recorded decision has this format:

- **`### <Question>`** — The question the decision answers.
  - **Options**: the options considered, including a choice that a replaced decision made.
  - **Choice**: the option chosen.
  - **Reason**: why the choice beats the other options.

### Findings

Each stage runs a [refinement loop](refinement-loop.md) until a check of its document finds nothing more. The findings of each check or review, and the feedback of the user at an approval, are recorded in the `## Findings` section of the stage's document, as described in [refinement-loop.md](refinement-loop.md#record), so that recurring problems point to what the documentation lacks.
