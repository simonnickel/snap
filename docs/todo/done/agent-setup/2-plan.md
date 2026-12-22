# Plan: Agent Setup per Project

## Approach

- The design of `## Setup` of [1-task.md](1-task.md) is taken over as it is. This plan settles the files it lives in, which script holds which rule and the details the Task leaves open.
- Every file of the setup that is not a skill lives in `agents/setup/`:
  - `check.md`, the check that `~/.claude/CLAUDE.md` links to.
  - `status.sh`, the status script, moved from `agents/workspace/status.sh`.
  - `workspace-settings.json`, the settings of the workspace folder, moved from `agents/workspace/settings.json`.
  - `snap-setup/`, the skill, with its script `snap-setup/scripts/setup-project.sh`.
- `setup.sh` stays at `agents/setup.sh`, where `README.md` and the user find it.
- The rules of a set-up project live in one place, the script of `snap-setup`. It sets up a project and, with `--check`, reports what differs from the set-up state without changing anything, as `setup.sh --check` does for the machine. `status.sh` uses `--check` for every state other than the workspace folder, and `setup.sh --check` uses it for every package. So the status, `snap-setup` and `setup.sh` agree on what a broken project is.
- `status.sh` adds what only a session start needs: the state of the workspace folder, the fetch of the checkout, whether it is behind its remote and the approval of the import.
- The behavior of Claude Code this relies on is the one tested in [claude-code-loading.md](claude-code-loading.md), and the one its documentation states in [claude-code-docs.md](claude-code-docs.md): which skill wins among skills of the same name, what `--add-dir` loads and what a `SessionStart` hook receives.
- The Execution stage starts no Claude Code session to test the setup. A session writes to `~/.claude.json`, and the setup only exists on the machine once `setup.sh` runs from the main checkout. The scripts are tested in temp folders with `HOME` pointing to a temp folder, and the behavior of sessions is checked by the user at the handover.

## Steps

1. **Check**: add `agents/setup/check.md` with the check that `### Global` of [1-task.md](1-task.md) quotes, and nothing else.

2. **Script of `snap-setup`**: add `agents/setup/snap-setup/scripts/setup-project.sh`. It works on the repository of a folder, the current folder by default, and finds its own checkout from its resolved location, so a call through `~/.claude/skills/snap-setup` finds the checkout the link points to.
   - **Options**: `--checkout <path>` names the checkout of `snap/` to point to, given as any folder inside it. `--check` reports without changing anything. `--keep-approval` skips the reset of a declined approval.
   - **Outside a repository**: reports that SNAP needs a git repository and changes nothing.
   - **`snap/`**: a repository that tracks `agents/AGENTS-global.md` itself. It reports that `snap/` is set up through its committed files, resets a declined approval and changes nothing else. `--check` reports the same without the reset.
   - **Checkout**: `--checkout` where given, otherwise the checkout of the existing links of `.snap/` where they resolve, otherwise its own. It reports when the checkout of the project changes.
   - **Package of the suite**: the URL of `origin` matches a URL of `packages.json` of the checkout, compared by host, owner and name, without the scheme, a user name or the suffix `.git`.
   - **Main worktree**:
     - Adds the committed lines of `### Enabling a project` at the top of `AGENTS.md` where it imports nothing from `.snap/`, and creates the file where there is none. The import of the suite layer is part of the lines only in a package of the suite.
     - Creates `.snap/` with a link for each layer that applies, into `agents/` of the checkout, and replaces a link to another checkout.
     - Creates a link in `.claude/skills/` for each skill of the checkout that applies, as `### Enabling a project` describes, and removes every `.claude/skills/snap-*` link to a skill that does not exist or does not apply. It never removes a folder that is no link, and reports one that has the name of a skill of the checkout.
     - Adds `/.snap/`, `/.claude/skills/snap-*` and `/.claude/settings.local.json` to `info/exclude` of the common git folder, where missing.
     - Adds the status hook to `.claude/settings.local.json`, keeping every other setting, as decided in `### When is the hook of a project already there?`. The hook runs for every source of `SessionStart`. Its command runs `agents/setup/status.sh --hook` of the checkout by its absolute path, and where that file does not exist, it prints a status that names the expected path and that `setup.sh` and `snap-setup` set up the new place. A file that is no valid JSON is reported and left unchanged.
   - **Worktree**: creates `.snap/` and the links of the skills, as for the main worktree, and no hook. Where its `AGENTS.md` imports nothing from `.snap/`, it adds the lines there, so the change is committed on the branch of the worktree. Where the main worktree has no `.snap/` or no hook, it sets up the local files of the main worktree first, with the same checkout, and adds no lines to its `AGENTS.md`.
   - **Approval**: unless `--keep-approval` is given, it resets a declined approval in the entry of the main worktree in `~/.claude.json`, where `hasClaudeMdExternalIncludesWarningShown` is `true` and `hasClaudeMdExternalIncludesApproved` is `false`, to both `false`. It writes nothing else to the file and nothing where the entry or the keys are missing.
   - **Report**: what it changed, that the user commits the change to `AGENTS.md`, and, after a change, that the next session asks to allow the external imports and that the answer is "Yes, allow external imports".
   - **`--check`**: reports the state of the folder, in the order of `### Status` of [1-task.md](1-task.md) after the workspace folder: **`snap/`**, **Not enabled**, **Not set up here** or **Enabled**. For **Enabled**, it reports the checkout and each broken case `### Status` lists, and in a main worktree also a missing hook. A `CLAUDE.md`, `CLAUDE.local.md` or `.claude/CLAUDE.md` of a parent folder counts, except `~/.claude/CLAUDE.md`, which is the `.claude/CLAUDE.md` of the home folder. It reports an instruction file that keeps `AGENTS.md` out in every state, also when not checking.

3. **Skill `snap-setup`**: add `agents/setup/snap-setup/SKILL.md`, following `docs/suite/skills.md`, with `disable-model-invocation: true`. It runs the script in the current folder and presents its report, including the commit of `AGENTS.md` and the answer to the approval dialog.

4. **Status**: move `agents/workspace/status.sh` to `agents/setup/status.sh` and extend it.
   - It takes the folder the session starts in from `cwd` of the hook input, and without an input from its working folder.
   - **Workspace folder**: the folder holds `snap/` with `agents/AGENTS-global.md`. It reports the status of every repository as today, and the result of `setup.sh --check` of that `snap/`, which includes each package that is not set up or whose local files are broken.
   - **Every other state**: the result of `setup-project.sh --check` of the checkout the script lies in, for the folder. For **`snap/`** and **Enabled**, it adds the path of the checkout and whether it is behind its remote, after a fetch with the timeout of today, without a pull.
   - **Enabled**: it adds the state of the approval from `~/.claude.json`, as `### Status` of [1-task.md](1-task.md) describes: approved, declined, not answered yet, or keys missing from a trusted folder, named as a change of the format of the file.
   - With `--hook`, it prints the report as `systemMessage` and `additionalContext`, as today.

5. **Settings of the workspace folder**: move `agents/workspace/settings.json` to `agents/setup/workspace-settings.json`, with the hook running `snap/agents/setup/status.sh --hook` for every source of `SessionStart`. `agents/workspace/` is removed.

6. **`setup.sh`**: rewrite it for the final state of `### Global` and `### Workspace folder` of [1-task.md](1-task.md), from the checkout it runs from:
   - `~/.claude/CLAUDE.md` as a link to `agents/setup/check.md`, reporting a regular file instead of replacing it.
   - `~/.claude/skills/snap-setup` as a link to `agents/setup/snap-setup`.
   - The `AGENTS.md` of the workspace folder, importing the global and the suite layer from `snap/`.
   - `.claude/skills` of the workspace folder as a link to `agents/skills`.
   - `.claude/settings.json` of the workspace folder as a link to `agents/setup/workspace-settings.json`, reporting a regular file instead of replacing it.
   - Every repository in the workspace folder that is a package of the suite, set up with `setup-project.sh`, passing the checkout `setup.sh` runs from with `--checkout`, as decided in `### Which repositories does setup.sh set up?` and `### Which checkout does setup.sh pass for a package?`.
   - It replaces what a file it owns holds, also a folder where it creates a link, since a link created inside an existing folder would leave the folder in place.
   - It copies no skills. `--check` changes nothing and reports each difference, including the result of `setup-project.sh --check` for every package.

7. **Committed setup of `snap/`**, as `### snap/ itself` of [1-task.md](1-task.md) describes:
   - `AGENTS.md` states that the repository uses SNAP and is set up through its committed files, imports `@agents/AGENTS-global.md` and `@agents/AGENTS-shared.md` in place of `@../snap/agents/AGENTS-shared.md`, and keeps `## Repository`.
   - `CLAUDE.md` imports `@AGENTS.md` and states that the repository uses SNAP, set up through its committed files, and that a session started in a subfolder needs the approval of the imports.
   - `.claude/skills` as the relative link `../agents/skills`.
   - `.claude/settings.json` with the status hook, `"$CLAUDE_PROJECT_DIR"/agents/setup/status.sh --hook`, for every source of `SessionStart`.

8. **Package template**: `package-template/AGENTS.md` holds the committed lines with the import of the suite layer, in place of `@../snap/agents/AGENTS-shared.md`.

9. **`snap-pipeline-branch`**: after creating the worktree in a project other than `snap/` whose `AGENTS.md` in the new worktree imports from `.snap/`, it sets up the worktree with `setup-project.sh --keep-approval`, passing the checkout its own skill folder resolves to, as decided in `### Which checkout does snap-pipeline-branch pass?`. A worktree of `snap/`, of a project that is not enabled and of a start branch without the committed lines gets nothing, so the item's change never holds the lines.

10. **Experiment runs**: change `experiment.py` of `snap-pipeline-experiment`, as `### Experiment runs` of [1-task.md](1-task.md) describes, with the repositories and the record decided in `### Which commit does a run read, and what does its record hold?`:
    - An option can name a `commit` of `snap/`, resolved to its full hash. Without one, a run reads the current commit of the checkout of `snap/` the script lies in.
    - Before the runs start, it rejects a commit without a committed `CLAUDE.md`, and for an item of `snap/`, an input that names an item whose folder is committed in the main checkout but missing at the commit.
    - Each run gets a worktree of its own, detached at the commit, under `.worktrees/` of the main checkout of `snap/`, as decided in `### Does a run get a worktree of its own?`. The session starts there, with `--add-dir` to the main checkout of the item's repository.
    - The appended system prompt names the main checkout of the item's repository by its absolute path, and the commit the item's branch starts from: the commit under test for an item of `snap/`, the current commit of the item's repository otherwise.
    - The record holds `pipeline`, the commit the run read, next to `commit`, the commit the item's branch starts from. `compare` shows `pipeline` in **Ran with** where it differs from `commit`.
    - The docstring describes the new runs and no longer the applying and restoring of a change.
    - `SKILL.md` of `snap-pipeline-experiment`: a change to the pipeline is committed and named in an option, and the steps that set up and restore it are removed.

11. **Documentation**, describing the new setup only:
    - `docs/suite/agent-setup.md`, rewritten as `## Requirements` of [1-task.md](1-task.md) lists, with the behavior of Claude Code the setup relies on, from [claude-code-loading.md](claude-code-loading.md) and [claude-code-docs.md](claude-code-docs.md), without a link into the folder of the item.
    - `## Global` and `## SNAP suite` of `docs/documentation.md`: the layers load in every enabled project, the global part of the machine is the check and `snap-setup`, and `snap/agents/setup/` is listed.
    - `## Setup` of `docs/suite/skills.md`: a change to a skill needs no re-run. A skill that is added or removed is reported by the status and brought in step by running `snap-setup` in each enabled project. Where the folder is described, it names `snap-setup` as the skill outside `snap/agents/skills/`.
    - `### Usage` of `README.md`, `### AGENTS.md` of `docs/suite/package-template.md`, and the `setup` and `template` parts of `snap-suite-check`.
    - A link or a section name of `agent-setup.md` that another file refers to, such as in `docs/todo/claude-permissions/todo.md`, still matches.

12. **After the merge**: `4-handover.md` lists the steps for the user, in this order, as decided in `### Who changes the machine and the packages?`:
    1. Remove the copied `snap-*` skills from the skill folders of Claude Code, Claude in Xcode, Codex CLI and Codex in Xcode, with the command it gives.
    2. Run `snap/agents/setup.sh` from the main checkout.
    3. In each package, remove `@../snap/agents/AGENTS-shared.md` from `AGENTS.md` and commit the lines `setup.sh` added.
    4. The checks of `## Verification` that need a session.

## Verification

Each case runs in a temp folder made with `mktemp -d`, with `HOME` pointing to a folder in it, removed afterwards. The temp folder holds a workspace folder with a clone of the item's branch as `snap/`, packages with an `origin` in the forms of the machine (`https://<user>@github.com/<owner>/<name>.git`, without user and suffix, and an SSH URL), a repository that is no package, a `~/.claude.json` with entries in each state of the approval and old copies of skills in the skill folders.

- **`setup.sh`** (scenario **Workspace folder**, requirements on `setup.sh`):
  - Creates the links of `~/.claude/CLAUDE.md` and `~/.claude/skills/snap-setup`, the workspace `AGENTS.md`, `.claude/skills` and `.claude/settings.json`, and sets up each package, but not the repository that is no package.
  - Replaces the old link of `~/.claude/CLAUDE.md` and an old workspace `AGENTS.md`, reports a regular `~/.claude/CLAUDE.md` and a regular `.claude/settings.json`, and leaves the old copied skills untouched.
  - A second run changes nothing, and `--check` then reports no difference. After a skill folder is added to the checkout, `--check` reports the package that lacks its link.
- **`setup-project.sh`** (scenarios **Enabling a project**, **Not set up here**, **Package of the suite**, **Skills of a project**, **Worktree of another project**, **New clone**):
  - In a project with its own `AGENTS.md` and a skill of its own in `.claude/skills/`: adds the lines on top, without the suite layer, creates `.snap/`, the links of every skill except `snap-suite-*`, the hook and the entries of `info/exclude`. `git status` lists only `AGENTS.md`, also in a worktree. The own skill stays tracked.
  - In a project without `AGENTS.md`, it creates the file. In a package, the lines include the suite layer and the links include `snap-suite-*`, for each form of `origin`.
  - A second run changes nothing. A run with `--checkout` of another checkout replaces the links and the hook and reports the change.
  - In a worktree made with `git worktree add`, of a project whose main worktree is not set up: sets up the local files of both, with the hook only in the main worktree. In a project that is not enabled, the lines are added to the `AGENTS.md` of the worktree only.
  - A `.claude/settings.local.json` with other settings keeps them. One that is no valid JSON is reported and unchanged.
  - Outside a repository and in `snap/`, it changes nothing in the folder, and in `snap/` reports the committed setup.
  - It resets a declined entry of `~/.claude.json`, leaves an approved one, one not answered yet and every other key unchanged, and resets nothing with `--keep-approval`.
  - The project's own `CLAUDE.md` without `@AGENTS.md`, and a `CLAUDE.md` of a parent folder, are reported. `$HOME/.claude/CLAUDE.md` is not.
  - Called through the link `~/.claude/skills/snap-setup`, it uses the checkout the link points to.
- **`status.sh`** (scenarios **Status of an enabled project**, **Workspace status**, **Not set up here**, **Change to the pipeline**):
  - With a hook input whose `cwd` is each of: the workspace folder, `snap/`, a project that is not enabled, a fresh clone with the lines but without `.snap/`, an enabled project, its subfolder and a worktree without local files, it reports the state of `### Status` of [1-task.md](1-task.md) for each.
  - For an enabled project, it reports each broken case of `### Status` when made: a dangling link, links into two checkouts, a parent `CLAUDE.md`, a `.snap/` into another checkout than the workspace `AGENTS.md`, a missing link of a new skill and a link of a removed one. Running `setup-project.sh` again clears the last two.
  - It reports each state of the approval of the main worktree's entry, also for a session in the worktree.
  - It reports the checkout as behind after a commit is added to its remote, and leaves the checkout at its commit. With an unreachable remote, it ends within the timeout and reports the failed fetch.
  - The command of the hook, run after the checkout is moved, prints the report that names the expected path.
  - The output with `--hook` is valid JSON with both fields.
- **`experiment.py`** (scenario **Experiment run**, requirement on experiment runs), with a stub `claude` on the `PATH`, as in the verification of [pipeline-evals](../pipeline-evals/2-plan.md), that records its arguments and working folder:
  - Two options, one naming an earlier commit that has the committed setup and one without a commit: each run starts in a worktree of its own, detached at the commit of its option, under `.worktrees/` of the main checkout, with `--add-dir` to the main checkout. The records hold `pipeline` and `commit`.
  - A commit without `CLAUDE.md` and an item folder missing at the commit are rejected before any run starts.
  - The branch, the `HEAD` and `git status` of the main checkout are the same before and after the runs.
- **Documentation**: no file outside `docs/todo/` still describes the old setup, checked by searching for `agents/workspace/`, `@../snap/agents/AGENTS-shared.md`, the copying of skills and the re-run of `setup.sh` after a change to a skill. A review against the Task covers the rest.
- **Left to the user at the handover**, after the steps of step 12, since they need a session of Claude Code with the setup of the machine:
  - A session in a project without SNAP outside the workspace folder says that SNAP is not enabled and lists only `snap-setup` of the skills of SNAP (**Project without SNAP**).
  - `/snap-setup` in that project, then a new session: the dialog "Allow external CLAUDE.md file imports?" appears, and after "Yes, allow external imports" the layers, the skills and the status load (**Enabling a project**, **Project with SNAP**).
  - A session in the workspace folder, in a package, in `snap/` and in a worktree of `snap/` shows its status and loads its layers, and a session in `docs/` of `snap/` asks once for the approval (**Workspace folder**, **Package of the suite**, **Worktree of `snap/`**).
  - A change to a skill in a worktree of `snap/`, uncommitted, is the one a new session in that worktree reads (**Test run in a worktree**).
  - `snap-pipeline-branch` in an enabled package with a declined approval creates a worktree with `.snap/` and the links of the skills into the checkout of the session, leaves the declined answer in `~/.claude.json`, and a new session in the worktree shows the status as enabled. In `snap/`, in a project that is not enabled and in an enabled project whose lines are not committed yet, the worktree it creates has no local files and no change to `AGENTS.md` (**Worktree of another project**).
  - None of the skill folders of Claude Code, Claude in Xcode, Codex CLI and Codex in Xcode holds a `snap-*` skill other than the link `~/.claude/skills/snap-setup`, and `/snap-pipeline` in an enabled project runs the skill its link points to.
  - The status shows again after `/clear`, and a subagent does not report the check.
  - Typing `/snap-setup` runs it, while the model cannot invoke it.
  - A real experiment run with an option that names a commit reads the skills of its worktree: the transcript shows that every skill the run invoked, through `/snap-pipeline` or the Skill tool, was read from the run's worktree, not one of the main checkout under a prefixed name.

## Out of scope

- **Generic agent support** of `ideas.md`, as `### How does the setup stay open to other agents?` of [1-task.md](1-task.md) decides.
- The options of [action-modes-settings](../../action-modes-settings/) and [claude-permissions](../../claude-permissions/). This item changes what they can build on, which they already state.
- A status for a session in a subfolder of `snap/`, as `### Does a session in a subfolder of snap/ show a status?` of [1-task.md](1-task.md) decides.
- Adding missing lines to an `AGENTS.md` that already imports from `.snap/`, such as the import of the suite layer when a project becomes a package. It is rare, and the user adds the line.

## Decisions

### Where do the files of the setup live?

- **Options**:
  - In `agents/setup/`, with `status.sh` and the settings of the workspace folder moved there from `agents/workspace/`.
  - The check and `snap-setup` in `agents/setup/`, while `status.sh` and the settings stay in `agents/workspace/`.
- **Choice**: Everything in `agents/setup/`.
- **Reason**: The status script now serves every enabled project, so `workspace/` no longer names its role, and one folder holds every file that the machine and the projects link to. `setup.sh` stays where the user runs it.

### Where do the rules of a set-up project live?

- **Options**:
  - In the script of `snap-setup`, with a `--check` that `status.sh` and `setup.sh --check` use.
  - In `status.sh`, with the script of `snap-setup` only making changes.
- **Choice**: In the script of `snap-setup`, with `--check`.
- **Reason**: The script already knows which links, lines and hook a set-up project has. A second copy of these rules in `status.sh` would have to change with every change to the setup, and the two could disagree on what is broken. `setup.sh --check` follows the same pattern for the machine.

### Which runs of the script reset a declined approval?

- **Options**:
  - Every run, also by `snap-pipeline-branch`.
  - Only a run by `snap-setup` or `setup.sh`, with `--keep-approval` for `snap-pipeline-branch`.
- **Choice**: Only `snap-setup` and `setup.sh`.
- **Reason**: The reset is justified by the user running the step, as **A declined approval** of [1-task.md](1-task.md) states. `snap-pipeline-branch` runs as a step of the pipeline, often autonomously, so a reset there would bring back a dialog the user declined, without the user asking.

### Which checkout does snap-pipeline-branch pass?

- **Options**:
  - The checkout its own skill folder resolves to.
  - The checkout the status of the session names.
- **Choice**: The checkout its own skill folder resolves to.
- **Reason**: The session reads its skills from that checkout in every case: through the links of an enabled project, the link of the workspace folder, the committed link of a worktree of `snap/` and the worktree of an experiment run. The status is missing where no hook runs, such as in a subfolder of `snap/`.

### Which repositories does setup.sh set up?

- **Options**:
  - Every repository of the workspace folder other than `snap/`.
  - Every repository whose `origin` matches `packages.json`.
- **Choice**: The repositories that match `packages.json`.
- **Reason**: `### Workspace folder` of [1-task.md](1-task.md) asks to set up every package, and enabling commits lines in `AGENTS.md`. Another repository in the workspace folder has not asked for SNAP, and `snap-setup` enables it where the user wants.

### Which checkout does setup.sh pass for a package?

- **Options**:
  - The checkout `setup.sh` runs from, passed with `--checkout`.
  - The checkout the package already points to, with the checkout of `setup.sh` only for a package that is not set up.
- **Choice**: The checkout `setup.sh` runs from.
- **Reason**: The workspace `AGENTS.md` imports the layers from the checkout `setup.sh` runs from, and a package set up with another checkout reads both, which the status reports as broken, as `### Workspace folder` of [1-task.md](1-task.md) describes. `setup.sh` sets up the workspace as a whole, so it brings every package in step with it. A single package that is meant to read another checkout is set up with `snap-setup` after `setup.sh`, and the script reports every package whose checkout it changes.

### When is the hook of a project already there?

- **Options**:
  - When `.claude/settings.local.json` holds a hook of SNAP, whatever checkout it runs.
  - When it holds the hook of the current checkout, with a hook of SNAP of another checkout replaced.
- **Choice**: The hook of the current checkout.
- **Reason**: A hook of another checkout keeps running the status of a checkout that the project no longer reads, or that no longer exists, so `snap-setup` with another checkout would otherwise leave the old hook in place.

### Who changes the machine and the packages?

- **Options**:
  - The Execution stage removes the copied skills, runs `setup.sh` and changes the `AGENTS.md` of the packages.
  - The user, after the merge, with the steps the handover lists.
- **Choice**: The user, after the merge.
- **Reason**: `setup.sh` sets up the machine from the checkout it runs from, which is the main checkout only after the merge. Removing the copied skills before takes them from every running session, including the run of this item. The packages are repositories of their own, which `AGENTS-shared.md` asks to commit in separately. Until the copies are removed, they also win over the links of a project, since a skill of `~/.claude/skills/` wins over a project skill of the same name, as `## Skills of the same name` of [claude-code-docs.md](claude-code-docs.md) states, so the removal comes first.

### Which commit does a run read, and what does its record hold?

- **Options**:
  - The commit of an option, or the current commit of the checkout of `snap/` the script lies in, recorded as `pipeline` next to `commit`.
  - The same, with `commit` changed to mean the commit the run read.
- **Choice**: `pipeline` next to `commit`.
- **Reason**: For an item of a package, the item's branch starts from a commit of the package, while the run reads a commit of `snap/`, so the record needs both. `compare` already checks the start commit of `metrics.md` against `commit`. For an item of `snap/`, the script lies in the checkout it is started from, so the default matches **Experiment runs** of [1-task.md](1-task.md).

### Does a run get a worktree of its own?

- **Options**:
  - One worktree per run, kept until the branches and worktrees of the runs are cleaned up.
  - One worktree per commit, shared by the runs at that commit.
  - One worktree per run, removed when the run ends.
- **Choice**: One per run, kept.
- **Reason**: A run that writes into its worktree by mistake does not change the next run. For an item of a package, the local files of the item's worktree point to the run's worktree, so removing it would break the item's worktree before the user judges it. The cleanup follows the commit of the experiment's folder, as the docstring describes for the other worktrees of the runs.

### How does the session of a run reach the main checkout?

- **Options**:
  - With `--add-dir`, as `### Experiment runs` of [1-task.md](1-task.md) states.
  - With `permissions.additionalDirectories` passed with `--settings`.
- **Choice**: `--add-dir`.
- **Reason**: `--add-dir` is what the Task names, and what [claude-code-loading.md](claude-code-loading.md) tested for the instruction files. It also loads the skills of the main checkout, but under a prefixed name where the run's worktree has a skill of the same name, so the `/snap-pipeline` of the prompt runs the skill of the commit under test, as `## Skills of the same name` of [claude-code-docs.md](claude-code-docs.md) states. Which of the two the model picks when it invokes a skill through the Skill tool is not documented, so a run could read a skill of the main checkout under its prefixed name. The check of the transcript at the handover covers it. Whether `additionalDirectories` from `--settings` grants access without loading the skills is not documented or tested either, so it is no safer choice.

### Where does snap-setup add the lines when it runs in a worktree?

- **Overrides**: that the script adds only `.snap/` and the links of the skills in a worktree, **How they are added** of `### Enabling a project` in [1-task.md](1-task.md).
- **Options**:
  - In the `AGENTS.md` of the worktree, with only the local files of the main worktree set up.
  - In the `AGENTS.md` of the main worktree.
  - Nowhere, with a report that a project is enabled from its main worktree.
- **Choice**: In the `AGENTS.md` of the worktree.
- **Reason**: `snap-setup` enables the project it runs in, as `### Global` of [1-task.md](1-task.md) states. Lines in the main worktree leave the worktree the user works in not enabled and put an uncommitted change into a working tree the user is not working in. The Task limits a worktree to its local files because the lines are already committed there in every case it describes, and the hook stays in the main worktree either way.
