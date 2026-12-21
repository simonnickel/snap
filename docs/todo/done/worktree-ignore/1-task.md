# Worktree Ignore

## Goal

- Every package of the suite ignores `.worktrees/`, as described in `git.md`.

## Motivation

- Without it, the main worktree lists a worktree as untracked, and `git add -A` adds it as an embedded repository.

## References

- [git.md](../../../conventions/git.md)
