# Task: Optional Stages

## Goal

- A level can leave out any stage of a run.

## Motivation

- Not every item needs every stage. In an experiment with 4 runs per option and input, runs without the Plan stage cost about a quarter less and passed every check. A small fix had no problem either way. A change with design decisions had more of them (5.5 instead of 3.5 per run), which can be chance.
- Experiments can then show what a stage is worth, before a level leaves it out.

## Requirements

- The level sets which stages run, and the file with the values of an item shows it.
- Every stage can be left out, also several or all of them. The user is responsible for a useful configuration, so nothing restricts it.
- What is defined for a skipped stage holds for every stage, without naming a single one.
- A stage that is left out still gets its document, which only says that it was skipped and by which level.
- A skipped stage counts as done, also when a resumed run gets another level. `metrics.md` shows it as skipped.
- The numbers of the documents and the skills stay the same, whichever stages run.
- A stage works from the documents that exist. What it needs from a stage that was left out is still decided and recorded, such as the approach or how the result is verified.
- The review of a stage uses the documents of the earlier stages to check the result, but does not review them again.
- The existing levels keep all stages.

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

### Which stages can a level leave out?

- **Source**: user
- **Options**:
  - A: Only those the others can do without, such as the Plan stage.
  - B: Every stage.
- **Choice**: B
- **Reason**: Experiments can try every combination, and one rule holds for all stages. A needs a list of the allowed stages and a check for it.

### Does an existing level leave out a stage?

- **Source**: user
- **Options**:
  - A: Yes, `basic` leaves out the Plan stage.
  - B: No, until experiments show which stage is not worth its cost.
- **Choice**: B
- **Reason**: For a change with design decisions, it is not known yet whether leaving out the Plan stage leads to more problems.
