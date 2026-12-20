# Agent Setup

How the agent configuration reaches each session, and how to set it up on a machine.

Only Claude Code is fully supported. Other tools get the skills, but the setup does not ensure that they load the global layer or resolve `@` imports.

## Layers

Each session loads the layers that apply to where it was started, through the files in "Expected setup".

- **Global** — `snap/agents/AGENTS-global.md`, `snap/docs/documentation.md`, every convention file via `snap/docs/conventions/index.md`, `snap/agents/workflow/pipeline/pipeline-overview.md` and `snap/agents/workflow/resolving-findings.md`.
- **Suite** — `snap/agents/AGENTS-shared.md` and the docs it imports.
- **Package** — `<package>/AGENTS.md`.
- **Skills** — `snap/agents/skills/`, copied into the skill folders and available in every project.

## Expected setup

Machine:
- `~/.claude/CLAUDE.md` as a symlink to `snap/agents/AGENTS-global.md`
- Every skill copied into each skill folder

Workspace folder, containing `snap/` and all packages:
- `AGENTS.md` containing only `@snap/agents/AGENTS-shared.md`
- `.claude/settings.json` as a symlink to `snap/agents/workspace/settings.json`

Each package, including `snap/`:
- `AGENTS.md` importing `@../snap/agents/AGENTS-shared.md`, followed by any package-specific context

## Applying it

```sh
$ snap/agents/setup.sh
```

Creates the symlinks and the workspace `AGENTS.md`, and copies the skills, all from the checkout it is run from, so it is run from `snap/` in the workspace folder. An existing regular file it would have to overwrite is reported instead. A link to another target is replaced.

`--check` reports what differs from the expected setup without changing anything.

Re-run it after adding, editing, renaming or removing a skill. Every `snap-*` folder in each skill folder is replaced with the current skills. Other skills in those folders are left untouched. Changes to any other file, such as `AGENTS*.md`, a convention or a stage definition, need no re-run, since a session reads them from the working tree of `snap/`.

## Package context

The content of each package `AGENTS.md` is maintained with the `agents-md` part of the `snap-check-docs` skill. Its import is checked by `snap-suite-check`. The script does not touch or check package files.
