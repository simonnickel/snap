# Core README

Package: `snap-core`

## Idea

> Complete the README of `snap-core`. Its sections only name a category, so a reader cannot tell what the package offers without reading the source.

## Checks

- The features are summarized by group, as `documentation.md` requires for a package of independent utilities.
- Every public type and extension of the package is covered by a group.
- Every symbol the README names exists, and every code sample compiles.
- Limitations that would surprise a new user are stated, such as `keyboardPublisher` not being available on macOS and `uppercasedFirstLetter` crashing for an empty string. A limitation that has an item in the TODO list links to it.
- Claims about how a utility behaves, such as what a workaround fixes, hold when the code runs on the current OS version.
- It contains no API reference detail, such as lists of parameters.
- The requirements match `Package.swift`.
- The sections of the template in `docs/suite/package-template.md` of `snap/` keep their names and order.
- The text follows `writing-style.md`.
- Only documentation changes.
