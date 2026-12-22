# Experiments

What the experiments of `snap-pipeline-experiment` are for. They compare changes to the agent setup of the suite, such as to the pipeline, the conventions or the models it uses, and show whether a change leads to better results and at what cost.

The skill describes how to run an experiment, and [inputs](inputs/README.md) which changes its runs are asked to make. The record of each experiment goes into `docs/experiments/records/<name>/` of the repository its runs work in, such as `snap-style`. To keep all records in `snap`, see the idea "Experiments across packages" in [ideas.md](../todo/ideas.md).

## Types of experiments

The skill and its script should make these types possible. They are soft requirements: they guide the design, but a type only has to be supported once an experiment needs it.

| Type | Question | What the skill has to allow |
|---|---|---|
| Value of the pipeline | Is the result better than that of a plain session, and from which size of change? | Runs without the pipeline that are compared by the same measures |
| Models and effort | Which model and effort give the best result for their cost? | A model and an effort per run |
| Models per step | Is a smaller model enough for some steps, such as reviews? | A model and an effort per step of a run |
| Structure of the pipeline | Is each stage and each round of reviews worth its cost? | Runs that skip or limit a part of the pipeline |
| Instructions | Does a rule, a convention or a skill improve the result? | Runs with another version of the instructions, or without a part of them |
| Detail of the input | How much does a detailed task improve the result over an idea? | The same change as an idea and as a task, such as one an earlier run wrote |
| Repeatability | How much do the results of the same option differ? | Several runs of the same option |
| Documentation of a package | Can an agent use a package correctly from its documentation alone? | Runs that see the documentation of a package, but not its source |

## Comparing options

- An option differs from the baseline in one thing, so a difference can be explained.
- The results come first, as described in [Judging a result](#judging-a-result). Cost and time come second.

## Judging a result

Only the finished change is judged, not the documents of the stages. What a good task or plan looks like is not defined, since a good one leads to a good change. The exception is a flawed idea, where what the run says about the idea is judged as well.

- **Checks** — Facts that hold for any design, taken from the idea, the source or the conventions. They are written before the first run of their input in an experiment, so no result of its runs there influences them. A check that only holds for one solution does not belong there.
- **Preference** — Everything else, such as which API is nicer. The user compares the changes without knowing which option made them, and the judgment counts as an opinion.

New problems a change introduces count as well, and so does the work a run leaves to the user in `## Checks for the user` of its handover.
