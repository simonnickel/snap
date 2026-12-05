# Documentation

Where each kind of knowledge, decision or convention lives in a project. Use it to decide where to write or find something, depending on its kind and scope.

- Split a section that mixes content of different scopes.
- Keep one topic per file.
- Before adding to a documentation file, check the related ones, following the "Across files" content checks in `AGENTS-global.md`.
- Prefer updating an existing entry over adding a new one.
- Delete an entry that is redundant or no longer holds.

## Global

Loaded in every project on this machine, as described in `snap/docs/suite/agent-setup.md`.

- **`snap/agents/AGENTS-global.md`** — Instructions for how an agent works and collaborates in any project, such as communication and workflow. They do not bind a human working on the project.
- **`snap/docs/documentation.md`** — Where each kind of knowledge, decision or convention lives in a project.
- **`snap/docs/conventions/`** — Rules for the work itself in any project, such as code and writing style. They bind every author, human or agent.
  - **`snap/docs/conventions/index.md`** — Imports every convention file. A new file only loads once listed here.
- **`snap/agents/skills/`** — Recurring multi-step workflows.

## SNAP suite

Loaded in every SNAP package and the workspace, as described in `snap/docs/suite/agent-setup.md`.

- **`snap/agents/AGENTS-shared.md`** — What is specific to the SNAP suite.
- **`snap/docs/suite/`** — Documentation about the suite as a whole.
- **`snap/docs/todo/`** — Outstanding work on the suite.

## Repository

Paths are relative to the repository root.

- **`AGENTS.md`** — Agent orientation for working on the repository itself: what it does, how it is structured and what is easy to get wrong.
  - Contains only what an agent would get wrong without it.
  - Covers what spans several files: structure, layering, recurring patterns and invariants.
  - Covers related types that are easily confused.
  - Covers what looks wrong but is intentional, when a source comment alone does not explain it.
  - Excludes content already loaded through imports.
  - Excludes what one source file, a file listing or a doc comment already shows.
  - Excludes general language, framework and tooling knowledge.
  - Excludes details that only matter to consumers. These belong in doc comments.
- **`README.md`** — Consumer overview: features, requirements and install.
  - Covers each feature with the smallest example needed to use it. A package of independent utilities summarizes its features by group.
  - Covers limitations that would surprise a new user.
  - Covers the design choices that explain why a feature behaves as it does.
  - States platforms, language version and dependencies in the text, not only in badges.
  - Links to each guide in `docs/` intended for consumers.
  - Excludes API reference detail. It belongs in doc comments.
  - Excludes filler, marketing voice and emojis.
- **`docs/`** — Any documentation about the repository.

### Common files in `docs/`

Add one when there is content for it, not upfront.

- **`mission-statement.md`** — Why the project exists and what it optimizes for.
- **`architecture.md`** — How the project is structured and why.
- **`decisions.md`** — A decision, the alternatives considered and the reason for the choice.
- **`<topic>.md`** — A guide for a single topic, e.g. usage, setup or migration.
- **`todo/`** — Outstanding work.
  - **`ideas.md`** — Rough ideas that still need refining, one bullet each.
    - Exists in every repository, even when empty, so an idea always has a place to go.
  - **`<id>/`** — One item. Its id is a short slug, such as `xcode-mcp`.
    - A place it relates to mentions its id when someone working there should know about the item.
      - In source, as described in `code-comments.md`.
      - In documentation, as a link to the folder, such as `see [xcode-mcp](docs/todo/xcode-mcp/)`.
    - Removed once done, along with its mentions.
      - Knowledge that outlives the item moves to the repository's documentation first.
    - **`todo.md`** — What to do and why, actionable without the conversation that produced it.
      - Names the items it waits for.
    - **`plan.md`** — The steps to reach the goal, once the item needs more than a few bullets.
    - Further files as the work on the item needs them.

## Source comments

Doc comments and TODOs in source, as described in `code-comments.md`.

## Per-machine

- **`~/.claude/projects/<project>/memory/`** — Only for things tied to one machine, or as temporary notes before a finding settles into a checked-in location.

## Ephemeral

- **Commit messages and PR descriptions** — Why this change.
