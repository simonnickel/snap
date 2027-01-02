# User Review: Optional Stages

## Review 1

- **Source**: the user and the agent, comparing the result with an earlier run of the item
- **Found**: 1
- **Resolved**: A missing description is no longer checked for. `step-values.md` names the limit instead.

### 1.1 The rules for a missing description are more complicated than needed

- **Kind**: overcomplicated
- **Location**: `## Phase 1: Make` of `agents/skills/snap-pipeline-stage/SKILL.md`, `## Phase 1: Start` of `agents/skills/snap-pipeline/SKILL.md` and the `argument-hint` of the pipeline skills
- **Problem**: No document states what to do when the Task stage was skipped and the run ended before another stage recorded it. This is rare, but it adds a check to every stage, an argument to four skills and a check for the user.
- **Suggestion**: Remove these rules and name the limit in `step-values.md`, since the user is responsible for the configuration.
- **Resolution**: Fixed as suggested. This replaces the decision "Where does a resumed run get the description of an item whose task was skipped?" in `2-plan.md`: the user writes it into `1-task.md`. Trial 4 in `3-execution.md` tested the removed rules. The new way to resume was not tried.
