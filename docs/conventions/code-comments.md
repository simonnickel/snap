# Code Comments

Comments are for developers exploring the code, not a changelog.

## When to write

Write a comment when it explains something the code cannot show:

- Why a design was chosen over alternatives
- Non-obvious constraints or invariants
- How to use a public declaration whose purpose is not obvious from its name

Do not write a comment that describes what the code does. Naming should do that.

## Content

- A comment is as short as the idea it carries.
- Parameters, return values and claims in a doc comment match the declaration.
- A comment does not reference the task, fix or PR that introduced it.
- A comment makes no specific claims about the current structure of a type, such as the number of cases or variants. They become wrong as the type evolves.

## Scripts

A script starts with a comment that explains it to someone who has not read its code:

- What it does, including what it changes
- Who or what runs it, unless the user runs it directly
- Its arguments and options

## TODO

`// TODO:` indicates where something has to be done next.

- Use on a branch to indicate ongoing development.
- Never merge to main.

`// TODO-<id>:` mentions an item of the TODO list, as described in `snap/docs/documentation.md`, where someone working on the code should know about the item.

## Workarounds

A workaround for something that does not work as expected starts with `// Workaround`. It states the problem, the affected OS versions and, if filed, the Apple Feedback number, such as `// Workaround for FB12345678 (iOS 18): …`.
