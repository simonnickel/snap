# Skills

A skill describes a recurring multi-step workflow.

## Naming

The name of a skill in `snap/agents/skills/` states where it works:

- `snap-<name>` — in any project
- `snap-suite-<name>` — only within the suite

## Content

A skill defines only the workflow: its steps, their order and where the user decides.

- A step states its outcome, not how to reach it. It names a method only where an agent would get the outcome wrong without it, or where the outcome cannot show that the method was followed.
- Document anything that also applies outside the skill, and reference it by path.
	- Repeat it in the skill only where an explicit list makes the workflow clearer.
- A skill states what to present and where to ask the user, not how. The global rules define how.
- A skill sets the mode of a recurring action it takes only where it differs from the default in `## Recurring actions` of `AGENTS-global.md`.
- Only a `snap-suite-<name>` skill references suite docs.

## Structure

- The frontmatter `name` matches the folder name.
- The frontmatter `description` states what the skill operates on, such as the current project or the whole suite.
- The frontmatter `description` states which requests trigger the skill, in a sentence starting with "Use for requests to".
- A skill that takes arguments names them in the frontmatter `argument-hint`.
- `## Constraints`, if present, is the last section.
- A skill that works on part of a project takes the scope as an argument, covering the whole project without one.

## Phases

Each phase is a `## Phase <n>: <name>` section. Skills use this structure and diverge when a phase does something meaningfully different:

- **Gather context** — read files and collect inputs before analysis
- **Analyze** — evaluate the gathered context against defined criteria
- **Present** — present the result and ask how to proceed

## Setup

- A change to a skill in `snap/agents/skills/` reaches the next session without a re-run of `snap/agents/setup.sh`.
- A skill that is added or removed is reported by the status, and running `snap-setup` again in each enabled project brings it in step, as described in `snap/docs/suite/agent-setup.md`.
- `snap-setup` lives in `snap/agents/setup/snap-setup/`, outside `snap/agents/skills/`, since it is the only skill available in every project.
