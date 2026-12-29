# Recording Decisions

Which decisions are recorded, and how.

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

The record is the place that holds the decisions that currently apply.

The heading assumes a record in a `##` section of a document, and shifts with it.

- **`### <Question>`** — The question the decision answers.
  - **Source** (only for a decision the agent did not make): who made it, such as `user`.
  - **Overrides** (only for a question already decided in an earlier record, such as the document of an earlier stage): the earlier decision and its record.
  - **Options**: the options considered, each starting with a letter.
  - **Choice**: the letter of the option chosen.
  - **Reason**: why the choice beats the other options, especially a simpler one.
