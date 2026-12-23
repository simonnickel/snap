# Evaluate a Settings File for Action Modes

`## Recurring actions` in `agents/AGENTS-global.md` defines a default mode per action in a table. A project's `AGENTS.md`, a skill or a direct request overrides it. Only instructions enforce the modes.

The alternative is a settings file:

- A JSON file holds one mode per action, such as `{"commit": "ask", "build": "auto"}`.
- Global defaults live in `agents/`. Only the status hook and `snap-setup-project` are global on the machine, so the defaults reach an enabled project through its setup, as `docs/suite/agent-setup.md` describes.
- A project overrides them in `<repo>/.claude/agent-modes.json`, or in a gitignored `agent-modes.local.json` for one machine.
- Session changes stay in the conversation, since a file would carry over into the next session.
- A `SessionStart` hook merges the layers and adds a summary to the context.
- A skill shows the current modes, asks for changes and writes the global or project file.
- A `PreToolUse` hook enforces the commit mode: `ask` requires a permission prompt for `git commit`, `never` denies it.

Its limits:

- Applying a proposed change cannot be enforced, since a hook cannot tell a proposed edit from a requested one.
- Build and test commands can only be detected by command patterns.

Findings:

- The user sees the output of a `SessionStart` hook through `systemMessage`, as `agents/setup/status-project.sh` shows.
- A `PreToolUse` hook can return the permission decision `ask`. Not tested yet.
- Only the commit mode is fully enforceable. Claude Code permission rules already cover it without a hook: an `ask` rule for `Bash(git commit:*)`, or `deny` for Never. According to its documentation, auto mode respects an `ask` rule. The rule would also apply to the commits of a pipeline run, which are made without asking.
- The merged layers and the skill add custom machinery for modes that only instructions can enforce anyway.

Next steps:

- Pick it up when sessions show that the table is not followed reliably, such as a commit without asking.
- Prefer a permission rule for the commit mode over the settings file, unless other actions also need enforcement.
- Align with [claude-permissions](../claude-permissions/), which decides where versioned Claude Code settings live.
