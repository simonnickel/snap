# Recording Findings

Which findings of a review are recorded, and how they and their resolutions are recorded. The record is the place that holds them.

## What to record

- **Record** every finding of the review that is not skipped below, including one of doubtful value.
- **Skip** a finding that:
  - Is already recorded and open.
  - Was rejected, unless its reason does not hold.
  - Is covered by a recorded decision, unless the reason of the decision does not hold.

## How to record

The record holds one section per review, numbered across all reviews on the same record. The headings assume a record in a `##` section of a document, and shift with it.

- **`### Review <n>`** — The findings of one review and their resolution.
  - **Source** (only for findings from another source than a review): the source, such as `user`.
  - **Found**: a summary of what the review found, or "nothing", added by the review.
  - **Resolved**: a summary of what resolving the findings changed, added once they are resolved, so it shows whether the reviews lead to progress.
  - **`#### <review>.<n> <Finding>`** — The id of the finding and a headline that names the problem, such as `2.1 Empty input is not handled`.
    - **Kind**: the name of the review criterion it falls under, such as `correctness`.
    - **Location**: where it applies, such as a file and line or a section.
    - **Problem**: what is wrong or could be better and why, so that it can be resolved without the context it was found in.
    - **Suggestion**: how to resolve it.
    - **Repeats** (only for a finding recorded again): the id of the latest finding it repeats.
    - **Resolution**: open, until the finding is resolved. Then fixed, or rejected with the reason.
      - A finding alone is no reason to record a decision. If the resolution makes one that is [worth recording](recording-decisions.md) on its own, name its question here instead of the reason.
