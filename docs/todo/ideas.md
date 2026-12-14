# Ideas

- **Inert modifier reference**: Add an example of a `ViewModifier` with its inert variant to `code-reference/`, as `swiftui.md` requires.
- Decide which model and tools each step of a workflow run uses, such as a smaller model for reviews or for specific stages, and only the tools a step needs. In the inert modifier run, reviews made up about half of the cost, all on the main session's model, and each subagent started with about 12k tokens of MCP tools and plugin skills it did not use.
- **Pipeline**: Rename the stage process of the workflow to pipeline, such as `agents/workflow/pipeline/` and `snap-pipeline*`, so that "workflow" is free for general workflow docs, such as `refinement-loop.md`. Overlaps with `workflow-cleanup` and `workflow-skill-cleanup`.
- **Git location**: Reconsider whether `git.md` belongs in a folder of general workflow docs, once the pipeline rename frees the term.
