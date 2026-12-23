@.snap/AGENTS-global.md
@.snap/AGENTS-suite.md

## Repository

- `code-reference/` is a reference library of recurring patterns: self-contained examples to look up when writing similar code.
- `package-template/` holds the files copied into a new package. Its placeholders and `TODO` comments are intentional and are resolved in the new package.
- `snap-setup-project` lives in `agents/setup/`, not in `agents/skills/`. It is linked into `~/.claude/skills/` for every project, and a skill in `agents/skills/` would be linked into each enabled project a second time.
- `## Repositories` in `README.md` describes every package of `docs/suite/packages-overview.md`. The first sentence of a package's entry states the same purpose as the package's row in the overview. Further sentences can add detail.
