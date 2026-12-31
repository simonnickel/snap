# User Review

Lets the user check the finished change before it is merged, in any way they like.

## Input

- The finished change and `4-handover.md`, once the Handover stage has ended.

## Output

- `5-user-review.md` is written in the folder of the item, as described in [Document](#document).
- The problems the user wants fixed are fixed on the item's branch.

### Document

- **`## Review <n>`** (required)
  - The problems found in the change, as described in [recording-findings.md](../../recording-findings.md), with the source, such as `user`.
  - A review that finds nothing is recorded as well, so the item can be told apart from one without a user review.
  - A review done in rounds, such as in a pull request, has a section for each round.

## Approach

- The agent writes the document while the user reviews.
- The findings stay out of the findings files of the other stages. Those show how the run worked, this document shows how good its result is.
