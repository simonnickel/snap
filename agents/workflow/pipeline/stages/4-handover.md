# Handover

Finalizes the item and hands the finished change over to the user.

## Input

- The documents of the earlier stages and the change.

## Output

- No mention of the item remains, such as a `TODO-<id>` comment or a line of another item that waits for it.
- The item's folder is in `done/`.
- `4-handover.md` is written in the folder of the item, as described in [Document](#document).

### Document

- **`## Summary`** (required)
  - Why the change was made, what changed and how it reaches the goal, so the change can be followed without reading all of it.
  - If the change reverses behavior that the documentation or a test describes as intended: what the behavior was and what it is now.
- **`## Decisions to check`** (optional)
  - Each recorded decision with its question and the text of the chosen option, without its reason, grouped by the document it is recorded in.
- **`## Checks for the user`** (optional)
  - The checks the earlier stages left to the user, each with what to do and what to expect.
- **`## Open findings`** (optional)
  - The findings the documents of earlier stages record as open, each with its id and stage.
- **`## Learnings`** (optional)
  - What the run shows the documentation, the conventions or the pipeline lack, each with its evidence and the file it would change.

## Approach

- Look for learnings in the findings files, `## Metrics` of `3-execution.md` and `metrics.md`, such as a finding an earlier stage should have caught or a problem that recurs.
- Only recommend a learning, without applying it or adding it to the TODO list, since a single run is weak evidence and the learning may belong to another repository.

## Review criteria

- **Broken link**: a relative link in the item's folder is broken.
- **Unsupported learning**: the run does not show the problem, or a rule or an idea already covers it.
- **Inaccurate summary**: a statement of `## Summary` does not match the change or the documents of the earlier stages.
