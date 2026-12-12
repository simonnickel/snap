# 4-handover.md

Hands the finished change over to the user.

## Content

- **`## Summary`** (required)
  - What changed and how it reaches the goal, so the change can be followed without reading all of it.
- **`## Decisions to check`** (optional)
  - The recorded decisions the user is most likely to question.
- **`## Agents`** (required)
  - The last section, after the shared sections, so that it summarizes the agents of every stage in one place.
  - The agents of the steps of every stage, including the Handover stage, summarized from their `## Findings` in a table with one row per stage:
    - **Stage**: such as `Plan`.
    - **Reviews**: the number of reviews in the stage's `## Findings`.
    - **Make**, **Review**, **Resolve**: each distinct agent of the step, as recorded in the stage's `## Findings`.
  - The row of the Handover stage is added at the finish, once its refinement loop has ended.
  - A step without a recorded line is marked as `not recorded`, such as one that ran before the lines existed.

## Review criteria

- None beyond the shared review criteria.
