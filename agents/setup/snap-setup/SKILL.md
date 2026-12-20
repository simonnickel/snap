---
name: snap-setup
description: Enable SNAP for the current project, or set it up in a clone or a worktree of a project that already uses SNAP. Use for requests to enable SNAP or set it up in a project.
disable-model-invocation: true
---

`scripts/setup-project.sh` of this skill makes every change. It describes its options.

## Phase 1: Set up

- Run the script in the current folder, without options.

## Phase 2: Present

- Present the report of the script: what it changed and each problem it reports.
- Where it changed `AGENTS.md`, tell the user to commit it.
- Where it reports that the next session asks to allow the external imports, tell the user to choose "Yes, allow external imports" in that dialog and to start a new session.

## Constraints

- Changes nothing beyond what the script changes.
- Does not commit.
