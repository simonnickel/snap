# Design

Decides how the solution works, before it is built.

## Input

- `1-task.md`.

## Output

- `2-design.md` is written in the folder of the item, as described in [Document](#document).

### Document

- **`## Options`** (required)
  - The different ways to reach the goal, each with a letter and a name:
    - How it works.
    - Its advantages and disadvantages.
    - How complex the finished solution is and what makes it complex, such as a requirement.
- **`## Overview`** (required)
  - How the chosen option behaves for the people who use it.
  - Its main parts and how they work together.
- **`## Decisions`** (required)
  - Which option the design uses, recorded like every other decision. It refers to `## Options` instead of repeating the options.
- **`## Out of scope`** (optional)
  - What the design leaves out on purpose, and why.

## Approach

- Draft the options before working one out.
- List as many options as there are ways that differ in how the solution works, not only in details. This can be a single one.
- Rate the complexity by what someone has to understand to use and maintain the solution, such as its rules and exceptions. How much has to change is at most an advantage or a disadvantage.
- Choose the least complex option, unless the advantages of another one are worth its complexity.
- Verify the assumptions the options rely on where possible, such as how a tool or an API behaves.
- Leave everything to the later stages that does not change how the solution works, such as which files change, names and the handling of rare situations.
- Make no decision apart from the option. A question it leaves open is answered by the stage that first needs the answer.

## Review criteria

- **Unclear design**: the document does not show how the solution works or how its parts work together.
- **Missing option**: a clearly different or less complex way to reach the goal is missing.
- **Hidden complexity**: an option does not name something that makes it complex, or its rating is about how much has to change.
- **Uncovered requirement**: the chosen option does not meet a requirement of the task.
- **Failing situation**: the design does not work in a situation its users will run into, and a later stage cannot fix it without changing the design.
- **Wrong assumption**: the design relies on something that does not hold.
- **Unrelated changes**: the design combines unrelated changes.
- **Prescribed detail**: the document describes a detail a later stage can decide on its own.
- **Beyond the goal**: a part of the design that the goal and the requirements of the task do not call for.
