# Claude Code Documentation

What the documentation of Claude Code states about points the plan of [agent-setup](2-plan.md) relies on, beyond what [claude-code-loading.md](claude-code-loading.md) tested.

## Method

- Read on 2026-12-20 from the pages https://code.claude.com/docs/en/skills, https://code.claude.com/docs/en/hooks, https://code.claude.com/docs/en/permissions and https://code.claude.com/docs/en/settings, with a web fetch.
- The parts of the hooks and permissions pages beyond the length of one fetch were read as a summary of the page, not verbatim. The points below that come from such a summary say so.
- None of the points was tested in a session.

## Skills of the same name

From "Resolve skills that share a name" of the skills page:

- "Enterprise over personal, and personal over project. With `deploy` in both `~/.claude/skills/` and the project's `.claude/skills/`, `/deploy` runs the personal one."
- For a skill of a folder added with `--add-dir` against an enterprise, personal or project skill: "The enterprise, personal, or project skill, while the added directory's skill runs under a prefixed name."
- "When you add a directory with `--add-dir` or `/add-dir`, Claude Code loads the skills in that directory's `.claude/skills/`."
- The page states which skill `/name` runs, not how the model chooses between the skills it lists.

## Additional directories

From the permissions page:

- "Adding a directory extends where Claude can read and edit files. It doesn't make that directory a full configuration root: most `.claude/` configuration is not discovered from additional directories."
- Whether `permissions.additionalDirectories` passed with `--settings` grants the same access is not stated.

## Hooks

From a summary of the hooks page:

- The input of every hook holds `session_id`, `transcript_path`, `cwd` and `hook_event_name`. The input of `SessionStart` adds `source`, which is `startup`, `resume`, `clear`, `compact` or `fork`.
- `CLAUDE_PROJECT_DIR` is the folder the session started in. It does not change when the session changes its working folder, while `cwd` of the hook input does.
