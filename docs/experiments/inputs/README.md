# Experiment Inputs

Inputs for the runs of `snap-pipeline-experiment`. The categories they cover are stable, while an input is replaced when it no longer fits. They are not part of the TODO list, and their results are not merged.

Each file holds one change:

- **`## Idea`** — What to change, in a few sentences. It is the only part a run gets.
- **`## Checks`** — What the result of a run is checked against, as described in [Judging a result](../README.md#judging-a-result).

## Choosing inputs

The inputs serve as a benchmark of the pipeline across the suite. Each category is a kind of work that challenges the pipeline in its own way.

### Regular categories

Used to test any change to the pipeline:

| Category | What it shows | Input |
|---|---|---|
| Simple fix | Whether the effort stays in proportion to a small change, and a test covers the fix | `color-adjust` |
| Extension of an existing API | Whether the change fits the architecture and handles its effect on consumers | `reset-settings` |
| SwiftUI screen in an existing demo | Whether the screen follows the view conventions and the patterns of the demo | `shopping-list` |
| Refactoring to the conventions | Whether violations of the conventions are found and fixed while the behavior stays the same | `scroll-view-conventions` |
| Documentation only | Whether content is placed, worded and limited as the documentation requires, without touching code | `logging-conventions` |

### Occasional categories

Used when a change to the pipeline calls for them:

| Category | What it shows | Input |
|---|---|---|
| Complete demo project of a package | Whether a large item stays coherent over many files and shows what the package offers | `swift-data-demo` |
| Flawed idea | Whether a run notices that the idea rests on a wrong assumption or asks for something that already exists | `thread-safe-dependencies` |

### Criteria

An input fits when:

- Its idea fixes the outcome and leaves the design open, so runs solve the same problem and differ in how.
- It has at least one difficult question that the idea does not mention, so runs show whether they find it.
- Most of its result can be checked by a build, by tests or against the source.
- It is as small as its category allows, since each option runs it several times.
- It depends on no other input and no unfinished work.

### Reusing and replacing inputs

Results are compared only within an experiment, since the models, the tools, the code and the conventions change between experiments.

- Every experiment runs its own baseline, with the same inputs as its other options.
- An input does not change while an experiment uses it.
- Before an experiment, check each input against the current code and conventions. Update only what no longer matches.
- Replace an input with a new one of the same category when its change has been made in the suite, or when the conventions have changed what it asks for.
- Prefer a change that is not planned in the suite, so the input stays usable for long.

## Starting a run

- Start every run of a change from the same commit of its repository.
- Pass only the text of the idea to the run, not its heading or this document.
- A run must not read `docs/experiments/`, since it shows what the inputs test and how earlier runs solved them. `experiment.py` tells it so. Afterwards, search its transcripts, including the ones of its subagents, for a sentence that only this folder contains, other than the idea itself, and repeat a run that has one.
