# Pipeline

The pipeline defines how to move an item of the TODO list from an idea to a finished change.

## Goals

- **Resumable** — The work can be continued from the documents alone.
- **Verifiable** — The result of each stage can be checked against the documents of the earlier stages.
- **Traceable** — Decisions are recorded with their reasons.
- **Self-improving** — Knowledge gained while working flows back into the documentation.

## Stages

An item moves through the stages in order.

1. **Task** — Define what to do and the necessary context.
2. **Plan** — Decide how to reach the goal of the task.
3. **Execution** — Make and document the change that the plan describes.
4. **Handover** — Finalize the item and present the finished change to the user.
5. **User Review** (optional, manual) — The user checks the finished change before it is merged, and the problems found are recorded. A run ends before it.

The definition of each stage in [stages/](stages/) is the main source for the stage. Each of its sections has a role:

- **`## Input`** — What the stage starts from.
- **`## Output`** — What the stage produces. Its `### Document` states what each section of the stage's document holds.
- **`## Approach`** — How to work on the stage.
- **`## Review criteria`** — What a review of the stage flags.

### Working on a stage

- A stage changes only what its definition describes and the TODO list.
- Work that is out of scope of the item goes to the TODO list.
- The level of the item sets which stages run, the limit of review iterations of a stage and the model and the effort of its subagents, as described in [step-values.md](step-values.md).
- No stage before the User Review pushes, merges or cleans up the item's branch.
- A stage resolves only the findings of its own review, as described in [resolving-findings.md](../resolving-findings.md).
- A check the agent cannot do, such as whether an animation runs smoothly, is left to the user at the handover.
- The change is everything on the branch since the start commit, committed or not. Without a start commit, it starts where the branch diverged from the default branch.

### Skipped stages

The level can leave out any stage of a run, also several or all of them, as described in [step-values.md](step-values.md).

- The document of a skipped stage holds only its title and a line that says so and names the level. Nothing else of the stage's output is made.
- The stage counts as done from then on, also when a resumed run gets another level.
- The other stages work from the documents that exist:
  - What a stage needs from a skipped one, such as the goal, the approach or the checks that verify the result, it decides itself before it builds on it, and records it in its own document.
  - Where a definition, a review criterion or a skill refers to the document of a skipped stage, what the other documents record in its place applies.

### Shared review criteria

What a review checks in the result of every stage, in addition to the review criteria of its definition:

- **Missing output**: the stage does not produce what its definition describes, including its document, or does not record what it had to decide in place of a skipped one.
- **Missing section**: a required section of the document is missing.
- **Open question**: the document has an open question, other than one the item exists to answer.
- **Contradicts earlier stage**: the result of the stage contradicts the documents of earlier stages, and no decision records why.
- **Missing decision**: a decision worth recording, as described in [recording-decisions.md](../recording-decisions.md), is missing from `## Decisions`.
- **Unneeded decision**: a recorded decision is not worth recording, or it answers a question the stage does not need.
- **Weak reason**: the reason of a recorded decision does not hold.

## Documents

Each stage that runs writes a document in the folder of the item, as its definition describes.

- It is titled with its stage and the title of the item, such as `Plan: Error Handling`. The Task stage sets the title of the item.
- It does not name the hash of a commit on the item's branch, since such a commit changes when it is amended.
- It can contain sections beyond those its definition requires, where needed, such as:
  - **`## Decisions`** (optional) — Each decision made in the stage, as described in [recording-decisions.md](../recording-decisions.md).

### Findings

- The findings of each review of a stage, except the one by its author, go into a file next to its document, as described in [recording-findings.md](../recording-findings.md), so that recurring problems point to what the documentation lacks.
- The file is named and titled after the document, such as `2-plan-findings.md` with the title `Plan Findings: Error Handling`.

### Research

- Research a stage builds on goes into a file of its own in the folder of the item, named by its topic.
- It states how the results were found, so they can be checked and repeated.
- The document of the stage references the file instead of repeating its results.
