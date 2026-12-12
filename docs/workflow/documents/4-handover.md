# 4-handover.md

Hands the finished change over to the user.

## Content

- **`## Summary`** (required)
  - What changed and how it reaches the goal, so the change can be followed without reading all of it.
- **`## Decisions to check`** (optional)
  - The recorded decisions the user is most likely to question.
- **`## Agents`** (required)
  - The last section, after the shared sections, so that it summarizes the agents of every stage in one place.
  - Added once the refinement loop of the Handover stage has ended, so that it includes the agents of that stage. A review neither expects nor checks it.
  - The agents of the steps of every stage, summarized from their `## Findings` in a table with one row per stage:
    - **Stage**: such as `Plan`.
    - **Reviews**: the number of reviews in the stage's `## Findings`.
    - **Make**, **Review**, **Resolve**: who ran the step, as recorded in the stage's `## Findings`.
  - A step without a recorded line is marked as `not recorded`, such as one that ran before the lines existed.

## Review criteria

- A mention of the item remains, such as a `TODO-<id>` comment or a line of another item that waits for it.
- The item's folder is not in `done/`, or a relative link in it is broken.
