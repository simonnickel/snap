# Model and Effort of Subagents in Claude Code

How Claude Code applies the model and the effort of a subagent, for the plan of this item.

## How it was tested

- On 2026-12-28 with Claude Code 2.1.358, in headless sessions such as `claude -p --model haiku --effort low --allowedTools Agent,Bash,SendMessage`, in an empty folder. One session ran in a worktree of `snap/`.
- The prompt asked the session to start a subagent with given parameters and the prompt "Reply only with ok".
- The model and the effort a subagent ran with are the `message.model` and `effort` of the assistant entries in its transcript, `~/.claude/projects/<project>/<session>/subagents/agent-<agent id>.jsonl`. The parameters it was started with are in the `.meta.json` next to it, as `model` and `effort`.
- An interactive session was not tested.

## Results

The session ran on Haiku 5.5 with the effort `low`, unless noted.

| Parameters | Setting or variable | Ran with |
|---|---|---|
| none | – | Haiku, `low` |
| model `sonnet` | – | Sonnet 5.6, `medium` |
| model `sonnet`, effort `low` | – | Sonnet 5.6, `low`, also after a message continued it |
| effort `high` | – | Haiku, `high`, also after a message continued it |
| model `sonnet`, effort `low` | `availableModels` of `["haiku"]` | Haiku, `low` |
| effort `max` | `maxEffortLevel` of `medium` | Haiku, `medium` |
| none | `CLAUDE_CODE_SUBAGENT_EFFORT=high` | Haiku, `high` |
| model `sonnet` | `CLAUDE_CODE_SUBAGENT_EFFORT=high` | Sonnet 5.6, `high` |
| none | `CLAUDE_CODE_SUBAGENT_MODEL=sonnet`, `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1`, `CLAUDE_CODE_SUBAGENT_EFFORT=medium` | Sonnet 5.6, `medium` |
| effort `high` | the same three variables | Sonnet 5.6, `high` |
| effort `high` | `CLAUDE_CODE_EFFORT_LEVEL=medium` | Haiku, `medium` |

- A subagent on another model does not get the effort of the session, as documented. It gets it when the effort is passed as a parameter.
- `CLAUDE_EFFORT` holds the effort of the session in a Bash command: `low` in these sessions, and `medium` with `CLAUDE_CODE_EFFORT_LEVEL=medium`.
- Variables set in the `env` block of the settings are visible in a Bash command as well.
- Neither a blocked model nor a capped effort is reported to a headless session: the result of the subagent does not mention it. The `.meta.json` keeps the requested value, so only the transcript shows the replacement.
- A model other than `sonnet`, `opus`, `haiku` or `fable` fails with an `InputValidationError` before a subagent starts.
- With `CLAUDE_CODE_SUBAGENT_MODEL_FORCE`, the Agent tool has no parameter `model`. With `CLAUDE_CODE_EFFORT_LEVEL`, it has no parameter `effort`, and a value passed anyway is ignored without an error, also an unknown one.
- A subagent of the type `Explore` follows the parameters and settings the same way: with the blocked model, it ran on Haiku, and with the capped effort `max` on Sonnet 5.6, it ran with `medium`. It started with about 15k to 17k tokens. According to the [documentation](https://code.claude.com/docs/en/sub-agents), it does not load the project instructions, and without a model of its own it runs on Opus in a session on Fable. It also does not follow `CLAUDE_CODE_SUBAGENT_MODEL` without `CLAUDE_CODE_SUBAGENT_MODEL_FORCE`. Without a model, it can therefore run on another model than a subagent of the type `general-purpose`.
- The session gets the agent id of each subagent, also of the type `Explore`, and the transcript exists once the subagent has returned.

According to the documentation, and not tested:

- A family name selects the version of the session when the session runs on a model of the same family.
- With `availableModels`, a blocked family name selects the newest permitted version of the family, if there is one.
- `CLAUDE_EFFORT` is only set when the model of the session supports an effort, as the [list of environment variables](https://code.claude.com/docs/en/env-vars) states.
- A subagent started by another subagent uses the model and the effort of that one, unless it is given its own.
