# Logging Conventions

Repository: `snap`

## Idea

> Add conventions for logging: which level to use, what a message contains and which values must not appear in a log. The packages log in different ways, and the conventions only say to log an error before falling back to a safe value. Only the documentation changes, not the code of the packages.

## Checks

- They state when to use each log level they name, without two rules that fit the same case.
- They state what a message contains.
- They state which values must not appear in a log, and match how `Logger` treats private and public values.
- They are loaded in every project, such as through `docs/conventions/index.md`.
- What only applies to the suite, such as the `Logger` extension of `snap-foundation`, is not part of the conventions for every project.
- The rule on logging in `swift.md` is neither repeated nor contradicted.
- The text follows `writing-style.md`.
- Only documentation changes.
