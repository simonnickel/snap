# Design

Decides how the solution works, before it is built.

## Input

- `1-task.md`.

## Output

- `2-design.md` is written in the folder of the item, as described in [Document](#document).

### Document

- **`## Options`** (required)
  - The different ways to reach the goal, each in a few sentences:
    - How it works.
    - Its advantages and disadvantages.
    - How complex it is compared to the others.
    - What makes it complex, such as a requirement.
  - The chosen option and the reason for it.
- **`## Overview`** (required)
  - How the chosen option behaves for the people who use it.
  - Its main parts and how they work together.
- **`## Verification`** (required)
  - What has to be true for the goal to be reached and the requirements to be met, one line each.
  - How to check it is left to the later stages.
- **`## Out of scope`** (optional)
  - What the design leaves out on purpose, and why.

## Approach

- Draft the options before working one out.
- List as many options as there are ways that differ in how the solution works, not only in details. This can be a single one.
- Choose the least complex option, unless the advantages of another one are worth its complexity.
- Verify the assumptions the options rely on where possible, such as how a tool or an API behaves.
- Leave everything to the later stages that does not change how the solution works, such as which files change, names and the handling of rare situations.

## Review criteria

- **Unclear design**: the document leaves open how the solution behaves or how its parts work together.
- **Missing option**: a clearly different or less complex way to reach the goal is missing.
- **Wrong rating**: the complexity of an option is rated too low or too high, or its cause is missing.
- **Uncovered requirement**: the chosen option does not meet a requirement of the task, or `## Verification` does not cover it.
- **Failing situation**: the design does not work in a situation its users will run into, and a later stage cannot fix it without changing the design.
- **Wrong assumption**: the design relies on something that does not hold.
- **Unrelated changes**: the design combines unrelated changes.
- **Prescribed detail**: the document describes a detail a later stage can decide on its own.
- **Beyond the goal**: a part of the design that the goal and the requirements of the task do not call for.
