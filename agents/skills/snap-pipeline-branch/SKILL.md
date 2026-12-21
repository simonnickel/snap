---
name: snap-pipeline-branch
description: Set up the branch and the worktree an item of the TODO list of the current project is worked on in. Use for requests to set up the branch and the worktree of an item.
argument-hint: <item-id>
---

## Naming

- **Branch**: `pipeline/<id>`, such as `pipeline/error-handling`.
  - The branch shows that the item is in progress.
  - Another branch for an item in progress adds a suffix that describes how it differs, such as `pipeline/error-handling-typed-throws`.
- **Worktree**: as described in `snap/docs/conventions/git.md`, such as `.worktrees/pipeline/error-handling-typed-throws`.
  - Each branch has a worktree of its own, so parallel work on items does not share a working tree.

## Phase 1: Gather context

- Note the current branch as the start branch.
- Stop if the start branch has no committed import of SNAP in `AGENTS.md`, and ask the user to commit it first.
- List the local and remote branches of the item, with or without suffix.
- Determine whether the item's folder has uncommitted changes.

## Phase 2: Create

- Choose the branch name and the worktree path, as described in [Naming](#naming).
- If the project does not ignore `.worktrees/`, as described in `snap/docs/conventions/git.md`, warn that the main worktree would list the new worktree as untracked.
- Create the branch and its worktree from the start branch with `git worktree add -b <branch> <path>`.
- Move the uncommitted changes of the item's folder from the main worktree into the new worktree, uncommitted.
- In the new worktree, run `../../setup/snap-setup-project/scripts/setup-project.sh --keep-approval` of the folder of this skill, so the worktree reads the checkout the session reads. `--keep-approval` keeps a declined approval, so the pipeline does not undo an answer of the user.

## Phase 3: Report

- Report the branch, the path of the worktree, the start branch and the start commit, which is the commit the branch starts from.
- Report what the setup of the worktree changed or the problems it reported.

## Constraints

- Never reuses or changes an existing branch or worktree.
- Does not push. Every worktree of the clone sees the branch right away. Another clone sees it once pushed.
