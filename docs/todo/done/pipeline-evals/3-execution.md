# Execution: Pipeline Experiments

## Verification

- **Stub run and compare**: passed, on the script as committed in `c010431`, which the amends into `f3580d6` changed only in its docstring, run from a scratch clone of the item's branch at that commit, in a scratch workspace folder, with a stub `claude` on the `PATH` that records its arguments and working folder, and that commits a `metrics.md` with the session id it was given, a `## Steps` table with `claude-opus-5-5` and `claude-sonnet-5`, and a `4-handover.md` on a new `pipeline/` branch with a worktree:
  - `run demo <input> --runs 2` with an `options.json` of a baseline and an option with two lines of instructions, a model and an effort appended four records with the option, the input, the full commit, the version and distinct session ids, and started four sessions in the workspace folder. Each session got `/snap-pipeline <input>` alone as its prompt, the notes on the run in `--append-system-prompt`, `--session-id` and `--permission-mode auto`. The other option's sessions also got its instructions after the notes in `--append-system-prompt`, `--model` and `--effort`. A stub session that exited with status 3 did not stop the later run, and the script ended with status 1 and named the failed session.
  - `compare demo` wrote `comparison.md` with a section per option, holding its instructions, model and effort, and a row per run with the commit and version, the input, the time and cost of the total, the findings and iterations per stage, the cost and models per kind of step, the checks for the user and the branch and path of the handover. The review cost of the second option showed `claude-sonnet-5`. The link of a run whose branch has a worktree resolved from the folder of `comparison.md`. The run whose worktree was removed showed the branch and path without a link.
  - Marks: a record whose session is on no branch, one whose session is on two branches, a `metrics.md` without the main session in `## Steps`, a start commit that differs from the record and a branch without `4-handover.md` each got their row and mark, without failing the comparison.
  - On the version before the fix of 1.1, which changed only how `run` passes the prompt: a second `run` call added to the same experiment and the next `compare` listed all runs, a record of an option no longer in `options.json` got a section of its own. The checks of the next two bullets also ran only on that version.
  - Beyond the plan, on the same earlier version: a record with the session of `pipeline/inert-modifier-reference-baseline-2`, whose `metrics.md` is in an earlier format below `done/`, got a full row, read from the branch with `git show`.
  - Errors, on the same earlier version: a missing experiment folder, a missing or duplicate label, a missing `claude` and `--runs 0` stop the script with a message before any record is written.
- **What the script writes and reads**: passed, checked by reading the script. `run` writes only `runs.jsonl` and `compare` only `comparison.md` of `docs/pipeline/experiments/<experiment>/`. `compare` reads `options.json`, `runs.jsonl` and, through `git grep` and `git show`, `metrics.md` and `4-handover.md` of each run, apart from the list of branches and worktrees it finds them through. The scratch clone's `git status` showed only the experiment's folder.
- **Python 3.9**: the scratch runs used the system `python3` 3.9.6.
- **Left to the user**: a real experiment, such as the fresh baseline of the inert modifier reference against an option with the reviews on Sonnet, since a run costs about 13 minutes and 1.9M weighted tokens.

## Decisions

### How does a row show the findings and iterations of a stage?

- **Options**:
  - `Plan 7 / 2`, findings and iterations separated by a slash.
  - `Plan 7 (2)`, the iterations in parentheses.
- **Choice**: A slash, explained in the legend of `comparison.md`.
- **Reason**: The iterations cell of `metrics.md` can hold its own parentheses, such as `1 (limit, unreviewed)`, which nested parentheses make hard to read.

### Where does `compare` take the option of a section from?

- **Options**:
  - From the record of the first run of the label, with later runs of the label marked if they ran with a different option.
  - From `options.json`.
- **Choice**: From the record, falling back to `options.json` for an option without runs.
- **Reason**: `options.json` can change between calls, while the record holds the option as it was run. A record whose label is no longer in `options.json` still gets a section.

### How does a run tell the input from how to run it?

- **Options**:
  - The input alone as the argument of `/snap-pipeline`, with the notes on the run and the option's instructions appended to the system prompt with `--append-system-prompt`.
  - One argument of `/snap-pipeline` that names the input explicitly and states that the text after it is an instruction for the run.
- **Choice**: `--append-system-prompt`.
- **Reason**: The skill passes the idea or the description of a new item to the Task stage, which can take the whole argument as the description. Outside the argument, the instructions cannot become part of the item, and the prompt is the same for every option. Claude Code records the appended system prompt with the session and sends it again on a resume, until the conversation is compacted, as `--system-prompt-snapshot` of `claude --help` (2.1.353) states for its default. A run resumed after a compaction loses the notes and the instructions, which the docstring states.

## Metrics

- **Build and test failures**: none. The repository has no build or tests for the scripts. The verification in the scratch clone ran on the first attempt apart from two changes to the output: nested parentheses in the findings cell and a handover path shown for a branch without `4-handover.md`.

## Findings

### Review 1

- **Found**: 2
- **Resolved**: The notes on a run and the option's instructions reach the session through its system prompt instead of the argument of `/snap-pipeline`, and the verification states that it ran on the committed script.

#### 1.1 The instructions of an option reach the Task stage as part of the input

- **Kind**: correctness
- **Location**: `agents/skills/snap-pipeline/scripts/experiment.py`, `prompt`
- **Problem**: `prompt` puts the input, the notes on the mode, the checkout and the experiment and the option's instructions into one argument of `/snap-pipeline`. `snap-pipeline` takes its item from the arguments and, for a new item, passes "the idea or the description it starts from" to `snap-pipeline-stage`. For an idea or a task description as input, the Task stage can take the whole argument as the description, so a task written in a run of the option `sonnet-reviews` can hold "Start every review subagent with the model sonnet." or "This is a run of a pipeline experiment" as context or a requirement. The options then differ in the input of the Task stage, not only in how the run works, which is what the comparison is meant to isolate. A stub `claude` cannot show this, and the verification checks only that the instructions follow the prompt.
- **Suggestion**: Separate what the run is from how to run it in the prompt, such as by naming the input explicitly ("The input of the run is: ...") and stating that the text after it is an instruction for the run, not part of the item. Or pass the notes and the instructions with `--append-system-prompt` and keep the argument of `/snap-pipeline` to the input.
- **Doubt**: The baseline runs passed the mode the same way, and the main session most likely tells an instruction to itself from the description of an item. The effect shows in the task of a real run, which the handover leaves to the user.
- **Resolution**: Fixed with the second suggestion, in `### How does a run tell the input from how to run it?`. The docstring describes the prompt and the system prompt, and the verification reran on the fixed script.

#### 1.2 The verification does not state which version of the script it ran

- **Kind**: missing context
- **Location**: `## Verification`, **Stub run and compare**, and `## Metrics`
- **Problem**: The stub run is described as "in a scratch clone at `806b7ed`", the commit of the plan, which does not hold `experiment.py`, and `## Metrics` names two changes to the output after the first attempt. The document does not say that the script was taken from the worktree, nor whether the checks ran again after the two changes, so it cannot be told that the committed script `7245fbc` is the one that passed.
- **Suggestion**: State that the script of the worktree was copied into the clone and that the checks ran again on the version committed in `7245fbc`, or rerun them on that commit.
- **Doubt**: A rerun in this review on `7245fbc` with a stub `claude` gave the expected records, arguments, sections, links and the escaped `|` in a check, so the committed script passes the main checks either way.
- **Resolution**: Fixed with the second option: the stub checks ran again on `c010431`, the commit with the fix of 1.1, taken from a clone of the item's branch, and `## Verification` names the checks that ran only on the earlier version.

### Review 2

- **Scope**: The changes of the resolve of review 1 and how they fit the rest of the change.
- **Found**: 2
- **Resolved**: The reason of the decision on the system prompt rests on the documented behavior of Claude Code and names its limit at a compaction, which the docstring states, and the docstring paragraph is rewrapped.

#### 2.1 The instructions of an option are likely lost when a run is resumed

- **Kind**: weak reason
- **Location**: `### How does a run tell the input from how to run it?`, the reason, and `run_instructions` and `run` in `agents/skills/snap-pipeline/scripts/experiment.py`
- **Problem**: The reason states that "Claude Code sends the appended system prompt again when the run is resumed". `--append-system-prompt` is an argument of one invocation of `claude`, and the transcript of a session records its messages, not its system prompt, so a run resumed by hand with `claude --resume <session>`, as the plan expects for "a run that was resumed or finished by hand" (`### How does the comparison find the files of a run?` of `2-plan.md`), most likely continues without the autonomous mode, the checkout and the option's instructions unless the same argument is passed again. The rest of such a run then runs as the baseline, or asks for the mode, while its record still names the option. Neither the docstring nor the decision says how to resume a run, and the stub cannot show what a real resume does.
- **Suggestion**: Check with a short real `claude -p --append-system-prompt <text>` and a `claude -p --resume <session>` without it whether the text still applies, and correct the reason. If it does not, state in the docstring that a run is resumed with the same `--append-system-prompt`, such as by printing the full command of each run, or record the instructions in the record so a resume can take them from `runs.jsonl`.
- **Doubt**: Resuming a run by hand is rare, and the reason may hold for the version of Claude Code in use. The option's instructions in the prompt, as before the fix of 1.1, would also have survived only in the first message of the transcript.
- **Resolution**: Fixed by correcting the reason, without a real session, since this stage starts none. `claude --help` documents under `--system-prompt-snapshot` that by default the system prompt, an `--append-system-prompt` included, is recorded on the first request and sent as is on every later request and resume, until the conversation is compacted. The reason cites it and names the limit, and the docstring states that a run resumed after a compaction loses the notes and the instructions, in the docstring of `experiment.py`. Printing the command or recording it for a resume was not chosen, since a resume by hand is rare and the record already holds the option.

#### 2.2 A line of the docstring breaks the wrap of the others

- **Kind**: wording
- **Location**: `agents/skills/snap-pipeline/scripts/experiment.py`, module docstring, line 27
- **Problem**: The fix of 1.1 left the line "starts from the current commit of the checkout the script is started from. The record of a run is written before the session starts, so a run" at 141 characters, while the other lines of the docstring wrap at about 118, so the paragraph reads unevenly in an editor.
- **Suggestion**: Rewrap the paragraph to the width of the rest of the docstring.
- **Doubt**: No convention sets the width of a Python docstring, and the text is correct.
- **Resolution**: Fixed as suggested, together with the sentence of 2.1 in the same paragraph, in the docstring of `experiment.py`.

### Review 3

- **Found**: 1
- **Resolved**: The format of `options.json` in the docstring says that the instructions are appended to the system prompt.

#### 3.1 The docstring still appends the instructions of an option to the prompt

- **Kind**: self-contradiction
- **Location**: `agents/skills/snap-pipeline/scripts/experiment.py`, module docstring, the format of `options.json` (lines 10 and 11)
- **Problem**: The format of `options.json` describes `instructions` as "appended to the prompt of the run". Since the fix of 1.1, the prompt is `/snap-pipeline <input>` alone and the instructions are appended to the system prompt, as the paragraph on `run` of the same docstring and `### How does a run tell the input from how to run it?` state. Someone writing `options.json` from the format alone can expect the instructions to become part of the input, which is what the fix avoids.
- **Suggestion**: Say "appended to the system prompt of the run" in the format of `options.json`.
- **Resolution**: Fixed as suggested, in the docstring of `experiment.py`. No other mention of the prompt in the script or `3-execution.md` describes the instructions as part of it.

### Review 4

- **Scope**: The changes of the resolve of review 3 and how they fit the rest of the change.
- **Found**: 1
- **Resolved**: The resolutions name the script instead of a commit that a later amend replaces.

#### 4.1 The resolutions of review 2 name a commit the amend replaced

- **Kind**: outdated
- **Location**: `## Findings`, the resolutions of 2.1 and 2.2
- **Problem**: The fix of 3.1 was amended into the commit of the script, which is now `5008daa`. `## Verification` names the new commit, but the resolutions of 2.1 and 2.2 still say the fixes are "in the docstring of `experiment.py`", a commit that is no longer on the branch, so a reader cannot find the change they name.
- **Suggestion**: Name `5008daa` in both resolutions, or name the script instead of a commit, so a later amend does not outdate them.
- **Doubt**: A finding's resolution is a record of what happened at the time, and the only commit of the script on the branch is easy to find.
- **Resolution**: Fixed with the second option, in the resolutions of 2.1, 2.2 and 3.1. The commit stays only in `## Verification` and in 1.2, where it names the version that the stub checks ran on.

### Review 5

- **Found**: 1
- **Resolved**: The docstring states that the calls of one experiment start from the same working tree, and what a call from another checkout needs.

#### 5.1 Calls from different checkouts do not add to the same experiment

- **Kind**: missing context
- **Location**: `agents/skills/snap-pipeline/scripts/experiment.py`, module docstring, the paragraph on `run` ("Calls from different commits can add to the same experiment"), and `experiment_folder`
- **Problem**: The folder of an experiment is resolved in the working tree of the checkout the script is started from, and `runs.jsonl` is written there uncommitted. Since a run can start from a worktree (`### Where does the session of a run start?` of `2-plan.md`), the natural way to run "before and after a change", as the goal of `1-task.md` describes, is a `run` from the main checkout and a `run` from the worktree of the change. Each call then appends to its own `runs.jsonl` under the same experiment name, and each `compare` shows only the runs of its own working tree, without a mark. The docstring says only that calls from different commits can add to the same experiment, not that they have to start from the same working tree, such as the main checkout checked out at each commit.
- **Suggestion**: State in the docstring that the calls of one experiment start from the same working tree, or that its folder is copied or committed between them. Or let `run` and `compare` resolve the experiment folder in the main worktree, whichever checkout the commit is taken from.
- **Doubt**: The main use of the script is options at one commit, which one call covers. Two records of the same experiment are easy to notice and to join, since `runs.jsonl` has one line per run.
- **Resolution**: Fixed with the first option, in the docstring of `experiment.py`: the calls of one experiment start from the same working tree, and a call from another checkout needs the folder copied there and back, or committed, or starts an experiment of its own under the same name. Resolving the folder in the main worktree was not chosen, since it writes outside the checkout the script is started from, which `## Approach` of `2-plan.md` places the experiment in, and the doubt holds for the main use at one commit.

### Review 6

- **Scope**: The changes of the resolve of review 5 and how they fit the rest of the change.
- **Found**: nothing
