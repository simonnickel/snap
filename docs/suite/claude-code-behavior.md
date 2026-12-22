# Claude Code Behavior

The behavior of Claude Code that the agent setup in [agent-setup.md](agent-setup.md) relies on, tested with version 2.1.353 or stated by its documentation:

- `AGENTS.md` loads only where no `CLAUDE.md`, `CLAUDE.local.md` or `.claude/CLAUDE.md` exists in the folder of the session or a parent folder, apart from `~/.claude/CLAUDE.md`. A file of the repository that links to `AGENTS.md` or imports it loads it after all, while one in a parent folder does not. `AGENTS.local.md` does not load.
- The `AGENTS.md` of a parent folder and of the repository both load.
- An `@` import outside the repository needs the one-time approval, also through a link, since Claude Code resolves the link first. An import that stays in the folder of the session needs none. A missing import is skipped, while the session still sees its line.
- An interactive session asks for the approval only where a `CLAUDE.md` or `CLAUDE.local.md` leads to the import, also through `AGENTS.md`. With `AGENTS.md` alone, it skips the import without asking. A stored approval also holds for `AGENTS.md` alone, and can be stored before the first session of a project or while one is open. Tested with version 2.1.355.
- The approval and a declined answer are stored in `~/.claude.json` as `hasClaudeMdExternalIncludesApproved` and `hasClaudeMdExternalIncludesWarningShown` of the main worktree, and hold for every worktree of the repository.
- The committed `AGENTS.md` and `CLAUDE.md` of the main worktree do not reach a worktree. An `AGENTS.md` of a parent folder above the main worktree does.
- A link for each skill inside a regular `.claude/skills/` is found. A link to a folder of skills inside `.claude/skills/` is not.
- A skill of `~/.claude/skills/` wins over a project skill of the same name. A skill of a folder added with `--add-dir` runs under a prefixed name next to it.
- `.claude/settings.local.json` of the main worktree holds also for a subfolder and every worktree of the repository, such as its `permissions.additionalDirectories`.
- `permissions.additionalDirectories` gives access to a folder without loading its `AGENTS.md`.
- A hook in a committed `.claude/settings.json` runs in the root of the repository and of each worktree, which runs only its own. It does not run in a subfolder.
- A `SessionStart` hook receives `cwd` of the session in its input, and its `additionalContext` arrives in full up to about 10,000 characters.
