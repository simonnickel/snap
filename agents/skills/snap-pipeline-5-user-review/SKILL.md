---
name: snap-pipeline-5-user-review
description: Support the user in reviewing the finished change of an item of the TODO list of the current project, as defined in the User Review stage of the pipeline. Records the problems the user finds and fixes those they want fixed. Use for requests to set up or do the user's own review of a pipeline run or of the finished change of an item. Not for a review by the agent.
argument-hint: <item-id>
---

The stage is defined in `snap/agents/workflow/pipeline/stages/5-user-review.md`. The user reviews in place of an agent, so this skill does not use `snap-pipeline-stage`.

## Phase 1: Set up

- Find the branch of the item, named as described in `snap-pipeline-branch`. If there are several, ask the user which one to review.
- Ask the user whether to set up a review worktree with `snap-merge-review-local`, given the branch, or to review in another way.
- Present `## Decisions to check`, `## Checks for the user` and `## Open findings` of `4-handover.md`.

## Phase 2: Review

For each problem the user finds in the change:

- Agree with the user on how to resolve it.
- Record it in `5-user-review.md` with its resolution, and commit both together on the item's branch. With a review worktree, follow `## Fixes` of `snap-merge-review-local`.

## Phase 3: Finish

- Once the user ends the review, record it as well if it found nothing.
- With a review worktree, finish as described in `snap-merge-review-local`.
- Report the findings and their resolutions.

## Constraints

- Does not merge or push.
