---
name: snap-merge-review-local
description: Support the user in reviewing a branch of the current project on this machine before merging it. Sets the branch up so the user can stage the parts of its change they have reviewed in a Git client, and commits the fixes agreed in the conversation on the branch. Use for requests to set up a merge review or to prepare a branch for the user to review, unless they ask for a pull request or a review from another device. Not for a review by the agent.
argument-hint: <branch>
---

The user reviews the change in a worktree of its own, the review worktree. Fixes are discussed in the conversation.

## Phase 1: Set up

- If the session has switched into a worktree, ask the user to let it leave before any other step, since it cannot run git in another worktree. Keep the worktree and its branch.
- If the review worktree exists, continue the review in it and skip the rest of this phase, since resetting it would lose what is staged.
- Check that the branch is checked out, so fixes can be committed there, and has no uncommitted changes, which the review would miss. Otherwise, ask the user how to proceed.
- Create the review worktree, a detached worktree of the branch in `.worktrees/<branch>-review` of the main worktree.
- In the review worktree, run `git reset -N <commit>` with the commit where the branch diverged from the default branch, so the whole change is unstaged and new files show as a diff.
- Report the path of the review worktree to open in the Git client, that staging marks a part as reviewed and that nothing is committed there.

## Phase 2: Review

For each fix the user agrees to:

- If the user has edited files in the review worktree, ask whether to commit the edits as well, since updating the files overwrites them.
- Commit the fix where the branch is checked out, without asking and without amending, so the reviewed change stays apart from the fixes.

After each commit on the branch, also one without a fix, run `git restore --source=<branch> --worktree .` in the root of the review worktree. It updates the files and leaves what is staged as it is.

A fix outside the scope of the branch is a change of its own. Ask whether to commit it on the default branch instead, where it takes effect without waiting for the merge.

## Phase 3: Finish

- Once the user ends the review, ask whether to commit edits of the user that are only in the review worktree.
- Ask before removing the review worktree, since what is staged is lost with it.

## Constraints

- Never changes what is staged in the review worktree.
- Does not merge or push.
