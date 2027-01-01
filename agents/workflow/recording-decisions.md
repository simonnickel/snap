# Recording Decisions

When decisions are made, which ones are recorded and how.

## When to decide

- Make a decision when the work first needs the answer, not earlier, such as in the stage that depends on it.
- Until then, leave the question out instead of listing it as open.

## What to record

- **Record** a decision the user may want to change or later work has to know, which is one that:
  - Was made by the user.
  - Chooses between clearly different solutions.
  - Contradicts what the work is based on, such as a task or a plan, or deviates from the conventions.
  - Accepts a limitation that users of the result can run into.
  - Is hard to reverse, such as a public API or a dependency.
- **Skip** every other decision, since the result shows it, and one that an earlier record already holds.

## How to record

The record is the place that holds the decisions that currently apply.

The heading assumes a record in a `##` section of a document, and shifts with it.

- **`### <Question>`** — The question the decision answers.
  - **Source** (only for a decision the agent did not make): who made it, such as `user`.
  - **Overrides** (only for a question already decided in an earlier record, such as the document of an earlier stage): the earlier decision and its record.
  - **Options**: the options considered, each starting with a letter.
  - **Choice**: the letter of the option chosen.
  - **Reason**: why the choice beats the other options, especially a simpler one.
