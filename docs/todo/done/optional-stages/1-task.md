# Task: Optional Stages

## Goal

- A level can leave out a stage between Task and Execution. Right now, this is only the Plan stage.

## Motivation

- Not every item needs the Plan stage. In an experiment with 4 runs per option and input, runs without it cost about a quarter less and passed every check. A small fix had no problem either way. A change with design decisions had more of them (5.5 instead of 3.5 per run), which can be chance.
- Leaving out a stage by level shows what the stage is worth, before it is removed for every run.

## Requirements

- The level sets which stages run, and the file with the values of an item shows it. Task, Execution and Handover always run.
- A stage that is left out still gets its document, which only says that it was skipped and by which level.
- A skipped stage counts as done, also when a resumed run gets another level. `metrics.md` shows it as skipped.
- The numbers of the documents and the skills stay the same, whichever stages run.
- A stage works from the documents that exist. What it needs from a stage that was left out is still decided and recorded, such as the approach or how the result is verified.
- `basic` leaves out the Plan stage. `standard` and `extended` keep it.

## References

- [design-stage](../../design-stage/) adds another stage that a level can leave out. It does not have to be done first.
- [step-values.md](../../../../agents/workflow/pipeline/step-values.md) describes the levels.
- "Is the Plan stage worth its cost?" in `docs/questions.md` of `snap-experiments` holds the evidence so far and names a prototype without the stage.

## Decisions

### How does a run mark a stage that was left out?

- **Source**: user
- **Options**:
  - A: Its document is missing.
  - B: Its document says that it was skipped.
- **Choice**: B
- **Reason**: It shows that the stage was left out on purpose. A resumed run needs no special rule, since it continues with the first stage without a committed document.
