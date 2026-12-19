# Ideas

- **Inert modifier reference**: Add an example of a `ViewModifier` with its inert variant to `code-reference/`, as `swiftui.md` requires.
- **Git location**: Reconsider where `git.md` belongs, now that `agents/workflow/` holds the processes an agent follows. Its rules also bind people working without an agent.
- **Generic agent support**: Make the agent setup work for any coding agent, not only Claude Code. Other tools get the skills, but the setup does not make sure they load the global instructions or resolve `@` imports, as `docs/suite/agent-setup.md` notes.
- **Full forms in packages**: Replace the contractions in the docs and comments of the packages with full forms, as `writing-style.md` requires. Five packages have them, in about 11 files.
- **Resolve guidance**: Extend `agents/workflow/resolving-findings.md` with how to approach an open question and when to ask the user.

## Pipeline

- Decide which model and tools each step of a pipeline run uses, such as a smaller model for reviews or for specific stages, and only the tools a step needs. In the inert modifier run, reviews made up about half of the cost, all on the main session's model, and each subagent started with about 12k tokens of MCP tools and plugin skills it did not use.
- **Pipeline skill extraction**: Make `snap-pipeline-review`, `snap-pipeline-pick` and `snap-pipeline-branch` general skills outside the pipeline, since they also work without a pipeline run, such as reviewing a change without an item. Related to `pipeline-skill-cleanup`.
- **Deterministic pipeline checks**: Move the pipeline rules a script can check out of prose and into scripts or hooks, such as whether a document has its required sections, whether a review changed anything apart from `## Findings` and whether relative links in an item's folder are broken. The model only follows instructions most of the time, and LLM reviews are the most expensive check and the easiest to get wrong.
- **Item size triage**: Let the Task stage mark a small item so the run skips or shortens the stages it does not need, such as Plan for a one-line fix. Right now every item goes through four stages with up to three review iterations each, however small the change.
- **Pipeline evals**: Keep a fixed set of items with known good results and rerun them after changing a stage definition, a skill or a convention, comparing results and `metrics.md`. Without such a set, there is no way to tell whether a wording change to the pipeline helped or hurt. Related to `execution-metrics`.
