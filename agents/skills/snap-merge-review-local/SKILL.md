---
name: snap-merge-review-local
description: Support the user in reviewing a branch of the current project on this machine before merging it. Sets the branch up so the user can stage the parts of its change they have reviewed in a Git client, and commits the fixes agreed in the conversation on the branch. Use for requests to set up a merge review or to prepare a branch for the user to review, unless they ask for a pull request or a review from another device. Not for a review by the agent.
argument-hint: <branch>
---

The user reviews the change in a worktree of its own, the review worktree, between the two phases. Fixes are discussed in the conversation.

## Fixes

A fix of the branch that the user agrees to during the review goes to both worktrees:

- Apply it in the review worktree and leave it unstaged, so the user sees it there.
- Make the same change in the worktree of the branch and commit it there without asking.
- Do not amend a commit from before the review, even where `### Amending` of `snap/docs/conventions/git.md` would, so the history keeps the reviewed change apart from the fixes of the review.
  - A commit from before the review is one the branch had when the review worktree was created. The oldest entry of the reflog of the review worktree names it.
  - If that commit is no longer on the branch, such as after a rebase, every commit the branch had at the rebase counts as from before the review.
- Check that the files of the review worktree match the branch. If they differ through an edit of the user, ask whether to commit it as well.

A fix outside the scope of the branch is a change of its own. Ask whether to commit it on the default branch instead, where it takes effect without waiting for the merge.

## Phase 1: Set up

- If the session has switched into a worktree, ask the user to let it leave before any other step, since it cannot run git in another worktree. Keep the worktree and its branch.
- If the review worktree exists, continue the review in it and skip the rest of this phase, since resetting it would lose what is staged.
- Take the start commit of the change from the conversation, or else the commit where the branch diverged from the default branch.
- If the branch has no worktree, create one as described in `snap/docs/conventions/git.md`. The fixes are committed there.
- Create the review worktree, a detached worktree of the branch in `.worktrees/<branch>-review` of the main worktree.
- In the review worktree, run `git reset -N <start commit>`, so the whole change is unstaged and new files show as a diff.
- Check that nothing is staged and that the files match the branch.
- Report the path of the review worktree to open in the Git client, that staging marks a part as reviewed and that nothing is committed there. Name the worktree of the branch as the place the fixes are committed.

## Phase 2: Finish

- Once the user ends the review, check for a last time that the files match the branch.
- Ask before removing the review worktree, since what is staged is lost with it.

## Constraints

- Never changes what is staged in the review worktree.
- Does not merge or push.
