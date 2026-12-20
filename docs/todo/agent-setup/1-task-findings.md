# Task Findings: Agent Setup per Project

## Review 1

- **Found**: 5
- **Resolved**: The check covers an import that was not loaded, the approval dialog and an `AGENTS.md` without package-specific context are left to the Plan stage, the items on global settings are referenced and point back to this item, and **Generic agent support** no longer describes the current setup.

### 1.1 The one-time approval of the import is stated as fact, but is unverified

- **Kind**: contradictions
- **Location**: `### Enabling a project` of `## Setup`, and `## Instructions` of [claude-code-loading.md](claude-code-loading.md)
- **Problem**: `## Setup` states that the first session after enabling asks once to approve the import, and `## Requirements` asks `agent-setup.md` to document that approval. `claude-code-loading.md` states that how an interactive session asks for it is unverified, since the tests ran headless and could not answer a dialog. The setup of every project other than `snap/` relies on that approval reaching the user.
- **Suggestion**: Verify in an interactive session that Claude Code asks for the approval of an import in `CLAUDE.local.md` and record the result in `claude-code-loading.md`, or list the verification in `### Left to the Plan stage`.
- **Resolution**: Fixed with the second option. `## Setup` states the approval as expected, and `### Left to the Plan stage` lists its verification, since it needs an interactive session.

### 1.2 The status does not report an import that is not approved

- **Kind**: correctness
- **Location**: `### Status` of `## Setup`
- **Problem**: The status reports broken local files because a session then misses instructions without a sign. An import of `CLAUDE.local.md` that is not approved, because the approval was declined or not yet given, has the same effect: the import is not loaded, as `claude-code-loading.md` shows, while the skills are found. The status then reports SNAP as enabled, and the check in `~/.claude/CLAUDE.md` sees no SNAP instructions and tells the session that SNAP is not enabled and that `snap-setup` enables it, which does not help.
- **Suggestion**: Add the missing approval to the broken local files the status reports, such as by reading `hasClaudeMdExternalIncludesApproved` of the project in `~/.claude.json`, with a hint how to approve it.
- **Resolution**: Fixed differently than suggested. The check in `~/.claude/CLAUDE.md` covers the case: the status hook reports SNAP as enabled while the instructions are missing. Reading `~/.claude.json` would depend on a file internal to Claude Code.

### 1.3 Related items that assume the current global setup are not referenced

- **Kind**: overlap
- **Location**: `## References`
- **Problem**: `action-modes-settings` plans global defaults "linked into `~/.claude/` by `setup.sh`", and `claude-permissions` decides between the user `~/.claude/settings.json` and "a versioned file distributed by `setup.sh`". This item limits what is global to the check and `snap-setup`, and moves the rest into the local files of an enabled project, which changes the options of both items. Neither is mentioned, so the Plan stage does not consider them.
- **Suggestion**: Add both items to `## References` with how this item affects them, and point both items to `agent-setup`, as `documentation.md` describes for documentation an item affects.
- **Resolution**: Fixed as suggested.

### 1.4 An AGENTS.md without package-specific context is left undecided

- **Kind**: missing
- **Location**: `### Workspace folder` of `## Setup`
- **Problem**: The committed `AGENTS.md` of a package no longer imports the suite layer and holds only its package-specific context. `package-template/AGENTS.md`, `snap-swift-data/AGENTS.md` and `snap-template/AGENTS.md` hold only the import, so they would be left empty. The Task does not say whether such a file stays empty, is removed or what the template then holds, which `package-template.md` and the `template` part of `snap-suite-check` depend on.
- **Suggestion**: State what happens to an `AGENTS.md` without package-specific context, or list it in `### Left to the Plan stage`.
- **Doubt**: It is a detail the Plan stage settles in any case.
- **Resolution**: Fixed with the second option, listed in `### Left to the Plan stage`.

### 1.5 The idea Generic agent support mixes the current and the new setup

- **Kind**: wording
- **Location**: **Generic agent support** in `docs/todo/ideas.md`
- **Problem**: The idea states in present tense that other tools get the skills, and the added sentence states that `agent-setup` drops them. Once the item is done, the first sentence and its reference to `docs/suite/agent-setup.md` no longer hold, and the idea reads as contradicting itself.
- **Suggestion**: Describe the problem independent of the current state, such as that other agents than Claude Code get neither the skills nor the instructions of an enabled project.
- **Doubt**: The idea is rough by nature, and the added sentence makes the order of the two states clear enough.
- **Resolution**: Fixed as suggested.

## Review 2

- **Scope**: The changes of the resolve of review 1 and how they fit the rest of the Task.
- **Found**: 1
- **Resolved**: The check names the approval only when the status reports no broken local files.

### 2.1 The check names a missing approval as the only cause of missing instructions

- **Kind**: correctness
- **Location**: Second bullet of `### Global` of `## Setup`
- **Problem**: When the status hook reports SNAP as enabled but the instructions are not loaded, the check tells the session to say that the import of `CLAUDE.local.md` was not loaded and how to approve it. The same state has other causes that `### Status` lists as broken local files: a worktree without a `CLAUDE.local.md` of its own, which still gets the hook of the main worktree, or an import that points to a path that does not exist. In those cases, and in `snap/`, whose import needs no approval, the session points to an approval that does not help, next to the status that names the actual cause.
- **Suggestion**: Let the check name the approval only when the status reports no broken local files, or phrase it as one possible cause next to those the status reports.
- **Doubt**: The status already names the broken local files in the same session start, so the user sees the actual cause, and the wording of the check is left to the Plan stage.
- **Resolution**: Fixed with the first option.

## Review 3

- **Found**: 3
- **Resolved**: The pipeline that the worktree of a run's item reads is left to the Plan stage, the scratch workspace folder lies outside the scratchpad of a session, and the status of the workspace names the packages that are not enabled. `## Method` of `claude-code-loading.md` no longer claims that an inherited environment prevents loading, which a further test disproved.

### 3.1 The worktree of a run's item reads another pipeline than the commit under test

- **Kind**: correctness
- **Location**: `### Experiment runs` and `### Enabling a project` of `## Setup`
- **Problem**: A run reads the pipeline from the `snap/` worktree of its scratch workspace folder, at the commit its option names. The branch and the worktree of the run's item are created in the repository of the main checkout, and `snap-pipeline-branch` gives the worktree its own `CLAUDE.local.md` and `.claude/skills`. For an item of `snap/`, those point inside the item's worktree, so they read the pipeline at the commit the item's branch starts from. For an item of a package, they point to the checkout the package is enabled with, which is the main checkout. The Task states neither which commit the item's branch starts from in a run nor which checkout the local files of the item's worktree point to, so a step that loads the instructions or the skills of that worktree can read a pipeline other than the one under test, which breaks the **Experiment run** scenario.
- **Suggestion**: State that the branch of a run's item starts from the commit under test, and that the local files of its worktree point to the `snap/` worktree of the run, or list both in `### Left to the Plan stage`.
- **Doubt**: The steps of a run may keep the context of the session started in the scratch workspace folder and never load the files of the item's worktree, in which case only the skills found there matter.
- **Resolution**: Fixed with the second option, listed in `### Left to the Plan stage`, since whether a step of a run loads the files of the item's worktree is untested.

### 3.2 The conditions under which a run loads no instruction files are not carried into the Task

- **Kind**: missing
- **Location**: `### Experiment runs` of `## Setup`, and `## Method` of [claude-code-loading.md](claude-code-loading.md)
- **Problem**: `claude-code-loading.md` found that a session started below the scratchpad folder of another Claude Code session, or one that inherits the environment of another session, such as `CLAUDE_CODE_CHILD_SESSION`, loads no instruction file. A run is started by `experiment.py`, which `snap-pipeline-experiment` calls from a Claude Code session, and its session starts in a scratch workspace folder, which invites a temp folder as its location. `experiment.py` passes the environment on unchanged. The Task does not state where the scratch workspace folder lives or that a run starts with a clean environment, so a run can start without the pipeline under test and without a sign.
- **Suggestion**: Add to `### Experiment runs` that the scratch workspace folder lies outside the scratchpad folder of a session and that each run starts with an environment without the variables of the calling session.
- **Resolution**: Fixed in part. The scratch workspace folder lies outside the scratchpad folder of a session. A clean environment is not required: a further test showed that a session with the environment of another session loads its instruction files in a system temp folder, so `## Method` of `claude-code-loading.md` is corrected.

### 3.3 The status of the workspace does not cover the packages that are not enabled

- **Kind**: missing
- **Location**: `### Status` of `## Setup`
- **Problem**: The **Workspace status** scenario names which packages are not enabled. `### Status` only states that the status of the workspace keeps reporting every repository and whether the setup holds, which today covers the files of the workspace folder and not the local files of the packages.
- **Suggestion**: Add to the workspace bullet of `### Status` that it reports each package that is not enabled or whose local files are broken.
- **Doubt**: "Whether the setup holds" can be read to include the enabling of the packages, since `setup.sh` enables them.
- **Resolution**: Fixed as suggested.

## Review 4

- **Scope**: The changes of the resolve of review 3 and how they fit the rest of the Task.
- **Found**: 1
- **Resolved**: The example of the scratchpad folder no longer reads as the place of the scratch workspace folder.

### 4.1 The example of the scratchpad folder reads as the place of the scratch workspace folder

- **Kind**: wording
- **Location**: Second bullet of `### Experiment runs` of `## Setup`
- **Problem**: "The scratch workspace folder lies outside the scratchpad folder of a Claude Code session, such as below `/private/tmp/claude-501/`" places the example after "outside", so it can be read as an example of where the scratch workspace folder lies, the opposite of what is meant, as `writing-style.md` asks to avoid in `## Clarity`.
- **Suggestion**: Move the example next to the scratchpad folder, such as "lies outside the scratchpad folder of a Claude Code session, which is below `/private/tmp/claude-501/`", or name the folder in parentheses after "scratchpad folder".
- **Resolution**: Fixed with the first option.

## Review 5

- **Found**: 1
- **Resolved**: The worktree scenario covers worktrees of `snap-pipeline-branch`, and a worktree created another way is reported as broken and enabled with `snap-setup`.

### 5.1 The worktree scenario claims every worktree is enabled, but the setup covers only those of snap-pipeline-branch

- **Kind**: self-contradiction
- **Location**: **Worktree of a project** of `## Scenarios`, and `### Enabling a project` and `### Status` of `## Setup`
- **Problem**: The scenario states that a session in a worktree of an enabled project is enabled, naming one created by `snap-pipeline-branch` only as an example. `## Setup` gives a worktree its own `CLAUDE.local.md` and `.claude/skills` only when `snap-pipeline-branch` creates it, and `### Status` reports a worktree without them as broken, since it gets the skills of the main worktree but no instructions, as `## Worktrees` of [claude-code-loading.md](claude-code-loading.md) shows. A worktree created another way, such as with `git worktree add` or by Claude Code itself, is therefore not enabled, so the scenario does not hold as written, and the Task does not say how such a worktree becomes enabled.
- **Suggestion**: Limit the scenario to a worktree created by `snap-pipeline-branch`, and state that any other worktree is reported as broken and is enabled by running `snap-setup` in it.
- **Resolution**: Fixed as suggested.

## Review 6

- **Scope**: The changes of the resolve of review 5 and how they fit the rest of the Task.
- **Found**: nothing

## Review 7

- **Found**: 1
- **Resolved**: `### Workspace folder` states that the workspace `AGENTS.md` reaches `snap/` and the packages and that a layer imported twice loads once, based on further tests recorded in `claude-code-loading.md`.

### 7.1 The workspace AGENTS.md also reaches the sessions of snap/ and the packages

- **Kind**: correctness
- **Location**: `### Workspace folder` and `### Enabling a project` of `## Setup`
- **Problem**: The workspace folder gets an `AGENTS.md` that imports the global and the suite layer. It is a parent folder of `snap/` and of every package, and `## Instructions` of [claude-code-loading.md](claude-code-loading.md) shows that a session loads `CLAUDE.md` or `AGENTS.md` of a parent folder. In `snap/`, its imports point inside the repository and load, next to the same layers imported by `CLAUDE.local.md`. In a package, they point outside the repository and may load once the import of `CLAUDE.local.md` is approved, since the approval holds for the project. A session in `snap/` or an enabled package can then get the layers twice, about 35,000 characters each, and a session in `snap/` gets them without being enabled, against the **New clone** scenario. The Task does not state how the workspace `AGENTS.md` and the local files of a project in the workspace folder fit together.
- **Suggestion**: State that the layers reach a project in the workspace folder only once, such as through a way for the workspace folder to get its layers that a session in a subfolder does not load, or list it in `### Left to the Plan stage` together with a test of whether Claude Code loads a file imported twice only once.
- **Doubt**: Claude Code may load a file imported twice only once, which the tests did not cover. Today the workspace `AGENTS.md` and the `AGENTS.md` of each package import the suite layer as well.
- **Resolution**: Fixed differently than suggested. Further tests show that a file imported twice loads once, and that `.claude/CLAUDE.md` and `CLAUDE.local.md` of a parent folder reach the sessions of a subfolder as well, so no file of the workspace folder stays out of them. The double import is harmless, and a session in `snap/` that gets the layers through the workspace without local files does not occur, since `setup.sh` enables `snap/` and every package in the workspace folder. `### Workspace folder` states both.

## Review 8

- **Scope**: The changes of the resolve of review 7 and how they fit the rest of the Task.
- **Found**: 2
- **Resolved**: The statement on the workspace folder is limited to instruction files, and the row on a parent `AGENTS.md` names which of its imports load.

### 8.1 Every file of the workspace folder is said to reach the sessions of its subfolders

- **Kind**: contradictions
- **Location**: Third bullet of `### Workspace folder` of `## Setup`
- **Problem**: The bullet states that every file of the workspace folder reaches the sessions of `snap/` and the packages. The tests cover only instruction files. `## Skills` of [claude-code-loading.md](claude-code-loading.md) shows that `.claude/skills` as a link in a parent folder is not found, and the workspace folder also gets a `.claude/settings.json`, whose reach into a subfolder is untested. Read as written, the bullet claims that the skills and the settings of the workspace folder reach every package, which the Plan stage could build on.
- **Suggestion**: Limit the statement to the instruction files, such as "Every instruction file of the workspace folder reaches those sessions".
- **Resolution**: Fixed as suggested.

### 8.2 The row on a parent AGENTS.md reads as if its imports never load

- **Kind**: self-contradiction
- **Location**: Table of `## Instructions` of [claude-code-loading.md](claude-code-loading.md)
- **Problem**: The row "`CLAUDE.md` or `AGENTS.md` in a parent folder above the repository" is answered with "Yes, its own text", which reads as its imports not loading. The added row shows that its import of a file inside the repository loads, and the row on imports outside the repository covers the rest. The two rows read as disagreeing.
- **Suggestion**: Change the answer of the first row to "Yes", since the import rows state which of its imports load, or name the condition, such as "Yes, with its imports of files inside the repository".
- **Doubt**: The added row is next to it and makes the meaning clear enough.
- **Resolution**: Fixed with the second option.

## Review 9

- **Found**: 3
- **Resolved**: The hook command reports a missing status script, `~/.claude/CLAUDE.md` is a link to the check in the checkout, and `setup.sh` writes the files it owns whatever they hold.

### 9.1 The status cannot report local files that are broken because the checkout moved

- **Kind**: self-contradiction
- **Location**: `### Status` of `## Setup`, and `### How does an enabled project report its status?` of `## Decisions`
- **Problem**: `### Status` reports an import of `CLAUDE.local.md` or a link of `.claude/skills` that points to a path that does not exist, "such as after the checkout moved". The status comes from a local `SessionStart` hook that runs a status script of the checkout. Once the checkout moves, the script of the hook is gone as well, so the hook fails and nothing reports the broken files. The check in `~/.claude/CLAUDE.md` then sees neither the SNAP instructions nor a status and tells the session that SNAP is not enabled and that `snap-setup` enables it, while `~/.claude/skills/snap-setup` points to the old place of the checkout too. The case the example names is the one the status cannot cover.
- **Suggestion**: State how a session learns that the checkout of an enabled project is gone, such as a hook command that reports a missing script itself, or a check in `~/.claude/CLAUDE.md` that names a failed status hook, or replace the example with a cause the script can still report, such as a link of `.claude/skills` that points to another checkout that was removed.
- **Resolution**: Fixed with the first option, a hook command that reports a missing status script itself.

### 9.2 The check in ~/.claude/CLAUDE.md may need setup.sh to reach the sessions after a change

- **Kind**: missing context
- **Location**: **Change to the pipeline** of `## Scenarios`, and `### Global` of `## Setup`
- **Problem**: The scenario states that a change to an instruction in a checkout of `snap/` reaches the next session without a re-run of `setup.sh`. `### Global` states that `~/.claude/CLAUDE.md` holds only the check and that `setup.sh` sets it up from the checkout, but not whether it is a link or an import of a file in the checkout, as `~/.claude/CLAUDE.md` is today, or text that `setup.sh` writes. Written as text, a change to the check needs a re-run of `setup.sh`, against the scenario. The link of `snap-setup` is stated for this reason, the check is not.
- **Suggestion**: State that `~/.claude/CLAUDE.md` links to or imports the check from the checkout, as `### Global` does for `snap-setup`.
- **Doubt**: The scenario can be read to cover only the instructions of an enabled project, and "sets up from the checkout" leaves the link to the Plan stage, which would likely keep the link of today.
- **Resolution**: Fixed as suggested, with a link as today.

### 9.3 The one-time removal of the old setup leaves out the workspace AGENTS.md

- **Kind**: missing
- **Location**: Third bullet of `## Requirements`
- **Problem**: The old setup is removed once outside of `setup.sh`, and the requirement names only the copied `snap-*` skills. The workspace folder already has an `AGENTS.md` that imports only the suite layer, and the current `setup.sh` reports an existing `AGENTS.md` with other content as a problem instead of replacing it, as it does for a regular `~/.claude/CLAUDE.md`. A `setup.sh` that describes only the final state and keeps that pattern stops at the old `AGENTS.md` of the workspace folder, and at a regular `~/.claude/CLAUDE.md`, if the check is written as one.
- **Suggestion**: Add the old `AGENTS.md` of the workspace folder, and `~/.claude/CLAUDE.md` where `setup.sh` does not replace it, to what is removed once, or state that `setup.sh` replaces the files it owns.
- **Doubt**: The Plan stage may let `setup.sh` overwrite the files it owns, which makes the removal unnecessary.
- **Resolution**: Fixed with the second option. Writing the files `setup.sh` owns describes their final state, in line with `### Does setup.sh remove the old setup?`, so nothing beyond the copied skills is removed once.

## Review 10

- **Scope**: The changes of the resolve of review 9 and how they fit the rest of the Task.
- **Found**: 2
- **Resolved**: The example of a moved checkout is dropped from the broken local files, and `### Global` names the files `setup.sh` owns and the regular files it reports instead of replacing.

### 10.1 The status script still names a moved checkout as a case it reports

- **Kind**: self-contradiction
- **Location**: First bullet of the broken local files in `### Status` of `## Setup`
- **Problem**: The status script reports an import of `CLAUDE.local.md` or a link of `.claude/skills` that points to a path that does not exist, "such as after the checkout moved". The added bullet states that the script moves with the checkout, so after the checkout moved the script does not run and the command of the hook reports the missing script instead. The example names a case that the other bullet hands to the hook command, so the two bullets disagree on who reports a moved checkout.
- **Suggestion**: Replace the example with a case the script can still report, such as an import or a link that points to another checkout that was removed, or drop the example.
- **Resolution**: Fixed by dropping the example.

### 10.2 Writing the files setup.sh owns whatever they hold can overwrite instructions of the user

- **Kind**: correctness
- **Location**: Last bullet of `### Global` of `## Setup`
- **Problem**: `setup.sh` writes the files it owns whatever they hold. It also sets up `~/.claude/CLAUDE.md` and the `.claude/settings.json` of the workspace folder, which the current `setup.sh` never replaces when they are regular files, since they may hold instructions or settings of the user. The bullet does not say which files `setup.sh` owns, so it can be read to overwrite a `~/.claude/CLAUDE.md` with instructions of the user on a new machine, which the current setup avoids on purpose.
- **Suggestion**: Name the files `setup.sh` owns, such as the `AGENTS.md` of the workspace folder, and state that a regular `~/.claude/CLAUDE.md` or `.claude/settings.json` of the workspace folder is still reported instead of replaced.
- **Doubt**: "Files it owns" may already exclude files that can hold content of the user, and the Plan stage settles the details of `setup.sh`.
- **Resolution**: Fixed as suggested.

## Review 11

- **Found**: 1
- **Resolved**: A further test shows that the `CLAUDE.local.md` of the main worktree reaches a worktree and only its import is skipped. `## Worktrees` of `claude-code-loading.md` states it, the status no longer claims that such a worktree gets no instructions, and the risk for a worktree of `snap/` is left to the Plan stage.

### 11.1 A parent CLAUDE.local.md is said to reach the repository, but the one of the main worktree does not reach a worktree

- **Kind**: self-contradiction
- **Location**: Tables of `## Instructions` and `## Worktrees` of [claude-code-loading.md](claude-code-loading.md)
- **Problem**: The row "`.claude/CLAUDE.md` or `CLAUDE.local.md` in a parent folder above the repository" of `## Instructions` is answered with "Yes, for a session in the parent folder and in the repository". A worktree under `.worktrees/` lies inside the main worktree, so the main worktree is a parent folder of it. The row "`CLAUDE.local.md` with an import inside the repository, only in the main worktree, for a session in the worktree" of `## Worktrees` is answered with "Not loaded". Read together, the rows disagree, and the file does not say whether the file of the main worktree is skipped or only its import, which points outside the worktree. The Task builds on the second row: a worktree gets local files of its own, and `### Status` reports a worktree without them as broken, since it gets no instructions. If only the import is skipped, a worktree of a package, whose import is approved for every worktree, could get the instructions of the main worktree after all.
- **Suggestion**: State in `## Worktrees` why the `CLAUDE.local.md` of the main worktree does not reach a worktree although it lies in a parent folder, such as that the file itself is not loaded, or limit the row of `## Instructions` to a parent folder that is no repository, such as the workspace folder, if that is what was tested.
- **Doubt**: The row of `## Worktrees` tests the layout of the Task directly, and the row "`CLAUDE.local.md` and `.claude/skills` in the worktree as well" shows that the files of the main worktree are not loaded next to those of the worktree, so the Task may hold as written.
- **Resolution**: Fixed with the first option, after a further test: the text of the main worktree's `CLAUDE.local.md` loads in a worktree and only its import is skipped. The rows agree once `## Worktrees` states this. For a package, the skipped import can load once approved, which only repeats the layers of the worktree's own import. For `snap/`, it would add the layers of the main checkout, which `### Left to the Plan stage` now lists.

## Review 12

- **Scope**: The changes of the resolve of review 11 and how they fit the rest of the Task.
- **Found**: 2
- **Resolved**: The status gives a reason for reporting a worktree without its own files that holds in every project, and the statement on the approval in a worktree of `snap/` is limited to its own import.

### 12.1 The status reports a worktree of a package without local files as broken, although it gets the instructions

- **Kind**: self-contradiction
- **Location**: Second bullet of the broken local files in `### Status` of `## Setup`, and **Worktree of a project** of `## Scenarios`
- **Problem**: `### Status` reports broken local files "since a session then misses instructions or skills without a sign". The changed bullet now names a worktree without local files of its own, which "skips" the import of the main worktree "unless the import is approved". In a package, the import of the main worktree is approved for the repository, and `## Worktrees` of [claude-code-loading.md](claude-code-loading.md) shows that the approval holds for every worktree. A worktree of a package created with `git worktree add` therefore gets the text and the import of the main worktree's `CLAUDE.local.md`, the skills of its `.claude/skills` and its hook, so it misses nothing. The status still reports it as broken, as the scenario states, while the reason the Task gives for reporting holds only for a worktree of `snap/` and for a package whose import is not approved.
- **Suggestion**: Give the reason a worktree without its own local files is reported in every project, such as that it reads the files of the main worktree instead of its own, or limit the report to a worktree whose instructions are missing, and adjust the scenario to match.
- **Doubt**: The user settled that a worktree gets its own local files from `snap-pipeline-branch` or `snap-setup`, and one rule for every worktree is simpler than a report that depends on the approval.
- **Resolution**: Fixed with the first option, keeping one rule for every worktree, as the user settled.

### 12.2 A worktree of snap/ is said to need no approval, while the Plan stage is told it may ask for one

- **Kind**: self-contradiction
- **Location**: **`snap/` itself** of `### Enabling a project`, and the bullet on a worktree of `snap/` in `### Left to the Plan stage` of `## Setup`
- **Problem**: `### Enabling a project` states that a worktree of `snap/` "reads its own commit and needs no approval of the import". The added bullet of `### Left to the Plan stage` states that the `CLAUDE.local.md` of the main worktree reaches such a worktree and that a session there may ask to approve its import, which, once approved, adds the layers of the main checkout. The first statement holds for the worktree's own import only, but reads as if a session in a worktree of `snap/` is never asked for an approval and reads only its own commit.
- **Suggestion**: Limit the statement to the worktree's own import, such as "its own import needs no approval", and refer to the bullet of `### Left to the Plan stage` for the import of the main worktree.
- **Doubt**: "the import" can be read as the worktree's own import, and the bullet of `### Left to the Plan stage` names the exception.
- **Resolution**: Fixed as suggested.

## Review 13

- **Scope**: The changes of the resolve of review 12 and how they fit the rest of the Task.
- **Found**: 2
- **Resolved**: The reason a worktree gets its own local files matches `### Status`, and the status names the files of another worktree instead of another checkout.

### 13.1 A worktree is said to get its own local files because those of the main worktree do not reach it

- **Kind**: self-contradiction
- **Location**: **A worktree** of `### Enabling a project` of `## Setup`
- **Problem**: The bullet gives a worktree its own `CLAUDE.local.md` and `.claude/skills` "since those of the main worktree do not reach it". The changed worktree bullet of `### Status` states that a worktree without them "reads the files of the main worktree instead", and `## Worktrees` of [claude-code-loading.md](claude-code-loading.md) shows that the text of the main worktree's `CLAUDE.local.md` and its `.claude/skills` reach a worktree, with only an unapproved import skipped. The reason of the bullet no longer holds and disagrees with `### Status`.
- **Suggestion**: Give the reason `### Status` now gives, such as "since otherwise it reads those of the main worktree, and misses the instructions where their import is not approved".
- **Resolution**: Fixed as suggested.

### 13.2 The status intro uses checkout for a worktree, while the Task uses it for the checkout of snap/

- **Kind**: inconsistent terms
- **Location**: Third bullet of `### Status` of `## Setup`
- **Problem**: The reason for reporting broken local files now includes that a session "reads them from another checkout than its own". Everywhere else in the Task, "the checkout" is the checkout of `snap/` a project is enabled with, such as in the same bullet, "the path of the checkout it reads". Read with that meaning, the reason does not hold for a worktree of a package without its own local files: the files of the main worktree point to the same checkout of `snap/`, so it reads the instructions and the skills from the checkout it is enabled with. The reason that holds in every project, as the worktree bullet below states, is that the session reads the files of another worktree.
- **Suggestion**: Name the worktree instead, such as "or reads them through the files of another worktree than its own".
- **Doubt**: A worktree is a checkout of its repository, and the worktree bullet below makes the meaning clear.
- **Resolution**: Fixed as suggested.

## Review 14

- **Found**: nothing

## Review 15

- **Found**: 4
- **Resolved**: Further tests: a committed `CLAUDE.md` keeps the workspace `AGENTS.md` out, a worktree runs only its own committed hook, a hook of `.claude/settings.json` does not run in a subfolder, and `--add-dir` loads no instruction files. `snap/` commits `CLAUDE.md` with the imports, the check also accepts loaded instructions, runs use `--add-dir`, and the list of local files holds only the files.

### 15.1 A worktree of snap/ under .worktrees/ gets the workspace AGENTS.md with the layers of the main checkout

- **Kind**: self-contradiction
- **Location**: Last bullet of `### snap/ itself`, first bullet of `### Worktrees with another pipeline` of `## Setup`, and **Worktree of `snap/`** of `## Scenarios`
- **Problem**: `### snap/ itself` states that a worktree of `snap/` "loads only its own layers", since the committed `AGENTS.md` of the main worktree does not reach it. A worktree of `snap/` under `.worktrees/` lies in the workspace folder, whose `AGENTS.md` imports the global and the suite layer from `snap/`, which for such a session is the main checkout. `## Worktrees` of [claude-code-loading.md](claude-code-loading.md) shows that an `AGENTS.md` of a parent folder above the main worktree reaches a worktree, and `snap/` has no `CLAUDE.md`, `CLAUDE.local.md` or `.claude/CLAUDE.md` that would keep the fallback from loading. Its imports lie outside the folder the session starts in, so an interactive session asks to approve them, and once approved, which then holds for every worktree of `snap/`, the session loads the layers of the main checkout next to those of the worktree. The **Worktree of `snap/`** scenario, a worktree that "reads the pipeline of that worktree, not the one of the main checkout", then holds only while the user declines an approval nothing tells them to decline. The first bullet of `### Worktrees with another pipeline` names the files of the main worktree as what reaches a worktree under `.worktrees/`, which for `snap/` is not the file that causes this.
- **Suggestion**: Keep the workspace `AGENTS.md` out of every session of `snap/`, such as by committing the instructions of `snap/` as `CLAUDE.md` or `.claude/CLAUDE.md`, which keeps an `AGENTS.md` of a parent folder from loading, and state it in `### snap/ itself`. Otherwise state that a worktree of `snap/` under `.worktrees/` is asked for the approval and that declining it keeps the main checkout out.
- **Resolution**: Fixed with the first option. `snap/` commits a `CLAUDE.md` that imports its `AGENTS.md` and the layers, which a further test shows keeps the workspace `AGENTS.md` out.

### 15.2 The status hook of the main worktree of snap/ may run in each of its worktrees as well

- **Kind**: correctness
- **Location**: `.claude/settings.json` of `### snap/ itself` of `## Setup`
- **Problem**: For a project other than `snap/`, a worktree gets no hook of its own, since the hook of the main worktree reaches it and `## Hooks` of [claude-code-loading.md](claude-code-loading.md) shows that both hooks run when the worktree has one too. `snap/` commits its hook in `.claude/settings.json`, so every worktree of `snap/` has one of its own next to that of the main worktree. A session in a worktree of `snap/` under `.worktrees/` may then show the status twice, once from the status script of the main checkout, and a session in a subfolder of the worktree only the one of the main checkout, as the last row of `## Hooks` shows for the local settings.
- **Suggestion**: Test whether the committed `.claude/settings.json` of the main worktree reaches a worktree as `.claude/settings.local.json` does, record it in `## Hooks`, and state in `### snap/ itself` how a worktree of `snap/` gets exactly one status.
- **Doubt**: The tests cover only `.claude/settings.local.json`, and two statuses that both report the worktree, since the script finds the project from the folder the session starts in, may be acceptable.
- **Resolution**: Fixed after a further test: a worktree runs only its own committed hook, so it shows one status. The test also showed that a hook of `.claude/settings.json` does not run in a subfolder, so the check also accepts the loaded instructions, and `### snap/ itself` states that such a session shows no status.

### 15.3 The session of a run does not start in the folders it works in

- **Kind**: missing
- **Location**: `### Experiment runs` of `## Setup`
- **Problem**: Today a run starts in the workspace folder, which holds the main checkout of `snap/` and every package. A run now starts in a worktree of `snap/` outside the main checkout and the workspace folder, while the branch and the worktree of its item are created in the repository of the main checkout, under its `.worktrees/`, and an item of a package lives in that package. Both lie outside the folder the session starts in, which a headless session in the `auto` permission mode of `experiment.py` may not be allowed to change. The Task does not state how the session of a run reaches them, such as with `--add-dir`, which `## Options of the command line` of [claude-code-loading.md](claude-code-loading.md) lists, or whether an added folder brings instruction files of its own into the run.
- **Suggestion**: State that the session of a run gets access to the main checkout of the item's repository, such as with `--add-dir`, and that this adds no instruction files of the main checkout, or list how it loads in `claude-code-loading.md` once tested.
- **Doubt**: It may be a detail the setup of the command of a run settles, and the `auto` permission mode may already allow it.
- **Resolution**: Fixed as suggested, after a test showing that `--add-dir` loads no instruction files.

### 15.4 The list of local files mixes the files with rules about them

- **Kind**: wording
- **Location**: First list of `### Enabling a project` of `## Setup`
- **Problem**: The list introduced as the local files that enabling adds holds five bullets: three files, the rule for when a project is a package of the suite and how the script adds its hook. The bullet on adding "its hook" stands before the bullet that introduces the hook, and "All three" in the last bullet counts files in a list of five bullets.
- **Suggestion**: Keep the list to the three files and move the rule on packages and how the hook is added below it, or merge the hook bullets.
- **Doubt**: The meaning is clear from the context.
- **Resolution**: Fixed with the first option.

## Review 16

- **Scope**: The changes of the resolve of review 15 and how they fit the rest of the Task.
- **Found**: 3
- **Resolved**: The status scenario is limited to where a hook runs, the `CLAUDE.md` of `snap/` states that SNAP is enabled so the check stays silent in a subfolder, a further test shows that the main worktree's `CLAUDE.md` does not reach a worktree once approved, and the reach of instruction files of a folder is limited.

### 16.1 A session in a subfolder of snap/ shows no status, against the status scenario

- **Kind**: self-contradiction
- **Location**: **Status of an enabled project** of `## Scenarios`, the check of `### Global` and the approval bullet of `### snap/ itself` of `## Setup`
- **Problem**: The scenario states that a session in an enabled project shows at its start that SNAP is enabled, the path of the checkout it reads, whether it is behind its remote and whether the local files are broken. `### snap/ itself` now states that a session in a subfolder of `snap/` or of one of its worktrees runs no hook of `.claude/settings.json` and shows no status, and the check accepts the loaded instructions instead. `snap/` is enabled through its committed files, so the scenario does not hold for such a session, and no decision records that the Task accepts this limitation. Where such a session has not yet approved the imports, it also gets neither a status nor the instructions, so the check tells it that SNAP is not enabled and that `/snap-setup` enables it, while `snap-setup` in `snap/` only reports that it is enabled.
- **Suggestion**: Limit the scenario to a session started in the root of `snap/` or of one of its worktrees and record the accepted limitation as a decision, or give `snap/` a status in a subfolder as well, such as through a hook the status script of `snap/` sets up in `.claude/settings.local.json`, which runs in a subfolder.
- **Doubt**: A session of `snap/` starts in its root in nearly every case, and the loaded instructions show that SNAP is enabled.
- **Resolution**: Fixed with the first option, recorded as `### Does a session in a subfolder of snap/ show a status?`. The `CLAUDE.md` of `snap/` also states that SNAP is enabled, so the check does not send a session in a subfolder to `snap-setup`.

### 16.2 An approval given in a subfolder of snap/ may let the imports of the main worktree reach its worktrees

- **Kind**: correctness
- **Location**: Approval bullet and last bullet of `### snap/ itself` of `## Setup`, and the bullet on a committed `CLAUDE.md` of `## Worktrees` of [claude-code-loading.md](claude-code-loading.md)
- **Problem**: A session started in a subfolder of `snap/` asks once to approve the imports of `CLAUDE.md`, and the approval then holds for the repository, and `## Worktrees` shows that an approval holds for every worktree of the repository. The last bullet of `### snap/ itself` states that the committed `CLAUDE.md` of the main worktree does not reach a worktree "with its imports", which leaves open whether its text reaches a worktree, as the text of `CLAUDE.local.md` does, and only its imports are skipped. If so, its imports point to files of the main checkout, outside the worktree, which load once approved, as an import of the main worktree's `CLAUDE.local.md` does. A worktree of `snap/` would then read the layers of the main checkout next to its own after the user approved once in a subfolder, against the **Worktree of `snap/`** scenario. `## Method` states that the tests ran without an approval, so the bullet on a committed `CLAUDE.md` in `## Worktrees` does not cover this case.
- **Suggestion**: Test a worktree with a committed `CLAUDE.md` while the approval of external imports is stored for the repository, record the result in `## Worktrees` of `claude-code-loading.md`, and state in `### snap/ itself` whether the main worktree's `CLAUDE.md` reaches a worktree at all.
- **Doubt**: A committed `CLAUDE.md` may not reach a worktree at all, as the committed `AGENTS.md` does not, in which case the Task holds as written.
- **Resolution**: Rejected after a further test: the committed `CLAUDE.md` of the main worktree does not reach a worktree, also with the approval stored for the repository. The bullet of `### snap/ itself` and `## Worktrees` of `claude-code-loading.md` state it.

### 16.3 Every instruction file of a folder is said to reach the sessions below it, while the workspace AGENTS.md does not

- **Kind**: self-contradiction
- **Location**: Fourth bullet of `### Workspace folder` and first bullet of `### Worktrees with another pipeline` of `## Setup`
- **Problem**: The changed third bullet of `### Workspace folder` states that the workspace `AGENTS.md` reaches no session of `snap/` or of an enabled package. The bullet after it still states that every instruction file of the workspace folder reaches the sessions below it, so there is no way to give the workspace folder layers of its own, and `### Worktrees with another pipeline` opens with "The instruction files of a folder reach every session below it". Since `AGENTS.md` is only a fallback, as `## Instructions` of [claude-code-loading.md](claude-code-loading.md) shows, both statements no longer hold as written, and the fourth bullet's conclusion disagrees with the bullet before it, where the workspace `AGENTS.md` is exactly the layers the workspace folder gets for itself.
- **Suggestion**: Drop the fourth bullet of `### Workspace folder`, or limit it to `CLAUDE.md`, `.claude/CLAUDE.md` and `CLAUDE.local.md`, and limit the first sentence of `### Worktrees with another pipeline` in the same way, such as "can reach every session below it".
- **Resolution**: Fixed with the second option.

## Review 17

- **Scope**: The changes of the resolve of review 16 and how they fit the rest of the Task.
- **Found**: nothing

## Review 18

- **Found**: 2
- **Resolved**: The `AGENTS.md` of `snap/` drops its import of the suite layer as well, and a further test shows that the reset of a declined approval survives the session that makes it.

### 18.1 The AGENTS.md of snap/ keeps its import of the suite layer through the parent folder

- **Kind**: missing
- **Location**: First bullet of `### snap/ itself` and last bullet of `### Workspace folder` of `## Setup`
- **Problem**: The committed `AGENTS.md` of `snap/` starts with `@../snap/agents/AGENTS-shared.md`, like the ones of the packages. `### Workspace folder` removes that import only from the `AGENTS.md` of a package other than `snap/`, and `### snap/ itself` keeps `AGENTS.md` for its repository-specific context, imported by the new `CLAUDE.md`. The import then stays, although `CLAUDE.md` imports the suite layer from inside the repository. It resolves through the folder above the checkout, so it only reaches the own suite layer where that folder holds the checkout under the name `snap`. In a worktree under `.worktrees/` or one outside the workspace folder, it points to a path outside the worktree that is missing or belongs to another checkout, which works against a worktree of `snap/` that loads only its own layers.
- **Suggestion**: State that the `AGENTS.md` of `snap/` also drops the import of the suite layer and holds only its repository-specific context.
- **Doubt**: A missing import is skipped and a file imported twice loads once, so the import is harmless wherever no other checkout lies at `../snap`, and the Plan stage would likely remove it anyway.
- **Resolution**: Fixed as suggested, in the last bullet of `### Workspace folder`.

### 18.2 snap-setup resets the declined approval in a file the running session may rewrite

- **Kind**: correctness
- **Location**: **A declined approval** of `### Enabling a project` of `## Setup`, and `### How is the import approved?` of `## Decisions`
- **Problem**: Running `snap-setup` again resets the stored answer of a declined approval in `~/.claude.json`, so the next session asks again. `snap-setup` is a skill, so it runs inside a session of the same project, and the reason of `### How is the import approved?` states that Claude Code owns that file and rewrites it while sessions run. The session that runs `snap-setup` can write its own state of the project back when it ends, which restores the declined answer, so the next session again leaves the import out without asking. `claude-code-loading.md` does not test whether a change to `~/.claude.json` made during a session survives it.
- **Suggestion**: Test whether a reset of `hasClaudeMdExternalIncludesWarningShown` and `hasClaudeMdExternalIncludesApproved` made during a session survives its end, record it in `claude-code-loading.md`, and otherwise state that `snap-setup` tells the user how to reset the answer outside a session.
- **Doubt**: Claude Code may write only the keys it changed, and a declined approval is a rare case.
- **Resolution**: Rejected after a further test: a reset made by a command of a session of the same project survives the end of that session. The test ran headless, which `claude-code-loading.md` states. `### Enabling a project` refers to it.

## Review 19

- **Scope**: The changes of the resolve of review 18 and how they fit the rest of the Task.
- **Found**: 1
- **Resolved**: The reset of a declined approval is also tested with an interactive session.

### 19.1 The reset of a declined approval is tested in a headless session, but snap-setup runs in an interactive one

- **Kind**: contradictions
- **Location**: **A declined approval** of `### Enabling a project` of `## Setup`, and the bullet on a reset in `## Instructions` of [claude-code-loading.md](claude-code-loading.md)
- **Repeats**: 18.2
- **Problem**: **A declined approval** states that the reset survives the end of the session that runs `snap-setup`, as tested. The test ran with a headless session. `snap-setup` is run by the user in an interactive session, the only kind that shows the approval dialog and stores the answers, as `## Instructions` describes. Whether an interactive session writes its state of the project back to `~/.claude.json` when it ends, which would restore the declined answer, is what 18.2 asked, and the headless test does not answer it. The Task states the result for the case that was not tested, without naming the limit.
- **Suggestion**: Repeat the test with an interactive session, such as with `expect` as for the dialog, and record it, or state in **A declined approval** that the reset is tested only for a headless session and leave its check in an interactive session to the Execution stage.
- **Doubt**: A headless session may write the same state of the project as an interactive one, and a declined approval is a rare case.
- **Resolution**: Fixed with the first option: the reset also survives the end of an interactive session, recorded in `## Instructions` of `claude-code-loading.md`. **A declined approval** holds as written.

## Review 20

- **Scope**: The changes of the resolve of review 19 and how they fit the rest of the Task.
- **Found**: nothing

## Review 21

- **Found**: 2
- **Resolved**: The rule for worktrees with another pipeline is limited to projects other than `snap/`, the worktree of a run lies under `.worktrees/` of the main checkout, and the script of `snap-setup` adds the hook only in the main worktree.

### 21.1 The rule for worktrees with another pipeline does not fit the worktrees of snap/

- **Kind**: self-contradiction
- **Location**: `### Worktrees with another pipeline` and the second bullet of `### Experiment runs` of `## Setup`, and **Test run in a worktree** of `## Scenarios`
- **Problem**: `### Worktrees with another pipeline` states that a worktree meant to read another pipeline than its main worktree lies outside the main worktree and the workspace folder, and that every other worktree reads the same pipeline as its main worktree and stays under `.worktrees/`. Its reason, files of the main worktree or the workspace `AGENTS.md` reaching the worktree, holds only for a project without a committed `CLAUDE.md`. `### snap/ itself` states that a worktree of `snap/` under `.worktrees/` loads only its own layers, since its committed `CLAUDE.md` keeps the workspace `AGENTS.md` out and the `CLAUDE.md` of the main worktree does not reach it. A worktree of `snap/` for a test run, as in **Test run in a worktree**, reads another pipeline than its main worktree and stays under `.worktrees/`, as `git.md` describes, which the rule excludes. The same holds for the worktree of a run's item of `snap/`, whose branch starts from the commit under test. `### Experiment runs` gives the rule as the reason why the worktree of a run lies outside the main checkout, which for a worktree of `snap/` does not hold, so the Plan stage cannot tell what the location of the run's worktree protects against.
- **Suggestion**: Limit the rule to a worktree of a project other than `snap/` that points to another checkout of `snap/`, and state that a worktree of `snap/` reads its own pipeline wherever it lies. Give the location of the run's worktree a reason that holds, such as keeping the runs out of `.worktrees/` of the main checkout, or drop it from `### Experiment runs` if `### How do experiment runs read the pipeline under test?` already covers it.
- **Resolution**: Fixed as suggested. The worktree of a run now lies under `.worktrees/` of the main checkout, since its committed setup keeps every other pipeline out wherever it lies.

### 21.2 snap-setup in a worktree adds a status hook that the worktree is said to get none of

- **Kind**: self-contradiction
- **Location**: **A worktree** and the second bullet of "How they are added" of `### Enabling a project` of `## Setup`
- **Problem**: **A worktree** states that a worktree of a project other than `snap/` gets no status hook of its own, since the hook of the main worktree reaches it and both would run. A worktree created another way gets its local files by running `snap-setup` in it, and the script of `snap-setup`, which `snap-pipeline-branch` uses as well, adds the hook to `.claude/settings.local.json` and adds nothing only when the hook is already there. In a worktree, its own `.claude/settings.local.json` holds no hook, so the script as described adds one, and the session shows the status twice, as `## Hooks` of [claude-code-loading.md](claude-code-loading.md) shows.
- **Suggestion**: State that the script adds the hook only in the main worktree of a repository, and in a worktree only `CLAUDE.local.md` and `.claude/skills`.
- **Doubt**: **A worktree** already states the intended result, which the Plan stage would follow when it designs the script.
- **Resolution**: Fixed as suggested.

## Review 22

- **Scope**: The changes of the resolve of review 21 and how they fit the rest of the Task.
- **Found**: 2
- **Resolved**: The `--add-dir` bullet refers to the test of each layout, and the warning against the scratchpad folder is dropped from `### Experiment runs`.

### 22.1 The test of --add-dir covers a session outside the added folder, while the run now starts inside it

- **Kind**: contradictions
- **Location**: Seventh bullet of `### Experiment runs` of `## Setup`, and `--add-dir` of `## Options of the command line` of [claude-code-loading.md](claude-code-loading.md)
- **Problem**: The bullet states that the session of a run gets access to the main checkout of the item's repository with `--add-dir`, which loads none of its instruction files, as tested. The test started the session outside the added repository. The worktree of a run now lies under `.worktrees/` of the main checkout of `snap/`, so for an item of `snap/` the added folder is a parent of the folder the session starts in. What reaches that session from the main checkout is covered by `## Worktrees` instead, which shows that the committed `CLAUDE.md` of the main worktree does not reach a worktree, so the conclusion likely holds, but the reference names a test of another layout.
- **Suggestion**: Refer to `## Worktrees` of `claude-code-loading.md` for an item of `snap/`, and keep the `--add-dir` test for an item of a package, whose main checkout lies outside the run's worktree.
- **Doubt**: `--add-dir` adds no instruction files in either layout, and `### snap/ itself` already states that the files of the main worktree do not reach a worktree of `snap/`.
- **Resolution**: Fixed as suggested.

### 22.2 The run's worktree is placed under .worktrees/, but is still warned against the scratchpad folder

- **Kind**: redundant
- **Location**: Second bullet of `### Experiment runs` of `## Setup`
- **Problem**: The bullet now places the worktree of a run under `.worktrees/` of the main checkout, which is never below the scratchpad folder of a Claude Code session. The sentence that it must not lie in the scratchpad folder guarded the earlier open choice of a location and no longer constrains anything.
- **Suggestion**: Drop the sentence, or keep it only as the reason why the run's worktree is not placed in a temp folder.
- **Doubt**: It records a pitfall that `experiment.py` could still fall into if its location changes later, and `## Method` of `claude-code-loading.md` is the only other place that states it.
- **Resolution**: Fixed by dropping the sentence. `## Method` of `claude-code-loading.md` keeps the pitfall.

## Review 23

- **Found**: 2
- **Resolved**: A further test shows how links for each skill reach a worktree, which **A worktree** and the status follow, and the `snap-suite-*` skills are linked only in a package of the suite.

### 23.1 The worktree tests cover only a link of the whole skills folder, not links for each skill

- **Kind**: contradictions
- **Location**: **A worktree** of `### Enabling a project` and the worktree bullet of the broken local files in `### Status` of `## Setup`, and `## Worktrees` of [claude-code-loading.md](claude-code-loading.md)
- **Problem**: A worktree gets links of the skills of its own, "since otherwise it reads those of the main worktree", and the status reports a worktree without them because it reads the files of the main worktree. `## Worktrees` tests only `.claude/skills` as a link of the whole folder: alone in the main worktree, it reaches the worktree, and with a link in the worktree as well, the worktree gets only its own skills. With links for each skill, `.claude/skills/` is a regular folder, and in a project that defines skills of its own, it is committed, so every worktree has one, without the links. Whether the links in `.claude/skills/` of the main worktree then still reach a worktree, and whether they are kept out once the worktree has links of its own, is untested. If they still reach it, a worktree of a package whose links point to another checkout, such as the worktree of a run's item in `### Experiment runs`, gets two skills of the same name from two checkouts, and the status reason for a worktree without links does not hold as stated.
- **Suggestion**: Test a worktree with a committed `.claude/skills/` that holds a skill of the project, with links for each skill only in the main worktree and in both, record the results in `## Worktrees` of `claude-code-loading.md`, and adjust **A worktree** and `### Status` to them.
- **Doubt**: Claude Code likely finds the skills of a worktree the same way for a folder and for a link of the folder, so the results may match those of the folder link.
- **Resolution**: Fixed as suggested. A further test shows that with a committed `.claude/skills/`, the links of the main worktree do not reach a worktree, and with links of its own, a worktree gets only those, so no skill appears twice.

### 23.2 A project outside the suite gets the snap-suite skills

- **Kind**: correctness
- **Location**: The second local file of `### Enabling a project` of `## Setup`
- **Problem**: Enabling adds a link for each skill of the checkout to every project. `docs/suite/skills.md` names a skill `snap-suite-<name>` when it works only within the suite, such as `snap-suite-check`, which references suite docs. A project outside the suite then gets a skill that does not work in it, while the Task otherwise separates what a package of the suite gets, such as the suite layer. With a link for each skill, leaving them out is a matter of which links `snap-setup` adds, which the folder link did not allow.
- **Suggestion**: Add the links of the `snap-suite-*` skills only in a package of the suite, and let the status check the links against the same rule.
- **Doubt**: Today every project gets every skill, and a skill whose description names the suite is unlikely to be picked in another project.
- **Resolution**: Fixed as suggested.

## Review 24

- **Scope**: The changes of the resolve of review 23 and how they fit the rest of the Task.
- **Found**: 3
- **Resolved**: A further test covers links for each skill without a committed `.claude/skills/`, the bullet of `## Worktrees` names both cases, and **The project** names the links of the skills.

### 24.1 A worktree without its own local files is still said to get the skills of the main worktree in every project

- **Kind**: self-contradiction
- **Location**: Fourth bullet below the table of `## Worktrees` of [claude-code-loading.md](claude-code-loading.md)
- **Problem**: The bullet states without a condition that "A worktree without its own local files gets the skills of the main worktree". The added bullet after it shows that with a committed `.claude/skills/`, the links of the main worktree do not reach a worktree, which gets only the committed skill. Read alone, the first bullet holds only for a project that commits no `.claude/skills/`, so the two bullets disagree.
- **Suggestion**: Limit the bullet to a project that commits no `.claude/skills/`, or merge it with the added bullet.
- **Doubt**: The added bullet directly follows and names the exception.
- **Resolution**: Fixed by limiting the bullet to a project that commits no `.claude/skills/`.

### 24.2 The reach of links for each skill without a committed skills folder is stated as tested

- **Kind**: contradictions
- **Location**: **A worktree** of `### Enabling a project` of `## Setup`, and `## Worktrees` of [claude-code-loading.md](claude-code-loading.md)
- **Problem**: **A worktree** states that a worktree gets the skill links of the main worktree where the project commits no `.claude/skills/`, "as tested in `## Worktrees`". For that case, `## Worktrees` tests only `.claude/skills` as a link of the whole folder. With links for each skill, the main worktree has a regular, untracked `.claude/skills/` folder that holds the links, which is the layout the setup now creates and which the tests do not cover. The added test covers only a committed `.claude/skills/`. The conclusion likely holds, but it rests on a test of the former layout.
- **Suggestion**: Test a worktree of a project without a committed `.claude/skills/`, with links for each skill only in the main worktree, and record it in `## Worktrees`, or limit the reference to the case the tests cover.
- **Doubt**: The worktree gets links of its own in either case and the status reports one without them, so the result only affects the reason **A worktree** gives, not the setup.
- **Resolution**: Fixed with the first option. A further test shows that an untracked `.claude/skills/` with a link for each skill in the main worktree reaches a worktree, as the folder link does, so **A worktree** holds as written.

### 24.3 The project bullet still names a single link of the skills

- **Kind**: wording
- **Location**: **The project** of "Where these point" in `### Enabling a project` of `## Setup`
- **Problem**: The bullet states that "the import and the link point to the checkout of `snap/` it is enabled with". The project now gets a link for each skill that applies to it, and `### Status` speaks of "the links of the skills". The singular reads as the former link of the whole `.claude/skills` folder.
- **Suggestion**: Write "the import and the links of the skills point to the checkout".
- **Resolution**: Fixed as suggested.

## Review 25

- **Scope**: The changes of the resolve of review 24 and how they fit the rest of the Task.
- **Found**: 1
- **Resolved**: A further test shows that a worktree with links for each skill of its own gets only those, also where the project commits no `.claude/skills/`.

### 25.1 Links for each skill in both worktrees are untested where the project commits no skills folder

- **Kind**: contradictions
- **Location**: **A worktree** of `### Enabling a project` of `## Setup`, and the bullets on skills below the table of `## Worktrees` of [claude-code-loading.md](claude-code-loading.md)
- **Problem**: A worktree gets links for each skill of its own so that it reads its own and not those of the main worktree. Where the project commits no `.claude/skills/`, `## Worktrees` now shows that the untracked links of the main worktree reach a worktree without its own. That a worktree with links of its own then gets only those is tested for a link of the whole folder, in the third row of the table, and for a committed `.claude/skills/`, but not for an untracked `.claude/skills/` with a link for each skill in both worktrees, the layout the setup creates in such a project. If the links of the main worktree still reach it, a worktree whose links point to another checkout, such as the worktree of a run's item of a package in `### Experiment runs`, gets two skills of the same name from two checkouts.
- **Suggestion**: Test an untracked `.claude/skills/` with a link for each skill in the main worktree and in the worktree, pointing to different targets, and record the result in `## Worktrees`.
- **Doubt**: The folder link and the committed folder both keep the skills of the main worktree out once the worktree has its own, so the untracked folder likely behaves the same.
- **Resolution**: Fixed with a further test, recorded in `## Worktrees` of `claude-code-loading.md`: the worktree's own links win, so no skill appears twice. The Task holds as written.

## Review 26

- **Scope**: The change of the resolve of review 25 and how it fits the rest of the Task.
- **Found**: 1
- **Resolved**: The result for a worktree with links of its own is a bullet of its own.

### 26.1 The bullet on a worktree without its own local files also covers one with links of its own

- **Kind**: wording
- **Location**: Fourth bullet below the table of `## Worktrees` of [claude-code-loading.md](claude-code-loading.md)
- **Problem**: The bullet opens with "A worktree without its own local files" and its added sentence, "With links for each skill in the worktree as well, it gets only its own", describes a worktree that has links of its own. The subject of the bullet no longer fits its last two sentences: the added result is about a worktree with local files, and the sentence on the instructions after it again refers to one without them. The bullet after it already holds the result for a worktree with links of its own, for a committed `.claude/skills/`.
- **Suggestion**: Move the added sentence to the bullet on a worktree with links of its own, such as "With links of its own, the worktree gets only those, with or without a committed `.claude/skills/`", or put it after the sentence on the instructions.
- **Doubt**: "As well" makes clear that the sentence describes another case, and the result is stated correctly.
- **Resolution**: Fixed by moving the sentence into a bullet of its own.

## Review 27

- **Found**: 2
- **Resolved**: `### Worktrees with another pipeline` is dropped, since a worktree with its own local files reads only its own, and **A worktree** states it. The two rows on a parent `AGENTS.md` are merged with its condition.

### 27.1 The worktree of a run's item of a package reads another checkout but lies under .worktrees/

- **Kind**: self-contradiction
- **Location**: Sixth bullet of `### Experiment runs` and `### Worktrees with another pipeline` of `## Setup`
- **Problem**: `### Experiment runs` states that for an item of a package, the local files of the item's worktree point to the run's worktree of `snap/`, since `snap-pipeline-branch` points them to the checkout the session reads. `snap-pipeline-branch` creates the worktree under `.worktrees/` of the package's main worktree, as `git.md` describes. `### Worktrees with another pipeline` states that a worktree of another project that is meant to read another checkout of `snap/` than its main worktree, such as for a test of a pipeline change on an item of a package, lies outside the main worktree, since the `CLAUDE.local.md` of the main worktree reaches it and its import is approved for every worktree of the repository. The worktree of a run's item of a package is exactly such a worktree, so the two sections disagree, and the Task does not say where it lies or why the rule does not apply to it. A session started in it, such as to look at the result of a run, would load the layers of the main checkout next to those of the run's worktree.
- **Suggestion**: State that the rule does not apply to the worktree of a run's item, since the steps of a run are subagents of the run's session and no session of the run starts in it, and name what a later session started there reads. Otherwise state that the worktree of a run's item of a package lies outside the main worktree of the package, and how `snap-pipeline-branch` learns the location.
- **Doubt**: The steps of a run read only what the run's session loaded, as `### Experiment runs` states, so the worktree's files do not affect the run itself.
- **Resolution**: Fixed by dropping the rule. `## Worktrees` of `claude-code-loading.md` shows that a worktree with its own `CLAUDE.local.md` and skill links uses only its own, so the main worktree's import does not reach the worktree of a run's item, which `snap-pipeline-branch` gives files of its own. The rule only held for a worktree without them, which the status reports anyway. Does not hold, as review 28 shows.

### 27.2 Two rows of the Instructions table state the same case for a parent AGENTS.md

- **Kind**: redundant
- **Location**: Rows "`CLAUDE.md` or `AGENTS.md` in a parent folder above the repository" and "`AGENTS.md` in a parent folder above the repository with an `@` import of a file inside the repository" of `## Instructions` of [claude-code-loading.md](claude-code-loading.md)
- **Problem**: Since the fix of 8.2, the first row answers "Yes, with its imports of files inside the repository", which already covers the second row. Both rows also answer without the condition that the bullet below the table and the rows "Not loaded" for a repository with a `CLAUDE.md` or `CLAUDE.local.md` add, so a reader of either row alone takes a parent `AGENTS.md` to load in every repository.
- **Suggestion**: Drop the second row, and limit the first to a repository without `CLAUDE.md`, `CLAUDE.local.md` or `.claude/CLAUDE.md`, such as "Yes, with its imports of files inside the repository, unless an instruction file keeps `AGENTS.md` out".
- **Doubt**: The bullet below the table states that `AGENTS.md` is only a fallback, and the Task refers to the rows that state the condition.
- **Resolution**: Fixed as suggested.

## Review 28

- **Scope**: The changes of the resolve of review 27 and how they fit the rest of the Task.
- **Found**: 2
- **Resolved**: A further test shows that the approved import of the main worktree's `CLAUDE.local.md` loads in a worktree next to its own, so the resolution of 27.1 does not hold. `### Worktrees with another checkout` brings the rule back with the run's item as its exception, **A worktree** is split by case, and the status reports a worktree that points to another checkout than its main worktree.

### 28.1 That a worktree's own CLAUDE.local.md keeps out the approved import of the main worktree is not shown

- **Kind**: contradictions
- **Location**: The added sentence of **A worktree** of `### Enabling a project` of `## Setup`, and the third row of the table and the first bullet below it of `## Worktrees` of [claude-code-loading.md](claude-code-loading.md)
- **Problem**: The resolve of 27.1 drops `### Worktrees with another pipeline`, since a worktree's own files replace those of the main worktree, so a worktree of a package can point to another checkout of `snap/` and still lie under `.worktrees/`. The row it rests on, "`CLAUDE.local.md` and `.claude/skills` in the worktree as well", answers "The worktree's own import and skills, without those of the main worktree", and names only the import, which in that test points inside the repository and is skipped without an approval in any case, as `## Method` states for the tests. The first bullet below the table states without a condition that the `CLAUDE.local.md` of the main worktree reaches a worktree and that its import loads once approved. In a package, the approval holds for every worktree, so the case the removed section guarded, a worktree with its own `CLAUDE.local.md` whose main worktree imports the layers of another checkout with an approval, is not covered by a test, and the two statements of `## Worktrees` read as disagreeing.
- **Suggestion**: Test a worktree with a `CLAUDE.local.md` of its own while the main worktree's `CLAUDE.local.md` imports a file outside the repository and the approval is stored, record whether the main worktree's text and import load, and limit the first bullet below the table to a worktree without its own `CLAUDE.local.md`.
- **Doubt**: The row may already mean that the main worktree's file does not load at all, in which case its import cannot load either and only the wording of `## Worktrees` needs a fix.
- **Resolution**: Fixed with the test as suggested. It shows the opposite of what 27.1 assumed: with the approval stored, both files load with their imports. `## Worktrees` of `claude-code-loading.md` records it, and the Task brings back the rule of the removed section, as `### Worktrees with another checkout`.

### 28.2 A worktree is said to get the skill links of the main worktree right before its own files replace them

- **Kind**: wording
- **Location**: **A worktree** of `### Enabling a project` of `## Setup`
- **Problem**: The bullet states that a worktree gets its own `CLAUDE.local.md` and skill links, then "It gets the skill links of the main worktree only where the project commits no `.claude/skills/`", then that "Its own files replace those of the main worktree". The middle sentence describes a worktree without its own files, but its subject is the worktree that the bullet just gave its own, so it reads as the worktree getting the links of the main worktree next to its own, against the added sentence.
- **Suggestion**: Name the condition in the middle sentence, such as "Without them, it gets the skill links of the main worktree only where the project commits no `.claude/skills/`".
- **Doubt**: "since otherwise" in the sentence before introduces the case without own files, so the meaning can be followed.
- **Resolution**: Fixed by splitting **A worktree** into the case without and with its own files.

## Review 29

- **Scope**: The changes of the resolve of review 28 and how they fit the rest of the Task.
- **Found**: 3
- **Resolved**: Further tests show that the main worktree's local hook reaches a worktree outside it and its `CLAUDE.local.md` does not. The status case is limited to a worktree below the main worktree, and the reason for the run's item worktree is where `snap-pipeline-branch` creates it.

### 29.1 The status reports a worktree outside the main worktree as broken for pointing to another checkout

- **Kind**: self-contradiction
- **Location**: The fourth broken-file case of `### Status`, and the first bullet of `### Worktrees with another checkout` of `## Setup`
- **Problem**: The status reports a worktree whose import points to another checkout than the import of the main worktree, "since a session in the worktree then reads both once the import is approved". `### Worktrees with another checkout` places a worktree that a session is meant to read with another checkout outside the main worktree, so the `CLAUDE.local.md` of the main worktree does not reach it and the session reads only its own. The status as described cannot tell the two apart and reports the intended layout as broken, with a reason that does not hold for it.
- **Suggestion**: Limit the case to a worktree that lies below the main worktree, such as under `.worktrees/`, which is where the main worktree's `CLAUDE.local.md` reaches it.
- **Resolution**: Fixed as suggested.

### 29.2 A worktree outside the main worktree may get no status hook

- **Kind**: missing
- **Location**: First bullet of `### Worktrees with another checkout`, the hook sub-bullet of **A worktree** and the second bullet of "How they are added" of `### Enabling a project` of `## Setup`
- **Problem**: A worktree gets no hook of its own, since the hook of the main worktree reaches it, and the script of `snap-setup` adds the hook only in the main worktree. `## Hooks` of [claude-code-loading.md](claude-code-loading.md) tests the reach of the main worktree's `.claude/settings.local.json` only for a worktree under `.worktrees/`, which lies inside the main worktree, as the intro of `## Worktrees` states. The Task now places a worktree with another checkout outside the main worktree. If the main worktree's local settings reach a worktree only as a parent folder, such a worktree runs no status hook, and no instruction file states that SNAP is enabled, so the check of `### Global` tells the session that SNAP is not enabled and that `/snap-setup` enables it, while `snap-setup` adds no hook in a worktree.
- **Suggestion**: Test whether the hook of the main worktree's `.claude/settings.local.json` runs for a session in a worktree outside the main worktree, record it in `## Hooks`, and otherwise let `snap-setup` add the hook in a worktree that lies outside the main worktree.
- **Doubt**: Claude Code may find the local settings of the main worktree through the shared repository rather than through the parent folders, in which case the hook reaches every worktree.
- **Resolution**: Rejected after a further test: the hook of the main worktree's `.claude/settings.local.json` runs for a worktree outside the main worktree, recorded in `## Hooks` of `claude-code-loading.md`. A second test confirms that its `CLAUDE.local.md` does not reach such a worktree, which the rule relies on. `### Worktrees with another checkout` states both.

### 29.3 The worktree of a run's item is said to stay under .worktrees/ so that compare finds it

- **Kind**: weak reason
- **Location**: Second bullet of `### Worktrees with another checkout` of `## Setup`
- **Problem**: The bullet states that the worktree of a run's item "stays under `.worktrees/`, where `compare` finds it". The docstring of `experiment.py` states that `compare` finds the branch of each run through its session id in the committed `metrics.md` of the local `pipeline/` branches and reads from that branch without a checkout of it, so the location of the worktree does not matter to `compare`. The fifth bullet of `### Experiment runs` gives the repository, not the location, as what `compare` needs. The reason the worktree lies under `.worktrees/` is that `snap-pipeline-branch` creates it there, as `git.md` describes.
- **Suggestion**: Give that reason instead, such as "so it stays under `.worktrees/`, where `snap-pipeline-branch` creates it".
- **Resolution**: Fixed as suggested.

## Review 30

- **Scope**: The changes of the resolve of review 29 and how they fit the rest of the Task.
- **Found**: 2
- **Resolved**: A further test shows that the approval holds for a worktree outside the main worktree, and the status and **A worktree** name what such a worktree gets without its own files.

### 30.1 The approval is said to hold for every worktree, but was tested only for one below the main worktree

- **Kind**: contradictions
- **Location**: **The project** of `### Enabling a project` and the first bullet of `### Worktrees with another checkout` of `## Setup`, and the intro and the bullet on the approval of `## Worktrees` of [claude-code-loading.md](claude-code-loading.md)
- **Problem**: **The project** states that the approval holds for every worktree and subfolder of the repository, and `## Worktrees` states that a new worktree does not ask again. The intro of `## Worktrees` states that the tests used a worktree under `.worktrees/` of the main worktree, which is a subfolder of it, and `## Instructions` shows that an approval stored for the root of the repository holds for a session in a subfolder. The result may therefore come from the worktree being a subfolder, not from it being a worktree of the repository. The resolve now places a worktree with another checkout outside the main worktree, and the two added rows test such a worktree only for `CLAUDE.local.md` of the main worktree and for its hook, not for the approval. If the approval does not hold there, its first session shows the dialog again, which the Task does not mention. The intro of `## Worktrees` also no longer covers the added row of a worktree outside the main worktree.
- **Suggestion**: Test whether an import of the worktree's own `CLAUDE.local.md` loads in a worktree outside the main worktree while the approval is stored only for the main worktree, record it in `## Worktrees`, and limit the statements on the approval to what holds. Name in the intro of `## Worktrees` that one case uses a worktree outside the main worktree.
- **Doubt**: A second dialog is a small cost and the status reports a declined approval, so the setup holds either way.
- **Resolution**: Fixed with the test as suggested: the approval stored for the main worktree holds for a worktree outside it. `## Worktrees` of `claude-code-loading.md` records it and names the layout in its intro, and **The project** states it.

### 30.2 The status gives a worktree without its own files outside the main worktree a reason that does not hold

- **Kind**: self-contradiction
- **Location**: Second broken-file case of `### Status`, and the first sub-bullet of **A worktree** of `### Enabling a project` of `## Setup`
- **Problem**: The status reports a worktree without its own `CLAUDE.local.md` and skill links, "so it reads the files of the main worktree instead", and **A worktree** states that without them it gets the `CLAUDE.local.md` of the main worktree. The added row of `## Worktrees` of [claude-code-loading.md](claude-code-loading.md) shows that the `CLAUDE.local.md` of the main worktree does not reach a worktree outside it, and `## Skills` shows that `.claude/skills` of a parent folder is not found, so such a worktree reads neither, while the status hook of the main worktree still reaches it. The report is still right, but its reason and the sub-bullet hold only for a worktree below the main worktree.
- **Suggestion**: Limit the reason and the sub-bullet to a worktree below the main worktree, and add that one outside it gets neither the instructions nor the skills, such as "so it reads the files of the main worktree instead, or none outside the main worktree".
- **Doubt**: The status reports the worktree in both cases, and a worktree outside the main worktree without its own files is created only by hand.
- **Resolution**: Fixed as suggested.

## Review 31

- **Scope**: The changes of the resolve of review 30 and how they fit the rest of the Task.
- **Found**: 2
- **Resolved**: Further tests show that the skill links of the main worktree reach a worktree outside it, and that its own links replace them there. **A worktree** and the status case are split by layout accordingly.

### 31.1 A worktree outside the main worktree is said to get no skills, which is untested and contradicted by the sentence after it

- **Kind**: self-contradiction
- **Location**: First sub-bullet of **A worktree** of `### Enabling a project` of `## Setup`, and the fourth bullet below the table of `## Worktrees` of [claude-code-loading.md](claude-code-loading.md)
- **Problem**: The sub-bullet states that a worktree outside the main worktree without its own files "gets neither its instructions nor its skills". For the instructions, the added row of `## Worktrees` shows it. For the skills, no case of `## Worktrees` uses a worktree outside the main worktree, and the fourth bullet below the table states without a condition that a worktree without its own local files gets the skills of the main worktree where the project commits no `.claude/skills/`. The next sentence of the sub-bullet, "It gets the skill links of the main worktree only where the project commits no `.claude/skills/`", now follows the sentence on the worktree outside the main worktree, so it reads as applying to it and states the opposite. "its instructions nor its skills" also leaves open whether "its" is the worktree or the main worktree.
- **Suggestion**: Test whether the skill links of the main worktree reach a worktree outside it and record the result in `## Worktrees`, limiting the fourth bullet below the table to the layout it holds for. Then move the sentence on the worktree outside the main worktree after the one on the skill links, such as "A worktree outside the main worktree gets neither the instructions nor the skills of the main worktree".
- **Doubt**: Claude Code finds skills through the folders above the session, which do not include the main worktree for a worktree outside it, so the claim likely holds, and the status reports such a worktree in either case.
- **Resolution**: Fixed with the test as suggested. It shows that the skill links of the main worktree do reach a worktree outside it, so the claim was wrong. A worktree outside the main worktree without its own files gets no instructions but the skills of the main worktree, and with links of its own, only those.

### 31.2 The status case for a worktree without its own files ends with a clause that reads as applying to one outside the main worktree

- **Kind**: wording
- **Location**: Second broken-file case of `### Status` of `## Setup`
- **Problem**: The case lists three outcomes joined with "or", the last one "neither instructions nor skills when it lies outside the main worktree", and then adds "and misses the instructions where their import is not approved". The added clause belongs to a worktree below the main worktree, but now follows the outcome for one outside it, which already misses the instructions in any case, so the sentence reads as if the approval matters there.
- **Suggestion**: Split the case by layout, such as one sentence for a worktree below the main worktree, which reads the files of the main worktree, or no skills where the project commits `.claude/skills/`, and misses the instructions where their import is not approved, and one for a worktree outside it, which gets neither.
- **Doubt**: The meaning can be followed, and the case is reported either way.
- **Resolution**: Fixed as suggested, with one sentence for the skills and one for each layout.

## Review 32

- **Scope**: The changes of the resolve of review 31 and how they fit the rest of the Task.
- **Found**: 2
- **Resolved**: The cases of a worktree without its own files are listed only in `## Worktrees` of `claude-code-loading.md`, limited to what was tested, and **A worktree** and the status refer to them. A worktree with its own files is split by layout.

### 32.1 The bullet on a worktree without its own files claims the instructions and layouts for a worktree outside the main worktree that the rows do not show

- **Kind**: self-contradiction
- **Location**: Fourth bullet below the table of `## Worktrees` of [claude-code-loading.md](claude-code-loading.md), and the first sub-bullet of **A worktree** of `### Enabling a project` of `## Setup`
- **Problem**: The bullet now covers a worktree "below the main worktree or outside it" and ends with "It gets its instructions only where the import of the main worktree is approved". The row "`CLAUDE.local.md` only in the main worktree, for a session in a worktree outside the main worktree" answers "Not loaded", so a worktree outside the main worktree gets no instructions, approved or not, as the Task states. The bullet also names both a link of the whole folder and an untracked `.claude/skills/` with a link for each skill for the worktree outside, while the added row tests only a link for each skill. The sub-bullet of the Task states that "Either" layout gets no skill links of the main worktree where the project commits `.claude/skills/`, "as tested", while the bullet on a committed `.claude/skills/` tests only a worktree under `.worktrees/`.
- **Suggestion**: Limit the instructions sentence of the bullet to a worktree below the main worktree, and the layouts it names to what was tested for each, and limit "as tested" of the sub-bullet to the cases the rows cover, or test a committed `.claude/skills/` for a worktree outside the main worktree.
- **Doubt**: A committed `.claude/skills/` exists in every worktree, so the links of the main worktree likely stay out there as well, and the status reports such a worktree in either case.
- **Resolution**: Fixed by limiting the bullet of `## Worktrees` to the tested layouts, and by replacing the cases in the Task with a reference to it, since the setup reports such a worktree in every case and does not depend on what it reads.

### 32.2 A worktree with its own files is said to still get the CLAUDE.local.md of the main worktree in every layout

- **Kind**: self-contradiction
- **Location**: Second sub-bullet of **A worktree** of `### Enabling a project` of `## Setup`
- **Problem**: The first sub-bullet is now split by layout, and states that a worktree outside the main worktree gets no instructions of the main worktree. The second sub-bullet, for a worktree with its own files, states without a layout that "The `CLAUDE.local.md` of the main worktree still reaches it and, once its import is approved, loads next to the worktree's own". `## Worktrees` of [claude-code-loading.md](claude-code-loading.md) shows that it does not reach a worktree outside the main worktree, which is what `### Worktrees with another checkout` relies on for placing such a worktree there.
- **Suggestion**: Limit the sentence to a worktree below the main worktree, and add that one outside it reads only its own, as `### Worktrees with another checkout` describes.
- **Resolution**: Fixed as suggested.

## Review 33

- **Scope**: The changes of the resolve of review 32 and how they fit the rest of the Task.
- **Found**: nothing

## Review 34

- **Found**: 3
- **Resolved**: `snap-setup` resets a declined answer on every run and enables the main worktree when run in a worktree, `### Workspace folder` states the case of a project that is not enabled, and reading the approval from `~/.claude.json` is recorded as a decision.

### 34.1 A project in the workspace folder that is not enabled still gets the workspace AGENTS.md and its imports

- **Kind**: contradictions
- **Location**: `### Workspace folder` of `## Setup`, and the scenarios **Project without SNAP** and **New clone**
- **Problem**: `### Workspace folder` keeps the workspace `AGENTS.md` out of the sessions of `snap/` and of an enabled package, since their `CLAUDE.md` or `CLAUDE.local.md` keeps it out. A project in the workspace folder that is not enabled has neither, such as a package cloned after `setup.sh` ran, which **New clone** describes as not enabled, or any other project placed there. `## Instructions` and `## Worktrees` of [claude-code-loading.md](claude-code-loading.md) show that an `AGENTS.md` of a parent folder reaches such a repository, and that its imports outside the repository need the approval. Its first interactive session therefore shows the dialog "Allow external CLAUDE.md file imports?" for the layers, before `snap-setup` ran. Approving loads the global and the suite layer, while the check says that SNAP is not enabled, against **Project without SNAP**. Declining stores the declined answer for the repository, so after a later `snap-setup` the import of `CLAUDE.local.md` is left out without a dialog, while **A declined approval** only resets it when `snap-setup` runs again. The resolution of 7.1 relies on `setup.sh` enabling every package, which does not cover a project added later.
- **Suggestion**: State the case in `### Workspace folder`, and let the script of `snap-setup` reset a declined answer on every run, not only on a second one, or keep the workspace `AGENTS.md` out of the repositories below it in another way.
- **Doubt**: A project is added to the workspace folder rarely, and the workspace status reports a package that is not enabled.
- **Resolution**: Fixed with the first option. `### Workspace folder` states the case, and every run of `snap-setup` resets a declined answer.

### 34.2 snap-setup in a worktree of a project whose main worktree is not enabled adds no status hook

- **Kind**: correctness
- **Location**: Second bullet of "How they are added" of `### Enabling a project` of `## Setup`
- **Problem**: The script of `snap-setup` adds the hook only in the main worktree, and in a worktree only `CLAUDE.local.md` and the links of the skills, "since the hook of the main worktree reaches it". Where the user runs `snap-setup` first in a worktree, such as one created with `git worktree add` in a project not enabled yet, the main worktree has no hook. The worktree then gets the instructions and the skills without a status, and the check in `~/.claude/CLAUDE.md` says that SNAP is not enabled, unless an instruction file states it, which the Task names only for the `CLAUDE.md` of `snap/`.
- **Suggestion**: Let the script add the hook to the main worktree when it runs in a worktree and the main worktree has none, or let it enable the main worktree as well.
- **Doubt**: A project is usually enabled from its main worktree.
- **Resolution**: Fixed by enabling the main worktree as well.

### 34.3 The status reads the approval from ~/.claude.json without a decision, against the reason of an earlier resolution

- **Kind**: missing decision
- **Location**: Sixth bullet of `### Status` of `## Setup`, and `### How is the import approved?` of `## Decisions`
- **Problem**: The status reads `hasClaudeMdExternalIncludesApproved` of the repository in `~/.claude.json` to report an import that is not approved. The resolution of 1.2 rejected this, since "Reading `~/.claude.json` would depend on a file internal to Claude Code", and the reason of `### How is the import approved?` argues against relying on the format of that file. The Task has since chosen to read it, and `snap-setup` writes to it for a declined approval, but no decision records the question, its options and why relying on the file is accepted. Someone could reasonably have kept the check in `~/.claude/CLAUDE.md` as the only report.
- **Suggestion**: Record a decision, such as `### How does the status learn whether the import is approved?`, with the check in `~/.claude/CLAUDE.md` and reading `~/.claude.json` as options, and the dependence on the file as the accepted limitation.
- **Doubt**: The reason of `### How is the import approved?` already accepts writing to the file in a rare case, which may be read as accepting the dependence.
- **Resolution**: Fixed as suggested, with the dependence on the file as the accepted cost. The status also reports a missing key, so a change of the format shows.

## Review 35

- **Scope**: The changes of the resolve of review 34 and how they fit the rest of the Task.
- **Found**: 3
- **Resolved**: **Project without SNAP** is limited to projects outside the workspace folder, the workspace bullet states what an approval there loads and limits the report to packages, and the status tells an unanswered dialog from a missing key, as the test of the dialog recorded.

### 35.1 Approving the imports of the workspace AGENTS.md in a project that is not enabled loads the layers, against Project without SNAP

- **Kind**: contradictions
- **Location**: Fourth bullet of `### Workspace folder` of `## Setup`, and the scenario **Project without SNAP**
- **Repeats**: 34.1
- **Problem**: The added bullet states that a project in the workspace folder that is not enabled gets the workspace `AGENTS.md` and that its first interactive session asks to approve the imports of the layers. It names what follows from a declined answer, which `snap-setup` resets, but not what follows from an approval: the session loads the global and the suite layer while the check says that SNAP is not enabled, and without the skills. **Project without SNAP** still states without a condition that such a session "gets nothing else from SNAP". The resolve of 34.1 covered the declined answer and stated the dialog, but left this part of the contradiction.
- **Suggestion**: Limit **Project without SNAP** to projects outside the workspace folder, or state in the bullet that an approval there loads the layers without the skills and the status until `snap-setup` runs, and that `snap-setup` tells the user to approve when it runs.
- **Doubt**: A project is added to the workspace folder rarely, and the user approves the dialog knowingly.
- **Resolution**: Fixed with both options: the scenario is limited to projects outside the workspace folder, and the bullet states what an approval loads.

### 35.2 A missing key in ~/.claude.json is reported as a change of the format, while it may only mean the dialog has not been shown yet

- **Kind**: correctness
- **Location**: Seventh bullet of `### Status` of `## Setup`, and the reason of `### How does the status learn whether the import is approved?`
- **Problem**: The status reports a missing `hasClaudeMdExternalIncludesApproved` "so a change of the format of the file shows". `## Instructions` of [claude-code-loading.md](claude-code-loading.md) records the keys only after the dialog was answered, so whether the key exists before the first dialog is not recorded. If it does not, every enabled project reports a change of the format until its first dialog, such as in the first session after enabling, whose hook may run before the user answers. The two causes then cannot be told apart by the report.
- **Suggestion**: Report a missing key together with a missing `hasClaudeMdExternalIncludesWarningShown` as an approval not asked for yet, and only a missing key after the dialog was shown as a possible change of the format, or record in `claude-code-loading.md` which keys exist before the first dialog.
- **Doubt**: The report is shown only until the first dialog is answered, and either wording leads the user to approve.
- **Resolution**: Fixed as suggested, from the test of the dialog: after the folder is trusted, both keys exist with `false` until the dialog is answered, now recorded in `## Instructions` of `claude-code-loading.md`.

### 35.3 The workspace status is said to report any project that is not enabled, but covers only the packages

- **Kind**: contradictions
- **Location**: Fourth bullet of `### Workspace folder` and last bullet of `### Status` of `## Setup`, and the scenario **Workspace status**
- **Problem**: The added bullet covers "a project in the workspace folder that is not enabled" and states that "The workspace status reports the project as not enabled". The last bullet of `### Status` and **Workspace status** name only "each package that is not enabled", found through the packages of the suite, so a project in the workspace folder that is no package of the suite is not reported.
- **Suggestion**: Limit the sentence of the bullet to a package of the suite, or let the workspace status report every repository of the workspace folder that is not enabled.
- **Doubt**: The workspace folder holds only the packages of the suite in practice.
- **Resolution**: Fixed with the first option.

## Review 36

- **Found**: 5

### 36.1 Agents other than Claude Code are not told about the layers in snap/

- **Kind**: contradictions
- **Location**: First bullet of `### snap/ itself` and last bullet of `### Workspace folder` of `## Setup`, and `### How does the setup stay open to other agents?` of `## Decisions`
- **Problem**: The decision states that what a project commits works for any agent that reads `AGENTS.md`, since the committed lines tell another agent that the project uses SNAP and where its instructions are. In `snap/`, only the committed `CLAUDE.md` states that SNAP is set up and imports the global and the suite layer, and its `AGENTS.md` no longer imports the suite layer. An agent that reads only `AGENTS.md`, such as Codex, gets the repository-specific context of `snap/` without any sign of the layers, so the project that defines SNAP is the one where the setup is not open to other agents.
- **Suggestion**: Keep the statement and the imports of the layers in the `AGENTS.md` of `snap/`, such as `@agents/AGENTS-global.md` and `@agents/AGENTS-shared.md`, and let its `CLAUDE.md` hold only what is specific to Claude Code and `@AGENTS.md`.
- **Resolution**: fixed. The `AGENTS.md` of `snap/` now states that it uses SNAP and imports both layers from inside the repository. Its `CLAUDE.md` only imports `@AGENTS.md` and keeps the workspace `AGENTS.md` out. The bullet of `### Workspace folder` follows.

### 36.2 The states of the status do not cover snap/

- **Kind**: correctness
- **Location**: Third bullet of `### Status` of `## Setup`, and the third bullet of `### snap/ itself`
- **Problem**: `snap/` commits the status hook in `.claude/settings.json`, and one status script serves the workspace folder and a single enabled project. The script tells the states apart by whether `AGENTS.md` imports `.snap/` and whether `.snap/` exists. `snap/` has neither, since it imports its layers from inside the repository, so the status of every session of `snap/` falls into **Not enabled**. The checks of **Enabled**, such as whether the checkout is behind its remote and whether the skill links are broken, are not stated for `snap/`, where the checkout is the repository itself and `.claude/skills` is one committed link.
- **Suggestion**: Add `snap/` as a state of its own, or state how the script recognizes it, such as by its committed `CLAUDE.md`, and which reports apply to it.
- **Resolution**: fixed. `### Status` adds `snap/` as a state of its own, recognized by `agents/AGENTS-global.md` in the repository, with the reports that apply to it.

### 36.3 The check names a fresh clone as a place without a hook, while every clone of snap/ commits one

- **Kind**: self-contradiction
- **Location**: Second bullet of `### Global` of `## Setup`, and the third and fourth bullet of `### snap/ itself`
- **Problem**: `### Global` states that "every enabled main worktree and the workspace folder have one, and no other project does", and names a fresh clone as a place where no hook runs. `### snap/ itself` commits the hook in `.claude/settings.json`, so every clone and every worktree of `snap/` has one, including a fresh clone. The sentence leaves the reader unsure whether a session of a fresh clone or a worktree of `snap/` relies on the hook or on the text of the instruction files.
- **Suggestion**: Limit the sentence to projects other than `snap/`, and name the clones and the worktrees of `snap/` as having the committed hook, apart from a session in a subfolder.
- **Resolution**: fixed. The sentence of `### Global` names every clone and worktree of `snap/` as having a hook, and limits the fresh clone to a package.

### 36.4 A declined approval in a subfolder of snap/ has no way back

- **Kind**: correctness
- **Location**: Fifth bullet of `### snap/ itself`, **A declined approval** of `### Enabling a project` of `## Setup`, and the third bullet of `### Global`
- **Problem**: A session started in a subfolder of `snap/` asks once to approve the imports of its `CLAUDE.md`. Declining stores the answer, and Claude Code does not ask again. The reset of a declined answer is part of the script of `snap-setup` for a project other than `snap/`, while in `snap/` `snap-setup` only reports that `snap/` is set up through its committed files. The check then tells the session to say that SNAP is not set up here and that `/snap-setup` sets it up, which in `snap/` does not change anything, so every later session in a subfolder of `snap/` misses the layers.
- **Suggestion**: Let `snap-setup` reset a declined answer in `snap/` as well, and let the check or the `CLAUDE.md` of `snap/` name it for a missing approval.
- **Doubt**: A session of `snap/` starts in its root in nearly every case, as the reason of `### Does a session in a subfolder of snap/ show a status?` states, and the root needs no approval.
- **Resolution**: fixed. The doubt holds for the frequency, but the fix costs one sentence: `snap-setup` in `snap/` resets a declined approval of the repository, so the advice of the check holds there too.

### 36.5 A worktree of a package without its own local files is said to get no layers, while the workspace AGENTS.md reaches it

- **Kind**: correctness
- **Location**: Second sub-bullet of **A worktree** of `### Enabling a project` of `## Setup`
- **Problem**: The sub-bullet states that a worktree without its own links gets the skills of the main worktree "and no layers". `## Worktrees` of [claude-code-loading.md](claude-code-loading.md) shows that an `AGENTS.md` of a parent folder above the main worktree, such as the workspace folder, reaches a worktree, and `### Workspace folder` states that a project in the workspace folder that is not set up gets the workspace `AGENTS.md` and, once approved, its layers. A worktree of a package under `.worktrees/` therefore gets the layers of the workspace checkout, which the check may also take as loaded SNAP instructions.
- **Suggestion**: Limit "and no layers" to a project outside the workspace folder, and state that a worktree of a package gets the layers of the workspace `AGENTS.md`.
- **Doubt**: The status hook of the main worktree reaches the worktree and reports it as not set up in every case.
- **Resolution**: fixed. The sub-bullet limits "no layers" to layers of its own, and states that inside the workspace folder the worktree gets the layers of the workspace `AGENTS.md`.

## Review 37

- **Scope**: The changes of the resolve of review 36 and how they fit the rest of the Task.
- **Found**: 4

### 37.1 A session in a subfolder of snap/ without the approval is told that SNAP is not enabled

- **Kind**: correctness
- **Location**: First and second bullet of `### snap/ itself`, and the check in `### Global` of `## Setup`
- **Problem**: The resolve of 36.1 moved the statement that the repository uses SNAP from the `CLAUDE.md` of `snap/` into its `AGENTS.md`, which `CLAUDE.md` now imports with `@AGENTS.md`. A session started in a subfolder, such as `docs/`, loads an import of a file inside the repository only once the approval is stored, as `## Instructions` of [claude-code-loading.md](claude-code-loading.md) shows, and the `CLAUDE.md` in the root keeps `AGENTS.md` from loading directly. Before the approval, or after a declined one, the session then loads only the text of `CLAUDE.md`, which no longer states that the repository uses SNAP. The check of `~/.claude/CLAUDE.md` finds no instruction file that states it and says that SNAP is not enabled for this project, instead of naming the missing approval, which `### Global` relies on for a subfolder of `snap/`.
- **Suggestion**: Let the text of the `CLAUDE.md` of `snap/` also state that the repository uses SNAP and is set up through its committed files, next to `@AGENTS.md` and the note on the approval.
- **Resolution**: fixed. The text of the `CLAUDE.md` of `snap/` states again that the repository uses SNAP, set up through its committed files, so the check finds it without the approval.

### 37.2 The status of snap/ reports a declined approval, while its hook does not run where an approval is needed

- **Kind**: correctness
- **Location**: State **`snap/`** of the third bullet of `### Status` of `## Setup`, and the sixth bullet of `### snap/ itself`
- **Problem**: The added state names a declined approval as the one report of the broken cases that applies to `snap/`. A session in the root of a clone or a worktree of `snap/` needs no approval, and a session in a subfolder, the only place that asks for one, runs no hook of `.claude/settings.json` and shows no status, as `### snap/ itself` states. The report therefore never reaches a session that misses the layers. A declined approval is also not one of "the broken cases below", which it refers to, but a bullet of its own after them.
- **Suggestion**: Leave the approval out of the state **`snap/`**, and rely on the check and the `CLAUDE.md` of `snap/` for a session in a subfolder, as decided in `### Does a session in a subfolder of snap/ show a status?`.
- **Resolution**: fixed. The state **`snap/`** names no broken case, and states that a session that needs the approval runs no hook and relies on the check.

### 37.3 The status is said to tell three states apart, but lists four

- **Kind**: self-contradiction
- **Location**: Third bullet of `### Status` of `## Setup`
- **Problem**: The resolve of 36.2 added **`snap/`** as a fourth state below "It tells three states apart". The count no longer matches the list, and a count of the cases goes out of date with each added state.
- **Suggestion**: Drop the count, such as "It tells these states apart".
- **Resolution**: fixed. "It tells these states apart", without a count.

### 37.4 A worktree of a package is said to read only its own layers, while the workspace AGENTS.md reaches it as well

- **Kind**: contradictions
- **Location**: First and second sub-bullet of **A worktree** of `### Enabling a project` of `## Setup`
- **Problem**: The resolve of 36.5 states in the second sub-bullet that a worktree inside the workspace folder gets the layers of the workspace `AGENTS.md`. The first sub-bullet, right above it, still states without a condition that a worktree with its own `.snap/` "reads only its own layers". Inside the workspace folder, it reads the layers of the workspace `AGENTS.md` as well, which load once only where its `.snap/` points to the checkout of the workspace, as `### Workspace folder` describes, such as not for the worktree of a run's item of a package.
- **Suggestion**: Limit "reads only its own layers" to the `AGENTS.md` of the main worktree, such as "reads its own layers, not those of the main worktree", and refer to `### Workspace folder` for the layers of the workspace.
- **Doubt**: `### Workspace folder` already states that a package set up with another checkout reads both, and the sessions of a run start in the run's worktree, not in the item's.
- **Resolution**: fixed. The first sub-bullet says the worktree reads its own layers, not those of the main worktree, and refers to `### Workspace folder` for the layers of the workspace. The doubt holds for the run's item, but the unconditional "only" was wrong for every worktree of a package in the workspace.

## Review 38

- **Found**: 4

### 38.1 A fresh clone of a package in the workspace folder loads the layers of the workspace, so the check may not say that it is not set up

- **Kind**: correctness
- **Location**: The check in `### Global` and the fifth bullet of `### Workspace folder` of `## Setup`, and the scenarios **Not set up here** and **New clone**
- **Problem**: A fresh clone of a package in the workspace folder has no local hook, so the check relies on the text of the instruction files. Its committed `AGENTS.md` states that the project uses SNAP, and its imports through `.snap/` are skipped. Once the imports of the workspace `AGENTS.md` are approved, the same global and suite layer load from `snap/`, as `### Workspace folder` states. The check asks whether "the SNAP instructions it imports did not load", which the session cannot tell apart from the same layers loaded through the workspace `AGENTS.md`. It may then stay silent, although the session has no skills and no status, while **Not set up here** and **New clone** require it to say that SNAP is not set up here.
- **Suggestion**: Base the check on the missing status instead of the missing instructions: if an instruction file states that the project uses SNAP and no hook reported a status, say that SNAP is not set up here, unless the file states that the project is set up through its committed files, as the `CLAUDE.md` of `snap/` does.
- **Resolution**: fixed. The check no longer relies on whether the layers loaded: it says that SNAP is not set up here when an instruction file states that the project uses SNAP and none states that it is set up through its committed files. `### Global` states why.

### 38.2 Generic agent support no longer names the instructions, while no other agent was tested to read the layers

- **Kind**: missing context
- **Location**: **Generic agent support** in `ideas.md`, and `### How does the setup stay open to other agents?` of `## Decisions`
- **Problem**: The idea now names only the skills and the status as what other agents lack, since the committed `AGENTS.md` "imports the layers, which other agents read as well". An agent such as Codex reads `AGENTS.md` but does not resolve `@` imports, so it gets only the sentence that the instructions are in `.snap/`. The decision relies on `## Reading instead of loading` of [claude-code-loading.md](claude-code-loading.md), which tested only Claude Code, told by an explicit check, and in which the real layers were read in full in 0 of 3 sessions under their own names. Whether another agent reads the layers is open, and neither the idea nor the decision names it, so the item that picks up the idea starts from a claim that is not shown.
- **Suggestion**: Let the idea name the instructions again, such as whether an agent without `@` imports reads the files of `.snap/` from the committed sentence, and limit the reason of the decision to Claude Code being tested.
- **Resolution**: fixed. The idea names the instructions again and that no agent other than Claude Code was tested to read `.snap/`. The reason of the decision limits the reading test to Claude Code.

### 38.3 An instruction file of a parent folder above an enabled project keeps its AGENTS.md out without a report

- **Kind**: missing
- **Location**: Last bullet of the committed part of `### Enabling a project` and the third broken case of `### Status` of `## Setup`
- **Problem**: Both bullets name a `CLAUDE.md`, `CLAUDE.local.md` or `.claude/CLAUDE.md` of the project as what keeps its `AGENTS.md` from loading. `## Instructions` of [claude-code-loading.md](claude-code-loading.md) shows that a `CLAUDE.md` of a parent folder above the repository does as well, and `### Workspace folder` relies on this. An enabled project below such a file, such as one in a folder that holds a `CLAUDE.md` for several projects, loads none of its layers, while the status reports it as enabled and not broken.
- **Suggestion**: Let `snap-setup` and the status also check the parent folders of the project for these files, apart from `~/.claude/CLAUDE.md`.
- **Doubt**: The case is unlikely on this machine, where only the workspace folder holds projects and it gets no such file.
- **Resolution**: fixed. The doubt holds for this machine, but the check is cheap and the setup also serves projects outside the workspace. The broken case of `### Status` and the bullet of `### Enabling a project` include an instruction file of a parent folder.

### 38.4 The Task decides how to reach the goal, which the stage leaves to the Plan

- **Kind**: misplaced
- **Location**: `## Setup` and the decisions with the source `agent` in `## Decisions`
- **Problem**: `## Approach` of the Task stage leaves how to reach the goal to the Plan stage and records only an approach the user chooses. `## Setup` describes the design in detail, such as the format of the committed lines, the patterns of `.git/info/exclude`, how the status script tells its states apart and where the worktree of a run lies, and five decisions have the source `agent`, such as `### Where does snap-setup live?` and `### How does the status learn whether the import is approved?`. The Plan stage then starts from a design that no review of a plan has checked, and the Task changes with every detail of the approach, as its 38 reviews show.
- **Suggestion**: Keep in the Task the scenarios, the goal, the requirements and the decisions of the user, and move `## Setup` and the decisions of the agent into the Plan.
- **Doubt**: The user reworked the Task around this design, and most of `## Setup` follows from decisions of the user and from the tests the Task builds on, so the Plan may take it over with little change.
- **Resolution**: rejected. The user asked to cover in the Task the points normally left to the Plan, and reworked `## Setup` with the user's own design. The Plan takes it over and checks it.

## Review 39

- **Scope**: The changes of the resolve of review 38 and how they fit the rest of the Task.
- **Found**: 2

### 39.1 The new check tells every subagent of a set-up project that SNAP is not set up here

- **Kind**: correctness
- **Location**: The check in the second bullet of `### Global` of `## Setup`
- **Problem**: The resolve of 38.1 lets the check say that SNAP is not set up here whenever no hook reported a status and an instruction file states that the project uses SNAP without being set up through its committed files. The check lies in `~/.claude/CLAUDE.md`, which every subagent loads as well, and a subagent receives no output of the `SessionStart` hook of its session, which `## Hooks` of [claude-code-loading.md](claude-code-loading.md) does not test either. Each subagent of a set-up project, such as every step of a pipeline run, then finds the statement of `AGENTS.md` without a status and reports that SNAP is not set up. The earlier condition, that the imported instructions did not load, held in a subagent, since it loads the layers.
- **Suggestion**: Limit the check to the main session, or let it say that SNAP is not set up here only where neither a status was reported nor the layers loaded, and test whether a subagent receives the output of the hook.
- **Doubt**: A subagent may take "at the start of a session" to mean only the main session and stay silent.
- **Resolution**: fixed. The check states that a subagent skips it, and `### Global` states why: a subagent loads `~/.claude/CLAUDE.md` but no output of the hook. Whether it gets the output stays untested, since the check no longer depends on it.

### 39.2 The two statements on a parent instruction file name different files, and the exception names a folder that is no parent

- **Kind**: self-contradiction
- **Location**: Last bullet of the committed part of `### Enabling a project` and the third broken case of `### Status` of `## Setup`
- **Problem**: `### Enabling a project` names only a `CLAUDE.md` of a parent folder as keeping `AGENTS.md` out, while `### Status` names a `CLAUDE.md`, `CLAUDE.local.md` or `.claude/CLAUDE.md` of a parent folder, which matches the note below `## Instructions` of [claude-code-loading.md](claude-code-loading.md). `### Status` excepts "`~/.claude/`", which is no parent folder of a project. The file meant is `~/.claude/CLAUDE.md`, the `.claude/CLAUDE.md` of the parent folder `~`, so a reader cannot tell whether a `~/CLAUDE.md` is excepted as well.
- **Suggestion**: Name the same three files in both bullets, and name the exception as the file `~/.claude/CLAUDE.md`.
- **Resolution**: fixed. Both bullets name the same three files of a parent folder, and the exception names the file `~/.claude/CLAUDE.md`.

## Review 40

- **Found**: 3

### 40.1 The remote origin of a package does not match its URL in packages.json

- **Kind**: correctness
- **Location**: Third bullet of "How they are added" of `### Enabling a project` of `## Setup`
- **Problem**: A project is a package of the suite "when the URL of its remote `origin` is listed in `packages.json` of the checkout". `packages.json` lists URLs such as `https://github.com/simonnickel/snap-core`. The remotes of the packages in the workspace folder are `https://simonnickel@github.com/simonnickel/snap-core.git` for seven of the eight packages, with a user name and the suffix `.git`, and only `snap-template` has `https://github.com/simonnickel/snap-template.git`. A plain comparison matches none of them, so `snap-setup` treats every package as another project: its `AGENTS.md` gets no import of the suite layer, its skills no `snap-suite-*` link, and the workspace status cannot tell which packages are not set up. A clone over SSH, such as `git@github.com:simonnickel/snap-core.git`, differs further.
- **Suggestion**: State that the URLs are compared after normalizing them to host, owner and repository name, leaving out the scheme, a user name and the suffix `.git`, or identify a package another way, such as by the name of the repository.
- **Resolution**: fixed. Checked: the remote of `snap-core` has a user name and `.git`, the one of `snap-template` has `.git`, and `packages.json` has neither. The Task compares host, owner and name of the repository.

### 40.2 The checkout that snap-setup points a project to is not defined where the session reads another one

- **Kind**: correctness
- **Location**: **The project** and **A worktree** of "Where these point" of `### Enabling a project`, the third and fourth bullet of `### Global` and the fifth broken case of `### Status` of `## Setup`
- **Problem**: The links of `.snap/` and of the skills point to "the checkout of `snap/` the session that runs `snap-setup` reads". `snap-setup` lies outside `agents/skills/`, so every project gets it only through `~/.claude/skills/snap-setup`, which links to the checkout `setup.sh` ran from, and its script lies next to it. In a project not set up yet, the session reads no checkout apart from that link. In a project set up with another checkout, such as the worktree of a run's item of a package, the session reads the layers and the skills of that checkout, while `snap-setup` and its script come from the checkout of `setup.sh`. The Task does not say how the script finds the checkout: from its own location, it re-points such a project to the checkout of `setup.sh` when `snap-setup` runs again to fix a missing skill link, as `### Status` advises, without a sign. `snap-pipeline-branch` calls the script of the checkout its own session reads, so for it both readings agree.
- **Suggestion**: State which checkout the script uses, such as the one of the existing links of `.snap/` where they resolve and otherwise the checkout of the script, and that `snap-setup` reports when it changes the checkout of a project.
- **Doubt**: A project set up with another checkout than the one of `setup.sh` arises only in an experiment run, whose item worktree is rarely set up again by hand.
- **Resolution**: fixed. The doubt holds for the frequency, but a silent change of the checkout is the kind of mix the status exists to report. The script keeps the checkout of resolving `.snap/` links, otherwise uses its own, `snap-pipeline-branch` passes its session's checkout, and the script reports a change of the checkout.

### 40.3 snap-setup is said to report every project with a CLAUDE.md, while only one that keeps AGENTS.md out is a problem

- **Kind**: wording
- **Location**: Last bullet of the committed part of `### Enabling a project` of `## Setup`
- **Problem**: The bullet states that a project with a `CLAUDE.md`, `CLAUDE.local.md` or `.claude/CLAUDE.md` loads its `AGENTS.md` only where that file imports `@AGENTS.md`, and that `snap-setup` "reports such a project instead of changing a file". "Such a project" reads as every project with one of these files, including one whose file imports `@AGENTS.md` and loads the layers, while the third broken case of `### Status` reports only a file that keeps `AGENTS.md` from loading.
- **Suggestion**: Name the case, such as "`snap-setup` reports a project where such a file keeps `AGENTS.md` from loading, instead of changing a file".
- **Doubt**: The reason given in the same bullet makes the intended case clear to most readers.
- **Resolution**: fixed. The bullet names the case where such a file keeps `AGENTS.md` from loading.

## Review 41

- **Scope**: The changes of the resolve of review 40 and how they fit the rest of the Task.
- **Found**: nothing

## Review 42

- **Found**: 4

### 42.1 The check tells a set-up project that SNAP is not set up here after the status of the start is gone

- **Kind**: correctness
- **Location**: The check in the second bullet of `### Global`, and the hook of **Local** in `### Enabling a project` of `## Setup`
- **Problem**: The check shows the status "if a hook reported one" and otherwise, where `AGENTS.md` states that the project uses SNAP, says that SNAP is not set up here. The status comes from a `SessionStart` hook, and the hook of the workspace folder, which the status script is built from, has the matcher `startup` in `agents/workspace/settings.json`. Such a hook does not run after `/clear` or a compaction, while `~/.claude/CLAUDE.md` with the check stays loaded. A session of a set-up project that continues after `/clear` then finds no status and the statement of `AGENTS.md`, and tells the user that SNAP is not set up here and that `/snap-setup` sets it up. Neither the Task nor [claude-code-loading.md](claude-code-loading.md) states which sources of `SessionStart` the hook runs for, or what the check does after `/clear`.
- **Suggestion**: Require the hook to run for every source of `SessionStart`, such as `startup`, `resume`, `clear` and `compact`, or limit the check to the first start of a session, and test what a session sees after `/clear`.
- **Doubt**: The matcher is a detail the Plan may choose correctly on its own, and the model may not take the first prompt after `/clear` as the start of a session.
- **Resolution**: fixed. The hook of an enabled project, of `snap/` and of the workspace folder runs for every source of `SessionStart`, so the status is there again after `/clear` and a compaction. The doubt holds that the Plan might choose it correctly, but the check makes the wrong matcher report a false state.

### 42.2 That the workspace folder finds a link of .claude/skills is not tested for a folder that is no repository

- **Kind**: missing context
- **Location**: First bullet of `### Workspace folder` of `## Setup`, the scenario **Workspace folder**, and `## Skills` of [claude-code-loading.md](claude-code-loading.md)
- **Problem**: The workspace folder gets its skills through `.claude/skills` as a link to `snap/agents/skills`, now that `setup.sh` no longer copies them. Every case of `## Skills` ran in a git repository, and the row on a link in a parent folder above the repository shows that the folder a session searches depends on the repository. Whether a session started in a folder that is no repository finds a link of `.claude/skills` in it is not shown, while `## Instructions` records the same question for imports as a case of its own. Without it, a session in the workspace folder has no skill apart from `snap-setup`, and `snap-setup` reports nothing to set up there.
- **Suggestion**: Test a session started in a folder that is no repository with `.claude/skills` as a link, record it in `## Skills` of `claude-code-loading.md`, and refer to it from `### Workspace folder`.
- **Doubt**: The link of `.claude/settings.json` in the workspace folder already works today, so Claude Code likely treats the folder the session starts in as the project for skills as well.
- **Resolution**: fixed. Tested: a session started in a folder that is no repository finds the skills of a `.claude/skills` link in it. Recorded in `## Skills` of `claude-code-loading.md` and referred to from `### Workspace folder`.

### 42.3 An experiment run at a commit before the new setup reads no pipeline

- **Kind**: missing
- **Location**: First and third bullet of `### Experiment runs` of `## Setup`, and the scenario **Experiment run**
- **Problem**: A run starts its session in a worktree of `snap/` at the commit an option names, which "carries the setup as committed files". A commit before this item has no `CLAUDE.md`, no `.claude/skills` and no hook in `snap/`, and its `AGENTS.md` imports `@../snap/agents/AGENTS-shared.md`, which from `.worktrees/<branch>/` points to no file. A run at such a commit, such as a baseline that compares the pipeline before a change with the one after it, gets neither the layers nor the skills, apart from the global `snap-setup`, and runs without a sign of it. The Task does not state whether an option may name such a commit.
- **Suggestion**: State that `experiment.py` rejects a commit whose worktree does not carry the setup, such as one without the committed `CLAUDE.md` of `snap/`, or that runs at commits before this item are not supported.
- **Doubt**: An experiment compares options at recent commits in nearly every case, and the earlier experiments are finished.
- **Resolution**: fixed. `experiment.py` rejects a commit without the committed `CLAUDE.md` of `snap/`, since its run would read neither the layers nor the skills.

### 42.4 The condition of the state Not enabled also holds for snap/

- **Kind**: self-contradiction
- **Location**: Third bullet of `### Status` of `## Setup`
- **Problem**: The status tells its states apart by conditions, and **Not enabled** is "`AGENTS.md` has no import of `.snap/`". The `AGENTS.md` of `snap/` imports its layers from inside the repository and has no import of `.snap/`, so `snap/` meets the condition of **Not enabled** as well as that of **`snap/`**. The states read as exclusive, so a reader cannot tell which one a session of `snap/` gets without knowing the order of the checks.
- **Suggestion**: Limit **Not enabled** to a repository other than `snap/`, or list **`snap/`** first and state that the other states apply only where it does not.
- **Doubt**: The state **`snap/`** names its own condition, so the intended reading is clear to most readers, and the Plan sets the order of the checks.
- **Resolution**: fixed. The state **`snap/`** is listed first, and the states apply in order, the first that matches.

## Review 43

- **Scope**: The changes of the resolve of review 42 and how they fit the rest of the Task.
- **Found**: 2

### 43.1 The ordered states of the status put the workspace folder into Not enabled

- **Kind**: correctness
- **Location**: Third and last bullet of `### Status` of `## Setup`
- **Problem**: The resolve of 42.4 made the states apply in order, the first that matches. One status script serves the workspace folder as well, and the workspace `AGENTS.md` imports its layers from `snap/`, not through `.snap/`, and the workspace folder does not hold `agents/AGENTS-global.md` itself. A session started in the workspace folder therefore matches **Not enabled**, while the last bullet states that the script reports the status of every repository and whether the setup holds there. The order now says that the first match decides, so the workspace folder needs a state of its own in the list.
- **Suggestion**: Add the workspace folder as a state ahead of **Not enabled**, such as "**Workspace folder**: the folder holds `snap/` and its `AGENTS.md` imports the layers from it", with the reports of the last bullet.
- **Doubt**: The last bullet already treats the workspace folder apart, so a reader may take it as outside the list of states.
- **Resolution**: fixed. The states start with **Workspace folder**, ahead of **`snap/`**, and refer to the last bullet for its reports.

### 43.2 The method states that every case ran in a git repository, while a case of the skills ran in a folder that is no repository

- **Kind**: self-contradiction
- **Location**: First bullet of `## Method`, and the row on a folder that is no repository in `## Skills` of [claude-code-loading.md](claude-code-loading.md)
- **Problem**: The resolve of 42.2 adds a case of `.claude/skills` as a link in a folder that is no repository. `## Method` still states that each case ran in a git repository in a system temp folder, so the method does not describe how the new case was set up, which the research has to state so its results can be checked and repeated.
- **Suggestion**: State in `## Method` that a case that names a folder that is no repository ran in a plain folder in a system temp folder, or name the setup in the row.
- **Doubt**: The row itself names the folder, so the deviation is clear from the case.
- **Resolution**: fixed. `## Method` names the plain folder for a case that names a folder that is no repository. It also names the listing of skills as a way of asking, and that `## Plugins` and `## Reading instead of loading` describe their own setup, which the method did not cover either.

## Review 44

- **Found**: 2

### 44.1 An experiment run of an item of snap/ does not state from which checkout it reads the item

- **Kind**: correctness
- **Location**: `### Experiment runs` of `## Setup`, and the scenario **Experiment run**
- **Problem**: Each run starts its session in a worktree of `snap/`, detached at the commit under test, and the skills of the pipeline work on the current project, which is then the run's worktree. Its `docs/todo/` holds the TODO list as of that commit. An item or an idea that exists only uncommitted in the main checkout, as this item does, or that was added after the commit under test, does not exist there. The Task states that the branch and the worktree of the item are created in the repository of the main checkout, and that for an item of `snap/` the branch starts from the commit under test, but not where the run reads its input from, or how the uncommitted folder of the item reaches a branch that starts from an older commit than the main checkout. Today the run starts in the workspace folder, the item's branch starts from the current commit of the checkout, and `snap-pipeline-branch` moves the uncommitted folder of the item from the main worktree.
- **Suggestion**: State that a run reads its input from the main checkout, which `experiment.py` already appends to the system prompt as the checkout the item belongs to, and that `snap-pipeline-branch` moves the uncommitted folder of the item from there, or require that the item is committed at the commit under test and let `experiment.py` reject it otherwise.
- **Doubt**: `experiment.py` already names the checkout the item belongs to, and the input of a run is often an idea or a task description, which the Task stage turns into a new item in the item's worktree.
- **Resolution**: fixed. `### Experiment runs` states that a run reads its input from the main checkout, which `experiment.py` names, and that `snap-pipeline-branch` moves an uncommitted folder of the item from the main worktree, as today.

### 44.2 The status may misreport the approval in a worktree, since the key it reads for a worktree is not stated

- **Kind**: missing context
- **Location**: The bullet on the approval of `### Status` of `## Setup`, and `## Instructions` and `## Worktrees` of [claude-code-loading.md](claude-code-loading.md)
- **Problem**: The status reads `hasClaudeMdExternalIncludesApproved` "of the repository" in `~/.claude.json`, and reports a missing key as a trusted folder whose file no longer has the expected format. The status finds the project from the folder the session starts in, so a session in a worktree reports the worktree. `~/.claude.json` stores these keys per path, and the research records that the approval holds for every worktree of the repository, but not under which path it is stored, or whether a session in a worktree adds an entry of its own for the worktree's path, with or without the keys. If the script looks up the path of the worktree, every worktree of an enabled project can show a declined approval, an unanswered dialog or the report of a changed format, while its imports load. The claim that a missing key means a changed format is also not recorded in `## Instructions`, which records only that both keys exist with `false` once the folder is trusted.
- **Suggestion**: Test under which path `~/.claude.json` holds the approval for a session in a worktree, below and outside the main worktree, record it in `## Worktrees` of `claude-code-loading.md`, and state in `### Status` that the script reads the entry of the main worktree.
- **Doubt**: "Of the repository" may already mean the path of the main worktree, and the Plan could test the lookup when it writes the script.
- **Resolution**: fixed. Tested: a headless session in a worktree below and outside the main worktree adds no entry to `~/.claude.json`, and the approval is stored in the entry of the main worktree. Recorded in `## Worktrees` of `claude-code-loading.md`. `### Status` reads the entry of the main worktree, and words the missing keys as a deviation from the format the research found.

## Review 45

- **Scope**: The changes of the resolve of review 44 and how they fit the rest of the Task.
- **Found**: 1

### 45.1 An item of snap/ committed after the commit under test is missing from the branch of its run

- **Kind**: correctness
- **Location**: Seventh and eighth bullet of `### Experiment runs` of `## Setup`
- **Repeats**: 44.1
- **Problem**: The resolve of 44.1 covers an item whose folder is uncommitted in the main checkout, which `snap-pipeline-branch` moves into the item's worktree. For an item of `snap/`, the branch of the item starts from the commit under test. An item whose folder is committed in the main checkout after that commit, such as when a baseline option names the commit before a change to the pipeline, is neither on the branch nor an uncommitted change that `snap-pipeline-branch` moves, so the stages in the item's worktree find no task. 44.1 named this case as well, and the resolution leaves it open.
- **Suggestion**: Let `experiment.py` reject an item of `snap/` whose folder is committed in the main checkout but missing at the commit under test, or let `snap-pipeline-branch` copy the folder of the item as it is in the main checkout, committed or not.
- **Doubt**: The input of an experiment is often an idea or a task description, which the Task stage makes into a new item on the branch, and an item of a package is not affected, since its branch starts from the package's own commit.
- **Resolution**: fixed. `experiment.py` rejects an item of `snap/` whose folder is committed in the main checkout but missing at the commit under test. Copying the folder in `snap-pipeline-branch` would change a skill outside this case for a rare one. 44.1 missed the case because its resolution covered only the uncommitted folder.

## Review 46

- **Found**: 3

### 46.1 The sentence on subagents splits the check, so "Otherwise" no longer refers to a missing status

- **Kind**: correctness
- **Location**: The quoted check in the second bullet of `### Global` of `## Setup`
- **Problem**: The check reads "show the SNAP status if a hook reported one. A subagent skips this check. Otherwise, if an instruction file states that the project uses SNAP and none states that it is set up through its committed files, say that SNAP is not set up here". The resolve of 39.1 put the sentence on subagents between the two branches, so "Otherwise" now follows it and reads as "if the session is no subagent". The check is text the model interprets, and with that reading a main session of an enabled project, whose hook reported a status, also takes the second branch: its `AGENTS.md` states that the project uses SNAP and that `snap-setup` sets it up, not that it is set up through its committed files, so the session shows the status and then says that SNAP is not set up here.
- **Suggestion**: Put the exception first and name the condition of the second branch, such as "A subagent skips this check. At the start of a session, show the SNAP status if a hook reported one. If no hook reported one and an instruction file states …".
- **Resolution**: fixed. The exception for subagents comes first, and both later branches name their condition, "If no hook reported one", instead of "Otherwise".

### 46.2 The claim that only Claude Code resolves the imports of AGENTS.md is not backed by a test

- **Kind**: missing context
- **Location**: **Generic agent support** in `docs/todo/ideas.md`
- **Problem**: The idea states that "only Claude Code resolves the `@` imports", while the same entry and `### How does the setup stay open to other agents?` state that no agent other than Claude Code was tested. Some agents resolve `@` imports in their own instruction files, such as Gemini CLI in `GEMINI.md`, so the claim may not hold for every agent that reads `AGENTS.md`, and the item that picks up the idea would start from it as a fact.
- **Suggestion**: Word it as untested, such as "Claude Code resolves the `@` imports. Whether another agent resolves them or reads the files of `.snap/` from the committed sentence is untested."
- **Doubt**: Codex, the agent the idea names, does not resolve `@` imports in `AGENTS.md` as far as known, so the claim holds for the case that matters on this machine.
- **Resolution**: fixed. The idea states that Claude Code resolves the imports, and that whether another agent resolves them or reads `.snap/` is untested.

### 46.3 The research records a frontmatter option for skills that the Task neither uses nor rules out for snap-setup

- **Kind**: missing
- **Location**: The note below `## Skills` of [claude-code-loading.md](claude-code-loading.md), the third bullet of `### Global` and the reason of `### How does an enabled project get the skills?` of `1-task.md`
- **Problem**: The research records that a skill with `disable-model-invocation: true` runs only when the user types its name, and that the Skill tool refuses it. The Task does not refer to it. The reason of `### How does an enabled project get the skills?` states that "a session never changes the files of a project without the user running a step", and the check tells the user to run `/snap-setup`, but nothing keeps the model from invoking `snap-setup` itself, such as after the status reports a missing skill link. A reader cannot tell whether the note is a leftover of an earlier design or a requirement for `snap-setup`.
- **Suggestion**: State in `### Global` whether `snap-setup` sets `disable-model-invocation: true`, which the note shows is possible since no other skill invokes it and `snap-pipeline-branch` and `setup.sh` call its script, or drop the note from the research.
- **Doubt**: A session runs a skill only for a matching request, and running `snap-setup` on a request of the user is a step of the user as well.
- **Resolution**: fixed. `snap-setup` sets `disable-model-invocation: true`, so only the user runs it, which the reason of `### How does an enabled project get the skills?` relies on. No skill invokes it, since `snap-pipeline-branch` and `setup.sh` call its script.

## Review 47

- **Scope**: The changes of the resolve of review 46 and how they fit the rest of the Task.
- **Found**: nothing
