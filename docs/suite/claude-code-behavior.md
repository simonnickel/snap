# Claude Code Behavior

The behavior of Claude Code that the agent setup and the pipeline rely on.

## Loading instructions and skills

What the agent setup in [agent-setup.md](agent-setup.md) relies on, tested with version 2.1.353 or stated by the documentation of Claude Code:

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

## Model and effort of subagents

What the pipeline relies on to set the [model and effort of its steps](../../agents/workflow/pipeline/step-values.md), tested with version 2.1.358 in headless sessions:

- The Agent tool takes the parameters `model`, one of `sonnet`, `opus`, `haiku` and `fable`, and `effort`. Another model fails before the subagent starts.
- A subagent without parameters runs with the model and the effort of the session. One on another model without an `effort` runs with the default effort of that model, not with the one of the session.
- A family name selects the version of the session when the session runs on a model of the same family.
- A subagent that another subagent starts without parameters runs with the model and the effort of that one.
- A subagent continued with a message keeps its model and effort.
- A model that `availableModels` blocks and an effort above `maxEffortLevel` are replaced without a message. `.meta.json` of the subagent keeps the requested values. The assistant entries of its transcript, `~/.claude/projects/<project>/<session>/subagents/agent-<agent-id>.jsonl`, hold what it ran with as `message.model` and `effort`.
- With `CLAUDE_CODE_SUBAGENT_MODEL_FORCE`, the Agent tool has no parameter `model`. With `CLAUDE_CODE_EFFORT_LEVEL`, it has no parameter `effort`.
- A variable has no effect with a value that Claude Code does not accept. Regardless of case and surrounding spaces, it accepts `1`, `true`, `yes` and `on` for `CLAUDE_CODE_SUBAGENT_MODEL_FORCE`, the efforts, `auto` and `unset` for `CLAUDE_CODE_EFFORT_LEVEL` and the efforts for `CLAUDE_CODE_SUBAGENT_EFFORT`.
- `CLAUDE_CODE_SUBAGENT_MODEL` applies to a subagent without the parameter `model`.
- `CLAUDE_CODE_SUBAGENT_EFFORT` applies to a subagent without the parameter `effort`, also to one with a `model`.
- `CLAUDE_EFFORT` holds the effort of the session in a Bash command. According to the documentation, it is not set when the model of the session has no effort.
- A subagent of the type `Explore` follows the parameters like one of the type `general-purpose`. According to the documentation, it loads no project instructions and can run on another model than the session when it is started without a `model`.
