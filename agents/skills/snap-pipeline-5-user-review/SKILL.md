---
name: snap-pipeline-5-user-review
description: Support the user in reviewing the finished change of an item of the TODO list of the current project, as defined in the User Review stage of the pipeline. Records the problems the user finds and fixes those they want fixed. Use for requests to set up or do the user's own review of a pipeline run or of the finished change of an item. Not for a review by the agent.
argument-hint: <item-id>
---

The stage is defined in `snap/agents/workflow/pipeline/stages/5-user-review.md`. The user reviews in place of an agent, so this skill does not use `snap-pipeline-stage`.

## Phase 1: Set up

- Find the branch of the item, named as described in `snap-pipeline-branch`. If there are several, ask the user which one to review.
- Ask the user whether to review the branch in one of these ways or in another one:
  - **Review worktree**: set up with `snap-merge-review-local`, to review in a Git client on this machine.
  - **Pull request**: opened with `snap-merge-review-remote`, to review on GitHub from any device.
- Present `## Decisions to check`, `## Checks for the user` and `## Open findings` of `4-handover.md`.
- With a pull request, ask the user to end the review in the session before merging, so the merge contains its record.

## Phase 2: Review

For each problem the user finds in the change:

- Agree with the user on how to resolve it.
- Record it in `5-user-review.md` with its resolution, and commit both together on the item's branch.
  - With a review worktree, follow `## Fixes` of `snap-merge-review-local`.
  - With a pull request, follow the phases of `snap-merge-review-remote` that collect and answer comments. Each round is a review of its own in `5-user-review.md`, committed before the round is pushed.

## Phase 3: Finish

- Once the user ends the review, record it as well if it found nothing. With a pull request, end it as a last round, which pushes the record, and tell the user that the pull request can be merged.
- Report the findings and their resolutions.
- With a review worktree or a pull request, finish as described in the skill that set it up.

## Constraints

- Does not merge, and pushes only as described in `snap-merge-review-remote`.
