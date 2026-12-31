# The SNAP Suite

SNAP (SN App Packages) is a set of Swift libraries for building iOS apps. `snap/` is the coordinating repository. The packages live alongside it as individual git repositories, in a shared workspace folder.

## Workspace

- Keep work within the package the session was started in.
- A session started in `snap/` covers every repository of the suite. Read the `AGENTS.md` of a repository before working in it, since it does not load in that session.
- Commit in each package's own repository.
- The `xcodebuild` scheme of a package is named like its repository, such as `snap-core`, unless its `AGENTS.md` names another one.
- A local change reaches a dependent package only once it is pushed and `swift package update` has updated the `Package.resolved` of the dependent.

@../docs/suite/mission-statement.md

@../docs/suite/packages-overview.md

@../docs/suite/skills.md
