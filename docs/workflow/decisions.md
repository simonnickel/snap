# Decisions

Which decisions are recorded in the `## Decisions` section of a stage's document, and how.

- **Record** a decision someone else working on the item could reasonably have made differently, such as one that:
  - Changes behavior, public API or how the code is structured.
  - Adds a dependency.
  - Is hard to reverse.
  - Contradicts the outcome of an earlier stage, such as the task or the plan, or deviates from the conventions.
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
