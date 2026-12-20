# Plan: Pipeline Experiments

## Approach

- One script, `experiment.py` in `agents/skills/snap-pipeline/scripts/`, next to `metrics.py`, with two commands that only coordinate:
  - `run` starts a set of runs of the same input for each option of an experiment.
  - `compare` writes the comparison of an experiment, grouped by option.
- An experiment is a folder `docs/pipeline/experiments/<experiment>/` in the checkout the script is started from. It holds:
  - `options.json`, the options to test, written by hand before `run`. An option has a label, and optionally instructions appended to the prompt of the run, such as "Start every review subagent with the model `sonnet`.", a model and an effort for the session. An option without instructions, model and effort serves as the baseline.
  - `runs.jsonl`, the record of what each run ran with, one JSON object per run, appended by `run`.
  - `comparison.md`, the comparison, written as a whole by `compare` and marked as generated, like `metrics.md`.
  - Notes written by hand, such as those of `pipeline-test-runs.md`, under any name.
- Runs join an experiment by naming it, so calls from different commits, such as one with a change to the skill text installed, add to the same experiment. The record holds the commit of each run.
- The record of a run holds its option as it was run, the input, the commit its branch starts from, the version of Claude Code and the session id that `run` gives the session. It is written before the run starts, so a run that is interrupted or still running is part of the experiment.
- `compare` finds the branch of each run through its session id: `metrics.py` records the sessions of a run in `metrics.md`, which the run commits on its branch. It searches the committed `metrics.md` files under `docs/todo/` of the local `pipeline/` branches for the session id with `git grep`, and reads `metrics.md` and `4-handover.md` from that branch with `git show`, so it needs no checkout of the branch. Verified on the branch `pipeline/inert-modifier-reference-baseline-2`: `git grep -l <session> <branches> -- 'docs/todo/*metrics.md'` finds its `metrics.md`, also below `done/`.
- Each run is a headless session, started the way the baseline runs were, verified in the transcript of `pipeline/inert-modifier-reference-baseline-2`: `claude -p` in the workspace folder with the prompt `/snap-pipeline <input>` and the mode, in the permission mode `auto`.
- A session loads the global layer and the skills as installed from the main checkout, whichever checkout the script is started from, since `~/.claude/CLAUDE.md` links to the main checkout and the skills are copies. An option tests a change through its instructions. A change to the skill text is tested by hand, by installing it with `setup.sh` before `run`.
- A session started by `run` from inside a Claude Code session inherits its environment, but sets `CLAUDE_CODE_SESSION_ID` to its own id. Verified with `claude -p --session-id <id>` started from a session through its Bash tool: `printenv CLAUDE_CODE_SESSION_ID` in the child printed the given id, not the one of the calling session. So `metrics.py` in a run records the run's own session, and `run` passes the environment on unchanged.

## Steps

1. Add `agents/skills/snap-pipeline/scripts/experiment.py`, runnable with the system Python 3.9 like `metrics.py`, with a module docstring that states:
   - The usage of both commands and the format of `options.json`.
   - The layout of an experiment's folder.
   - That an experiment ends with a `compare`, a judgment of the handovers and changes of the runs in the notes and a commit of its folder, before the branches and worktrees of its runs are cleaned up. `comparison.md` then holds the only copy of their metrics and checks, a later `compare` would replace their rows with ones without a branch, and its links to the handovers break once the worktrees are removed, which is accepted as for any entry kept for reference.
2. `run <experiment> <input> [--runs <n>]`:
   - Reads the options from `options.json` of the experiment and starts `--runs` runs for each option, one after the other.
   - For each run, appends its record to `runs.jsonl` and starts the session with `--session-id`, the option's `--model` and `--effort` where it sets them, and `--permission-mode auto`, in the workspace folder, the parent of the main worktree.
   - The prompt passes the input to `snap-pipeline` and states the autonomous mode, that the item belongs to the checkout the script is started from and its branch starts from its current commit, that the run starts a new branch even if a worktree already works on the item, and that it follows the skills without asking. The option's instructions follow.
   - The output of each session goes to the script's output. A session that fails does not stop the later runs, and the script ends with a failure status if any did.
3. `compare <experiment>` writes `comparison.md` with a section per option, holding its instructions, model and effort and a table with one row per run of that option, in the order of the record:
   - What the run ran with: the commit and the input.
   - From the `## Summary` of `metrics.md`: the time and cost of the total and the findings and iterations per stage.
   - From the `## Steps` of `metrics.md`: the cost per kind of step (make, review including check, resolve and main session) and the models that ran each kind, so the row shows whether the run followed its option.
   - The `## Checks for the user` of `4-handover.md`.
   - The branch and the path of the handover, readable with `git show` as long as the branch exists. While the branch has a worktree in `.worktrees/`, the path links to the handover there.
   - `metrics.md` is read by the names of the rows and columns of its tables, since each run writes it with the `metrics.py` of its own commit. A value the file of a run lacks is shown empty and the run is marked, instead of failing the comparison. A run whose start commit in `metrics.md` differs from the commit of its record is marked.
   - A run without a branch, a run whose session id is found on several branches and a run without `4-handover.md` get a row that says so, instead of failing the comparison.

## Verification

- In a scratch clone of the repository, with a stub `claude` on the `PATH` that records its arguments and working folder and commits a `metrics.md` in the current format, with the session id it was given and a `## Steps` table with several models, and a `4-handover.md` on a new `pipeline/` branch:
  - `run` with an `options.json` of two options, one of them the baseline, and `--runs 2` appends four records with the option, the input, the commit, the version and distinct session ids, and starts four sessions in the workspace folder, with the model, the effort and the instructions of each option in the options and the prompt.
  - `compare` lists the runs grouped by option, with their metrics, their cost and models per kind of step, their checks for the user and a link to each handover that resolves from `comparison.md`. A record whose session id is on no branch, one that matches two branches and a `metrics.md` that lacks a row get the rows and marks of step 3.
- `run` and `compare` write only `docs/pipeline/experiments/<experiment>/` of the checkout, and `compare` reads only the options, the record, `metrics.md` and `4-handover.md` of each run, checked by reading the script.
- A real experiment, such as the fresh baseline of the inert modifier reference against an option with the reviews on Sonnet, is left to the user at the handover, since a run costs about 13 minutes and 1.9M weighted tokens.

## Out of scope

- Checks a script can do on the result of a run, such as a build or a required section, as the task leaves them for later.
- Checks or records of the pipeline a session loads, such as the commit of the main checkout or the result of `setup.sh --check`. The commit in the record of a run is the one its branch starts from, not the one of the installed pipeline, which differs when the run starts from a worktree, when the main checkout has moved since the last `setup.sh` or when the working tree holds uncommitted changes. The options of the experiments the work started for, such as models per step, do not depend on the installed pipeline, and a change to the skill text is installed by hand, so the notes of the experiment record it.
- Runs in parallel. They would compete for the same branch names and rate limits, which also distorts their time.
- Runs on items of a package other than `snap`. Their branch starts from the package's own repository, whose commit the record does not hold.
- Moving the notes of the inert modifier baseline runs into `docs/pipeline/experiments/`. Their comparison is abandoned, and a fresh baseline starts once the script exists.
- A guide to experiments in `docs/`. The usage and the layout are stated in the script's docstring, like those of `metrics.py`, and `comparison.md` names the script that generates it.

## Decisions

### What does an experiment vary?

- **Source**: user
- **Overrides**: the model and the effort per call, `## Goal` of `1-task.md`.
- **Options**:
  - A set of options per experiment, each with instructions appended to the prompt and optionally a model and an effort, with runs of the same input for each option.
  - The model and the effort of the session per call, with a change to the skill text tested from a commit installed in the main checkout.
- **Choice**: A set of options per experiment.
- **Reason**: The experiments the work started for vary the models of the steps, such as reviews on Sonnet, which the model of the session cannot express and which a change to the skill text tests only after installing it for all sessions. Instructions per option test such a change without touching the installed pipeline, and the script stays a coordinator.

### Where are the options of an experiment given?

- **Options**:
  - In `options.json` of the experiment's folder, written by hand.
  - As arguments of each `run`.
- **Choice**: In `options.json`.
- **Reason**: Instructions are free text that is hard to pass as arguments, and the file keeps the options of an experiment with its record, so a later call runs the same options again.

### Is it one script or two?

- **Overrides**: the start script and the second script that compares, `## Goal` of `1-task.md`.
- **Options**:
  - One script with a `run` and a `compare` command.
  - Two scripts.
- **Choice**: One script with two commands.
- **Reason**: Both commands know the folder of an experiment and the format of its options and its record. One script keeps that knowledge in one place, without a shared module, and the task asks for the two functions, not for two files.

### How does the comparison find the files of a run?

- **Options**:
  - By the session id in the record, searched in the committed `metrics.md` of the `pipeline/` branches.
  - By a branch name that `run` gives the run in its prompt, as the baseline runs did.
  - By the branch that `run` finds after the session ends and adds to the record.
- **Choice**: By the session id.
- **Reason**: `run` already chooses the session id, and `metrics.py` records it on the branch of the run. A branch name in the prompt makes the run differ from a normal one, whose branch `snap-pipeline-branch` names from the item's id, which the input does not fix. A branch added after the session ends is lost when `run` is interrupted, while a record written before the run lets `compare` also find a run that was resumed or finished by hand.

### How does the record of a run look?

- **Options**:
  - `runs.jsonl`, one JSON object per run.
  - A Markdown table or list in `runs.md`.
- **Choice**: `runs.jsonl`.
- **Reason**: The input and the instructions of an option can be any text over several paragraphs, which a Markdown table cannot hold and a list makes hard to read back reliably. `comparison.md` is the readable view of the record.

### Where does the session of a run start?

- **Options**:
  - In the workspace folder, the parent of the main worktree.
  - In the root of the checkout.
- **Choice**: In the workspace folder, with the prompt naming the checkout the item belongs to.
- **Reason**: The user starts pipeline runs in the workspace folder, and so did the baseline runs, so the session loads the same instructions and settings as a real run. Paths in the skills, such as `snap/docs/todo/`, are written relative to it. Naming the checkout lets a run start from a worktree, whose commit the record holds.

### Does a run record the version of Claude Code?

- **Options**:
  - Yes, in its record.
  - No, only what the task lists.
- **Choice**: Yes.
- **Reason**: An update of Claude Code between the runs of an experiment can change the result as much as an option, and the version cannot be told afterwards from the files the comparison reads.

## Findings

### Review 1

- **Found**: 3
- **Resolved**: `compare` reads `metrics.md` by its row and column names and marks a run with a missing value, the workflow ends an experiment with a `compare` and a commit before its branches are cleaned up, and the approach records that a run gets its own session id in its environment.

#### 1.1 `compare` reads `metrics.md` files written by different versions of `metrics.py`

- **Kind**: correctness
- **Location**: `## Steps`, step 3, the bullet on what is read from `metrics.md`
- **Problem**: An experiment compares runs started from different commits, and each run writes its `metrics.md` with the `metrics.py` of its own commit. A change under test can change `metrics.py` or the format of `metrics.md`, as happened between the baseline runs and the current script (finding 1.3 of `1-task.md`: a `Start` row, a `Commits` column counted from git commands, no `Main session` row). Step 3 reads the total, the findings, the iterations and the share of the main session from `metrics.md` without saying what happens when a run's file lacks a row or column, such as `Main session`, so `compare` can fail or show a wrong value for the runs before the change.
- **Suggestion**: State that `compare` reads the `## Summary` table by its column and row names, shows an empty cell and marks the run where a value is missing, and does not fail. Add a record in an earlier format to the verification.
- **Resolution**: Fixed as suggested, in step 3. The verification uses the `metrics.md` of `pipeline/inert-modifier-reference-baseline-2` as the earlier format.

#### 1.2 A `compare` after the branches are cleaned up overwrites the record of an experiment

- **Kind**: correctness
- **Location**: `## Approach`, the folder of an experiment, and `## Steps`, step 3, the bullets on the link to the handover and on a run without a branch
- **Problem**: The record of an experiment is kept for reference in `docs/pipeline/experiments/`, but `comparison.md` holds the only copy of the metrics and checks of each run, and `runs.jsonl` holds only what the run ran with. `compare` writes `comparison.md` as a whole from the branches, so a `compare` after the user deletes the branches of the runs replaces each row with one that says the run has no branch, and the data is lost. The links through `.worktrees/` break once a worktree is removed. The plan states neither when `comparison.md` is final nor how its data outlives the branches.
- **Suggestion**: State in the workflow of the docstring that the experiment ends with a `compare` and a commit of its folder before the branches of its runs are cleaned up, or let `compare` keep the earlier row of a run whose branch is no longer found.
- **Doubt**: The branches are only cleaned up by hand, and a deleted row can be restored from git once the folder is committed.
- **Resolution**: Fixed with the first option, in the workflow of step 1. Keeping earlier rows in `compare` would make `comparison.md` partly a source instead of a generated file, while a commit before the cleanup keeps it final and restorable.

#### 1.3 The environment of a session that calls `run` reaches the sessions of the runs

- **Kind**: correctness
- **Location**: `## Steps`, step 2, the bullet on starting the session
- **Problem**: The task requires that runs do not share context with a session (issue 5 of the test run notes). The script is likely called from a Claude Code session through its Bash tool, which passes its environment, such as `CLAUDE_CODE_SESSION_ID`, to each `claude -p` it starts. `metrics.py` takes the session of a run from `$CLAUDE_CODE_SESSION_ID` when no session is recorded, so the calling session can be counted toward a run if the child does not set the variable itself. The plan does not state which environment a run gets, and the stub of the verification cannot show what a real session does with it.
- **Suggestion**: Start each session without the variables of a calling Claude Code session, or verify with a short real `claude -p --session-id <id>` that `$CLAUDE_CODE_SESSION_ID` in the run is the given id, and record the result in `## Approach`.
- **Doubt**: Claude Code most likely sets `CLAUDE_CODE_SESSION_ID` for its own session, which overrides the inherited value, and `metrics.md` records the given session id from its first call.
- **Resolution**: Fixed with the second option. A short `claude -p --session-id <id>` started from this session printed the given id, so the doubt holds and the environment is passed on unchanged. The result is recorded in `## Approach`.

### Review 2

- **Scope**: The changes of the resolve of review 1 and how they fit the rest of the document.
- **Found**: 1
- **Resolved**: The workflow judges the handovers before the cleanup, and each row keeps the branch and the path of its handover as a pointer once its link breaks.

#### 2.1 The committed comparison links to worktrees that the cleanup removes next

- **Kind**: correctness
- **Location**: `## Steps`, step 1, the bullet on the end of an experiment, and step 3, the bullet on the link to the handover
- **Problem**: The fix of 1.2 makes the `comparison.md` committed before the cleanup the final record of an experiment, but step 3 links each run to its handover through its worktree in `.worktrees/`. The cleanup that follows the commit removes those worktrees, so every link in the kept record breaks right after it becomes final. The record then holds only the `## Checks for the user` of each handover, while the result is judged from the whole handover (`### How is the result of a run judged?` of `1-task.md`). Finding 1.2 named the broken links, but its resolution covers only the rows.
- **Suggestion**: State in the workflow of step 1 that the handovers of the runs are judged, or copied into the experiment's folder, before the cleanup, or accept the broken links in the workflow and state that the branch and the path of each handover in the row stay as a pointer.
- **Doubt**: An entry of a folder kept for reference stays unchanged even when its links go out of date, as `documentation.md` states, and the handovers can be restored from git as long as the branches are kept or merged.
- **Resolution**: Fixed with both options combined: the workflow of step 1 judges the handovers before the cleanup and records the judgment in the notes, and step 3 shows the branch and the path of each handover in every row, linked only while the worktree exists. Copying the handovers was not chosen, since it duplicates documents that the branches hold.

### Review 3

- **Found**: 1
- **Resolved**: `run` refuses a detached `HEAD`, and the workflow checks out a temporary branch at the commit under test, so the item's branch starts from it.

#### 3.1 A run from a detached main checkout leaves `snap-pipeline-branch` without a start branch

- **Kind**: correctness
- **Location**: `## Approach`, the bullet on the checkout `run` runs from, and `### Where does a run take the pipeline from?`
- **Problem**: The decision accepts that testing a change on a branch needs the main checkout at its commit, "such as detached", since the branch under test is checked out in its own worktree and git does not check out one branch in two worktrees. `snap-pipeline-branch` notes "the current branch as the start branch" and creates the item's branch "from the start branch", so with a detached `HEAD` it has no start branch to note. A session that resolves this by taking the default branch starts the run from `main` instead of the commit under test, which breaks the requirement that each run branches from the commit the script is started from. Step 3 only marks the mismatch afterwards, when the run has already cost about 13 minutes.
- **Suggestion**: State in the prompt of step 2 that the item's branch starts from the current commit of the checkout, also when it is detached, or let the workflow of step 1 check out a temporary branch at the commit under test instead of a detached `HEAD`. Cover it in the verification with the stub checkout detached.
- **Doubt**: `git worktree add -b <branch> <path>` starts from `HEAD` when no start point is given, so a session that follows the skill literally starts from the right commit, and the mark of step 3 shows a run that did not.
- **Resolution**: Fixed with the second option, enforced by `run`: the workflow of step 1 checks out a temporary branch at the commit under test, and step 2 refuses a detached `HEAD`, covered in the verification. A prompt that tells the run where its branch starts was not chosen, since it makes the run differ from a normal one, as `### How does the comparison find the files of a run?` avoids for the branch name.

### Review 4

- **Scope**: The changes of the resolve of review 3 and how they fit the rest of the document.
- **Found**: nothing

### Review 5

- **Source**: user
- **Found**: 1
- **Resolved**: The plan is reworked around a set of options per experiment, in `options.json` of its folder, with runs of the same input for each option. `compare` groups the runs by option and shows the cost and models per kind of step. The checkout requirement, the refusals and the temporary branch of reviews 1 and 3 are dropped, and the verification uses a stub in a scratch clone only.

#### 5.1 The script does too much for what the experiments need

- **Kind**: user feedback
- **Location**: whole plan
- **Problem**: The user wants a much simpler script: it takes the instructions, the run to do, and a set of options to test, and only coordinates a set of runs for each option and their comparison. The experiment the work started for is different models in the stages, such as reviews on Sonnet, which the plan's `--model` cannot express, since it sets one model for the whole session, and which the plan otherwise tests only as a change to the skill text, checked out in the main checkout and installed for all sessions with `setup.sh`. The plan also compares the share of the main session but not the cost by step kind, which was the key number for choosing models in the baseline runs, with reviews at 36 to 46% of the cost.
- **Suggestion**:
  - An option has a label, extra instructions appended to the prompt of the run, such as "Start every review subagent with the model `sonnet`.", and optionally a model and an effort for the session. An option without extra instructions serves as the baseline. `run` starts the given number of runs for each option, one after the other.
  - The record of a run holds its option, besides what it holds now.
  - `compare` groups the runs by option and adds, from the `## Steps` table of each `metrics.md`, the cost per step kind (make, review, resolve, main session) and the models that ran per step kind, so it shows whether a run followed its option.
  - Drop what only serves testing a change to the skill text: the workflow of checking out a commit under test in the main checkout on a temporary branch, the refusals before a run and the `setup.sh --check` requirement. A change to the skill text is run by hand from a checkout with the change installed, and the record still holds the commit.
  - Drop the verification against the earlier format of `metrics.md` of the baseline branches and the scratch clone with its own `HOME`. A stub `claude` on the `PATH` in a scratch clone is enough. Reading `metrics.md` by the names of its rows and columns stays.
  - Record the user's choice as a decision with the user as its source, and adjust the decisions this changes.
- **Resolution**: Fixed as suggested, in `### What does an experiment vary?`, and `### Where are the options of an experiment given?` decides that the options live in `options.json` of the experiment's folder. `### Where does a run take the pipeline from?` is removed with the checkout requirement, which also drops the fixes of 3.1 and the earlier-format verification of 1.1. The prompt names the checkout the item belongs to, so a run can start from a worktree, as `### Where does the session of a run start?` now states.

### Review 6

- **Scope**: The changes of the resolve of review 5 and how they fit the rest of the document and the task.
- **Found**: 1
- **Resolved**: The plan states that the recorded commit is the one the run's branch starts from, not the installed pipeline, and leaves recording the installed pipeline to the notes of the experiment.

#### 6.1 The commit of a run's record does not show the pipeline the run loaded

- **Kind**: weak reason
- **Location**: `## Approach`, the bullets on the record of a run and on the installed pipeline, and `## Out of scope`, the bullet on checks of the loaded pipeline
- **Problem**: With `### Where does a run take the pipeline from?` removed, a run can start from any checkout, such as a worktree, and its record holds the commit of that checkout. The session loads the global layer and the skills as installed from the main checkout, so the recorded commit and the pipeline that ran differ whenever the run starts from a worktree, the main checkout has moved since the last `setup.sh`, or the working tree holds uncommitted changes. The task requires the record to show what a run ran with, "so runs before and after a change can be told apart" (`## Requirements` of `1-task.md`). The out-of-scope bullet accepts this with "the record holds the commit", which is the value that can be wrong, so the reason does not hold. Dropping the refusals of review 5 is the user's choice, but nothing in the record shows a run whose installed pipeline does not match.
- **Suggestion**: Let `run` add to the record, without refusing, the commit of the main checkout and whether `agents/setup.sh --check` of it passes, and whether the working tree of the checkout the script is started from has uncommitted changes, and let `compare` mark a run whose installed pipeline is not in sync. Or keep the scope and state the limitation and its reason in the out-of-scope bullet: the recorded commit is that of the item's branch, not of the pipeline, which the notes of the experiment record by hand.
- **Doubt**: The user asked for a much simpler script, and a change to the skill text is tested by hand anyway, so the person running the experiment knows what is installed. The options of the experiment's main use, models per step, do not depend on the installed pipeline.
- **Resolution**: Fixed with the second option, in `## Out of scope` and the bullet on the record in `## Approach`, since the doubt holds: the user asked for a much simpler script, and the options of the experiments it is for do not depend on the installed pipeline.
