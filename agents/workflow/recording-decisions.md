# Recording Decisions

Which decisions are recorded, and how. The record is the place that holds them, such as a section of a document.

## What to record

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

## How to record

The record holds the decisions that currently apply. A decision that replaces another one in the same record takes its place, and lists the replaced choice in its options.

The heading assumes a record in a `##` section of a document, and shifts with it.

- **`### <Question>`** — The question the decision answers.
  - **Source** (only for a decision the agent did not make): who made it, such as `user`.
  - **Options**: the options considered.
  - **Choice**: the option chosen.
  - **Reason**: why the choice beats the other options.
