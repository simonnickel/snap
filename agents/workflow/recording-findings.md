# Recording Findings

Which findings of a review are recorded, and how they and their resolutions are recorded.

## What to record

- **Record** every finding of the review that is not skipped below, including one of doubtful value.
- **Skip** a finding that:
  - Is already recorded and open.
  - Was rejected, unless its reason does not hold.
  - Is covered by a recorded decision, unless the reason of the decision does not hold.

## How to record

The record is the place that holds the findings. It has one section per review, numbered in the order of the reviews.

- **`## Review <n>`** — The findings of one review and their resolutions.
  - **Source** (only for findings from another source than a review): the source, such as `user`.
  - **Scope** (only for a review limited to a part): the part it covers, such as the changes of the latest resolve.
  - **Found**: the number of findings, or "nothing", added by the review.
  - **Resolved**: a summary of what resolving the findings changed, added once they are resolved, so it shows whether the reviews lead to progress.
  - **`### <review>.<n> <Finding>`** — The id of the finding and a headline that names the problem, such as `2.1 Empty input is not handled`.
    - **Kind**: the name of the review criterion it falls under, such as `correctness`.
    - **Location**: where it applies, such as a section of a document or a file and line of code.
    - **Repeats** (only for a finding recorded again): the id of the latest finding it repeats.
    - **Problem**: what is wrong or could be better and why, so that it can be resolved without the context it was found in.
    - **Suggestion**: how to resolve it.
    - **Doubt** (only for a finding of doubtful value): why the problem may not exist, or why its fix would bring little. A problem is not doubtful just because it is rare. State how rare it is in **Problem** instead.
    - **Resolution**: open, until the finding is resolved. Then:
      - Fixed, with the option chosen and how the fix differs from the suggestion, where either applies.
      - Rejected, with the reason, the TODO it was added to and where the problem is recorded as a limit, such as in `## Out of scope`, if any.
      - A finding alone is no reason to record a decision. If the resolution makes one that is [worth recording](recording-decisions.md) on its own, name its question here instead of the reason.
