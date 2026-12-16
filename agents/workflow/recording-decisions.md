# Recording Decisions

Which decisions are recorded, and how. The record is the place that holds them, such as a section of a document.

- **Record** a decision someone else doing the same work could reasonably have made differently, such as one that:
  - Changes behavior, public API or how the code is structured.
  - Adds a dependency.
  - Is hard to reverse.
  - Contradicts what the work is based on, such as a task or a plan, or deviates from the conventions.
  - Rejects the option that looks obvious.
  - Accepts a limitation, such as a performance cost or an unsupported case.
- **Skip** a decision that:
  - Is already settled by what the work is based on or by the conventions.
  - Affects only a local detail, such as the name of a private helper.
  - Follows common practice for the language or framework.
  - Is replaced by a later decision in the same record.

A recorded decision has this format. The heading assumes a record in a `##` section of a document, and shifts with it.

- **`### <Question>`** — The question the decision answers.
  - **Options**: the options considered, including a choice that a replaced decision made.
  - **Choice**: the option chosen.
  - **Reason**: why the choice beats the other options.
