# Task: Optional Stages

## Goal

- A level can leave out the Design stage, the Plan stage or both.

## Motivation

- Not every item needs both stages. In an experiment with 4 runs per option and input, runs without the Plan stage cost about a quarter less and passed every check. A small fix had no problem either way. A change with design decisions had more of them (5.5 instead of 3.5 per run), which can be chance.
- Leaving out a stage by level shows what the stage is worth, before it is removed for every run.

## Requirements

- The level sets which stages run, and the file with the values of an item shows it. Task, Execution and Handover always run.
- A stage that is left out still gets its document, which only says that it was skipped and by which level. A resumed run therefore continues after it.
- The numbers of the documents and the skills stay the same, whichever stages run.
- A stage works from the documents that exist. What it needs from a stage that was left out is still decided, such as the approach or how the result is verified.
- Execution has a way to handle an item whose approach turns out to be unclear.
- `basic` leaves out the Plan stage. `standard` and `extended` keep both.

## References

- Waits for [design-stage](../design-stage/).
- [step-values.md](../../../agents/workflow/pipeline/step-values.md) describes the levels.
- "Is the Plan stage worth its cost?" in `docs/questions.md` of `snap-experiments` holds the evidence so far and names a prototype without the stage.
