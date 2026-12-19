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
  - What changed and how it reaches the goal, so the change can be followed without reading all of it.
- **`## Decisions to check`** (optional)
  - Each recorded decision with its question and choice, without its reason, grouped by the document it is recorded in.
- **`## Checks for the user`** (optional)
  - The checks the earlier stages left to the user.
- **`## Open findings`** (optional)
  - The findings the documents of earlier stages record as open, each with its id and stage.

## Approach

Nothing specific to this stage.

## Review criteria

- **Broken link**: a relative link in the item's folder is broken.
