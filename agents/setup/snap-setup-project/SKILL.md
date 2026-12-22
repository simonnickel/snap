---
name: snap-setup-project
description: Enable SNAP for the current project, or set it up or repair it in a clone or a worktree of a project that already uses SNAP. Use for requests to enable SNAP, set it up or repair its setup in a project.
disable-model-invocation: true
---

`scripts/setup-project.sh` of this skill makes every change.

## Phase 1: Set up

- Run the script in the current folder, without options.

## Phase 2: Present

- Present the report of the script: what it changed and each problem it reports.
- Where it changed `AGENTS.md`, tell the user to commit it.
- Where it changed anything, tell the user to start a new session, since the instructions load only at its start.
- Where it reports that the next session asks to allow the external imports, tell the user to choose "Yes, allow external imports" in that dialog.

## Constraints

- Changes nothing beyond what the script changes.
- Does not commit.
