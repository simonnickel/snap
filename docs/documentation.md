# Documentation

Where each kind of knowledge, decision or convention lives in a project. Use it to decide where to write or find something, depending on its kind and scope.

## Choosing a location

- Decide the location from the statement itself, not from the file that is open, the task that led to it or the place where a problem showed up.
- Take the widest scope in which a statement holds without exception, from any project down to one section of a file.
- Keep one topic per file.
- A section with a defined role, such as a format, a list of review criteria or a description of what a document holds, contains only statements that fill that role.
- Split a section or a statement that mixes different scopes.

## Adding and changing entries

- Before adding to a documentation file, check the related ones, following the "Across files" content checks in `review.md`.
- Before documenting how something behaves, confirm it by trying it out, unless its code clearly shows it. An existing description can be wrong. State only what was confirmed, and mark a claim that cannot be confirmed as such or leave it out.
- Refer to a statement instead of repeating it or its examples in another place.
- Prefer updating an existing entry over adding a new one.
- Delete an entry that is redundant or no longer holds.
- An entry of a folder kept for reference, such as the finished items of the TODO list, stays unchanged once it is on the default branch, even when its links or claims go out of date. The rules above do not apply to it.

## Global

Loaded in every project that enables SNAP, as described in `snap/docs/suite/agent-setup.md`.

- **`snap/agents/AGENTS-global.md`** — Instructions for how an agent works and collaborates in any project, such as communication and workflow. They do not bind a human working on the project.
- **`snap/docs/documentation.md`** — Where each kind of knowledge, decision or convention lives in a project.
- **`snap/docs/conventions/`** — Rules for the work itself in any project, such as code and writing style. They bind every author, human or agent.
  - **`snap/docs/conventions/index.md`** — Imports every convention file. A new file only loads once listed here.
- **`snap/agents/workflow/`** — Processes an agent follows across several skills.
  - **`snap/agents/workflow/pipeline/pipeline-overview.md`** — Imported by `AGENTS-global.md`. Describes the stages an item of the TODO list moves through and links to the definitions of the stages, which are read when needed.
  - **`snap/agents/workflow/resolving-findings.md`** — Imported by `AGENTS-global.md`. How to resolve the findings of a review, in a skill or in a conversation.
- **`snap/agents/skills/`** — Recurring multi-step workflows.
- **`snap/agents/setup/`** — The scripts that set up SNAP on a machine, for the suite and in a project, and report its status, including the skill `snap-setup-project`.

## SNAP suite

Loaded in every repository of the suite, as described in `snap/docs/suite/agent-setup.md`.

- **`snap/agents/AGENTS-suite.md`** — What is specific to the SNAP suite.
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
  - Covers limitations that matter for the decision to use the package.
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
- **`todo/`** — Outstanding work, the TODO list.
  - **`priorities.md`** — The few high-level priorities of the project, the most important first. They give a direction and do not list items or ideas.
  - **`ideas.md`** — Rough ideas, one bullet each, starting with a bold name.
    - `## Unreviewed`, the last section, holds ideas the user has not decided on yet.
  - **`<id>/`** — One item, with a short slug as its id, such as `error-handling`.
  - **`done/`** — Finished items, kept for reference.
  - Documentation that an idea or an item affects links to it:
    - An idea by its name in `ideas.md`, such as `see the idea "Error handling" in [ideas.md](docs/todo/ideas.md)`.
    - An item by its folder, such as `see [error-handling](docs/todo/error-handling/)`.
  - Its items move through the pipeline in `snap/agents/workflow/pipeline/pipeline-overview.md`.

## Source comments

Doc comments and TODOs in source, as described in `code-comments.md`.

## Per-machine

- **`~/.claude/projects/<project>/memory/`** — Only for things tied to one machine, or as temporary notes before a finding settles into a checked-in location.

## Ephemeral

- **Commit messages** — Why this change.
- **Pull request descriptions** — What a reader needs to review the change, as described in `git.md`.
