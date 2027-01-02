# Plan Findings: Optional Stages

## Review 1

- **Found**: 3 (wrong effect, missing decision, failing situation)
- **Resolved**: The second trial run works in a fresh clone. The single review of Execution in `basic` is a decision, and the one about an existing plan covers the draft of an interrupted run, which the report of the stage names.

### 1.1 The second trial run changes the clone it is copied from

- **Kind**: wrong effect
- **Location**: `### Trial runs`, run 2
- **Problem**: The first run sets up a worktree for its branch within the clone. The `.git` file of a linked worktree holds the absolute path of the repository, so in a copy of the clone it still points to the original. Tried out with `cp -R` and `git reset --hard` in the copied worktree: the branch of the original moved, the one of the copy did not. Run 2 would reset the branch of run 1 and lose its result, and its commits would go there as well. The links in `.snap/` and `.claude/skills/` are absolute too. In addition, `snap-pipeline` asks whether to continue in an existing worktree, which a headless run cannot answer.
- **Suggestion**: Create the state for run 2 without copying a worktree, such as with a fresh clone that has the branch of run 1 at the commit of the skipped `2-plan.md`, a new worktree for it and its own `setup-project.sh`. State that the prompt tells the run to continue in that worktree.
- **Resolution**: Fixed as suggested.

### 1.2 Keeping a single review without a plan is not recorded as a decision

- **Kind**: missing decision
- **Location**: `## Out of scope`, **More reviews of Execution in `basic`**
- **Problem**: With `basic`, the approach now gets no review before it is built, and Execution keeps its limit of one full review. The plan states itself that this combination is not tested, since the runs of the experiment used a limit of 3. This is a limitation that users of `basic` can run into and a choice the user may want to change. The handover lists only recorded decisions in `## Decisions to check`, so the user would not see it there.
- **Suggestion**: Move it to `## Decisions`, with a higher limit of Execution in `basic` as the other option and the reason for keeping 1.
- **Doubt**: The task asks only to leave out the stage in `basic`, so keeping the other values can be seen as following it instead of as a choice.
- **Resolution**: Fixed as suggested, see the decision "How often does `basic` review the Execution stage, now that no plan is reviewed before it?". The entry in `## Out of scope` is removed.

### 1.3 An unfinished plan of an interrupted stage is used as if it were a plan of the user

- **Kind**: failing situation
- **Location**: `## Decisions`, "What happens to a plan that already exists when the level skips the stage?", and `### 4. Skills`
- **Problem**: An uncommitted `2-plan.md` can also come from the run itself, when it was interrupted within the Plan stage. If it is then resumed with `--level basic`, the stage keeps the draft, which can be incomplete or have open findings in `2-plan-findings.md`. The run commits it, and Execution follows it as a finished plan. The decision considers only a plan the user made.
- **Suggestion**: Have the report of the skipped stage say that an existing document was kept and that it was not reviewed or finished by this run, or name the case in the decision as accepted.
- **Doubt**: It needs an interruption within the Plan stage together with a change to a level that skips it. Even a draft can be of more use to Execution than no plan.
- **Resolution**: Fixed with both suggestions. The report says that an existing document was kept, without judging its state, and the decision "What happens to a plan that already exists when the level skips the stage?" accepts the case. Telling a draft of a run from a plan of the user would need a rule of its own for a rare case.

## Review 2

- **Scope**: the changes of the latest resolve and how they fit the rest of the plan
- **Found**: nothing
