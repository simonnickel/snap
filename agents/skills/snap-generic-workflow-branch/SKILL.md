---
name: snap-generic-workflow-branch
description: Set up the branch and the worktree an item of the TODO list of the current project is worked on in. Use for requests to start work on an item of the TODO list in its own branch or worktree.
argument-hint: <item-id> [idea | task description]
---

## Naming

- **Branch**: `<type>/<id>`, such as `feature/error-handling`, with `<type>` as described in `git.md`.
  - The branch shows that the item is in progress.
  - Another branch for an item in progress adds a suffix that describes how it differs, such as `feature/error-handling-typed-throws`.
- **Worktree**: as described in `git.md`, such as `.worktrees/feature/error-handling-typed-throws`.
  - Each branch has a worktree of its own, so parallel work on items doesn't share a working tree.

## Phase 1: Gather context

- Read the item's `task.md`, or the idea or task description of a new item, and choose the `<type>` that fits its goal.
- Note the current branch as the start branch.
- List the local and remote branches of the item, of any type, with or without suffix.
- Determine whether the item's folder has uncommitted changes.

## Phase 2: Create

- Choose the branch name and the worktree path, as described in [Naming](#naming).
- If the project does not ignore `.worktrees/`, as described in `git.md`, warn that the main worktree would list the new worktree as untracked.
- Create the branch and its worktree from the start branch with `git worktree add -b <branch> <path>`.
- Move the uncommitted changes of the item's folder from the main worktree into the new worktree, uncommitted.

## Phase 3: Report

- Report the branch, the path of the worktree, the start branch and the start commit, which is the commit the branch starts from.

## Constraints

- Never reuses or changes an existing branch or worktree.
- Does not push. Every worktree of the clone sees the branch right away. Another clone sees it once pushed.
