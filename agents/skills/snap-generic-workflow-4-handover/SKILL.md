---
name: snap-generic-workflow-4-handover
description: Hand over the finished change of an item of the TODO list of the current project to the user, as described in the Handover stage of the workflow. Writes 4-handover.md and moves the item to done/. Use for requests to hand over or finish an item of the TODO list.
argument-hint: <item-id> [start-commit]
---

## Change

The change is the commits since the start commit and the uncommitted changes. Without a start commit, the commits since the current branch diverged from the default branch.

## Phase 1: Gather context

- Read `workflow-overview.md` and `documents/4-handover.md`.
- Read every document of the item and the change.
- If `4-handover.md` exists, read the open findings in its `## Findings`.

## Phase 2: Analyze

- Summarize what changed and how it reaches the goal.
- Select the recorded decisions the user is most likely to question, such as one that rejects the obvious option, accepts a limitation or is hard to reverse.
- Collect the findings the documents of earlier stages record as open.
- Summarize the agents of the steps of earlier stages, from their `## Findings`.

## Phase 3: Write

- Write `4-handover.md` as described in `documents/4-handover.md`.
- Resolve the open findings of `4-handover.md` itself, and record the agent of this step, their resolution and what resolving the findings changed in its `## Findings`, as described in `refinement-loop.md`.

## Phase 4: Finish

The finish asks for no approval. A run that requires one asks before the finish. The open findings of earlier stages stay recorded as they are.

- Remove the mentions of the item, such as `TODO-<id>` comments and the lines of other items that wait for it.
- Move the item's folder to `done/` and fix the relative links it contains.
- Add the row of the Handover stage to `## Agents`, from the `## Findings` of `4-handover.md`.
- Commit `4-handover.md`, the move and the removed mentions together.
- Present the summary, the decisions to check and the open findings, and the branch the user continues on.

## Constraints

- Does not merge, push or clean up the branch.
