# Claude Code Permissions and Xcode MCP

Decide whether to add permission rules to the Claude Code settings:

- Allow `mcp__xcode__*`, so building and testing through Xcode MCP needs no permission prompt.
- Deny `Edit` on `.claude/settings.json`, `.claude/settings.local.json` and `.mcp.json`, so the agent cannot widen its own permissions. Check first how far Claude Code already protects these files.
- Turn on the sandbox of Claude Code, so a session cannot read or write files outside of its project. `swift build` and `swift test` need `--disable-sandbox` in it, and `xcodebuild` cannot run tests in it, so it would have to run outside. Try it in one project first.
- Decide where they live: the user `~/.claude/settings.json`, or a versioned file distributed by `setup-machine.sh`. `setup-machine.sh` puts only `snap-setup-project` and the status hook in `~/.claude/settings.json` into `~/.claude`, and only `snap/` gets local settings in `.claude/settings.local.json`, as `docs/suite/agent-setup.md` describes.

Decide whether to bring back the rule to use Xcode MCP for building and testing. It was removed from `agents/AGENTS-global.md`, since the server was not set up on the machine.

- Set up the server:
  1. In Xcode > Settings > Intelligence, enable "Allow external agents to use Xcode tools". The label is unverified.
  2. Register it for all projects: `claude mcp add --scope user xcode -- xcrun mcpbridge`.
  3. Open the project in Xcode and approve the connection prompt.
- If the rule comes back, list the registration under `## Setting up a machine` in `docs/suite/agent-setup.md`.
