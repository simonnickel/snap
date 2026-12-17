# Ideas

- **Inert modifier reference**: Add an example of a `ViewModifier` with its inert variant to `code-reference/`, as `swiftui.md` requires.
- Decide which model and tools each step of a pipeline run uses, such as a smaller model for reviews or for specific stages, and only the tools a step needs. In the inert modifier run, reviews made up about half of the cost, all on the main session's model, and each subagent started with about 12k tokens of MCP tools and plugin skills it did not use.
- **Git location**: Reconsider where `git.md` belongs, now that `agents/workflow/` holds the processes an agent follows. Its rules also bind people working without an agent.
- **Pipeline skill extraction**: Make `snap-pipeline-review`, `snap-pipeline-pick` and `snap-pipeline-branch` general skills outside the pipeline, since they also work without a pipeline run, such as reviewing a change without an item. Related to `pipeline-skill-cleanup`.
- **Resolve guidance**: Extend `agents/workflow/resolving-findings.md` with how to approach an open question and when to ask the user.
