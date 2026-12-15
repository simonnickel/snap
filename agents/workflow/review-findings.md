# Review Findings

How the findings of a review and their resolutions are recorded. The record is the place that holds them.

## Record

A finding is recorded once. A review leaves out a finding that is still open, or that a resolution or a recorded decision already covers. It records the finding again, with the reason, only if its fix did not work or the reason of its resolution or decision does not hold.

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
    - **Resolution**: open, until the finding is resolved. Then fixed, rejected with the reason or, where decisions are recorded, recorded as a decision.
