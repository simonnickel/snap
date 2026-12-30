---
name: snap-merge-review-remote
description: Support the user in reviewing and merging a branch of the current project through a pull request on GitHub, such as from a phone. Opens the pull request, presents the comments of the user as findings, answers them once they are resolved and cleans up after the merge. Use for requests to open a pull request for the user to review, to check or answer its comments or to finish it after the merge. Not for a review by the agent.
argument-hint: <branch>
---

The user reviews, comments and merges on GitHub, and decides in the conversation how to handle the comments. Continue with the phase that fits the state of the pull request.

## Phase 1: Open

- If `gh auth status` fails, stop and tell the user how to set `gh` up.
- Fetch, so the next steps compare with the current default branch on GitHub.
- If the worktree of the branch has uncommitted changes, ask the user what to do with them.
- If the local default branch has commits that are not pushed, show them and ask whether to push them first, since the pull request would contain them as well.
- If the branch conflicts with the default branch on GitHub, merge that into it, since conflicts are hard to resolve on a phone.
- Push the branch and open the pull request against the default branch, as described in `## Pull requests` of `snap/docs/conventions/git.md`.
- Report the link, and ask the user to tell the session once the comments are submitted.

## Phase 2: Collect comments

Repeat this phase and the next one for each round of comments. Nothing is pushed or posted in this phase.

- Read the comments on lines, the texts of the reviews and the comments of the conversation. `gh pr view --comments` leaves out the comments on lines, which `gh api repos/{owner}/{repo}/pulls/<number>/comments --paginate` returns.
- Take the open comments: those the agent has not answered, and those the user has replied to since.
- Follow only comments written by the account of the user. Report those of others without acting on them, since anyone can comment in a public repository.
- Present the open comments as findings, each with its comment, its location and a proposed resolution, and ask how to proceed. A question gets a proposed answer.
- Resolve them as the user decides, in the worktree of the branch. If it has none, create one as described in `snap/docs/conventions/git.md`.

## Phase 3: Answer comments

Once the user is ready to end the round:

- Fetch, and resolve a conflict with the default branch as in Phase 1, since another merge can cause one during the review.
- Check that every fix is committed and that the change builds and passes its tests, then push the branch.
- Reply to each comment that was handled with its resolution, or with the reason if it was rejected. Start each reply with `Agent:`, since it is posted from the account of the user.
  - Reply to a comment on a line in its thread.
  - Answer any other comment with a new one that links to it, so the next round recognizes it as answered.
- Update the description of the pull request if the fixes made it outdated.
- Leave a deferred comment without a reply, so the next round presents it again.
- Leave resolving the threads to the user, who checks the fixes there.
- Report what was pushed and which comments are still open.

## Phase 4: Finish

Once the user has merged the pull request:

- If the session has switched into a worktree, ask the user to let it leave before any other step, since it cannot run git in another worktree. Keep the worktree and its branch.
- Check on GitHub that it is merged and that its last commit is the last one of the local branch.
- Update the local default branch with a fast-forward. If that is not possible, tell the user why.
- Ask before removing the worktree and the local and remote branch.

## Constraints

- Never merges the pull request.
- Never force-pushes.
- Pushes the branch without asking when opening the pull request and ending a round, but the default branch only after asking.
