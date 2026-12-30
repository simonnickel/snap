# Git

## Commits

- A commit covers one change. Unrelated changes go into separate commits.
- The message describes the end state of the diff, not the steps that led to it.

### Headline

- Uses imperative mood.
- Stays under 72 characters.
- Describes the goal, not the operation.

### Body

- Explains the motivation: the problem, constraints or tradeoffs.
- Does not restate what the diff shows.
- Is left out when the headline is enough.
- Uses a list for several points.

### Amending

- A fix to an unpushed commit, such as one for a finding of a review, amends the commit it belongs to.
- A fix gets a commit of its own when it is a change of its own, or when the commit it belongs to is already pushed.
- To amend a commit that is not the last one, commit the fix with `git commit --fixup=<commit>`, then squash it with `GIT_SEQUENCE_EDITOR=true git rebase -i --autosquash <commit>~1`.

## Branches

- Named `<type>/<short-kebab-description>`, such as `refactor/docs-update`.
- `<type>` is `feature`, `fix` or `refactor`, unless a skill names its branches otherwise.

## Pull requests

- The title follows the rules for the headline of a commit.
- The description lets a reader follow the change without having seen the work on it:
  - What changed and why.
  - What the reader should check, such as a decision to confirm or a check the author could not do.
  - What is still open.
- The description matches the current state of the diff, also after later commits.
- A link to a file of the repository is a full URL at a pushed commit, so it still works once the branch is deleted.

## Worktrees

- A worktree lives in `.worktrees/<branch>` in the root of the main worktree, such as `.worktrees/refactor/docs-update`.
- A project ignores `.worktrees/` in its `.gitignore`.
