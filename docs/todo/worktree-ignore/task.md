# Worktree Ignore

## Goal

- Every package of the suite ignores `.worktrees/`, as described in `git.md`.

## Motivation

- Without it, the main worktree lists a worktree as untracked, and `git add -A` adds it as an embedded repository.

## Requirements

- `snap-template` ignores it, so a new package starts with it.

## References

- [git.md](../../conventions/git.md)
