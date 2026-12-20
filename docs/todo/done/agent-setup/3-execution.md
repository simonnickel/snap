# Execution: Agent Setup per Project

## Verification

Every check ran as `## Verification` of [2-plan.md](2-plan.md) describes: in a folder made with `mktemp -d`, with `HOME` pointing to a folder in it, removed afterwards. The folder held a workspace folder with a clone of the change as `snap/`, whose `origin` was a bare repository in the same folder, the packages `snap-core` (`https://simonnickel@github.com/simonnickel/snap-core.git`), `snap-style` (`https://github.com/simonnickel/snap-style`) and `snap-navigation` (`git@github.com:simonnickel/snap-navigation.git`), the repository `other` that is no package, and old copies of `snap-pipeline` in `~/.claude/skills/` and `~/.codex/skills/`. `GIT_ALLOW_PROTOCOL=file` kept every fetch from reaching the network, so the fetches of the packages failed as expected.

### `setup.sh`

- Passed: the first run created the links of `~/.claude/CLAUDE.md` and `~/.claude/skills/snap-setup`, the workspace `AGENTS.md`, `.claude/skills` and `.claude/settings.json`, and set up the three packages, but not `other`.
- Passed: it replaced a dangling link of `~/.claude/CLAUDE.md` and an old workspace `AGENTS.md`, and reported a regular `~/.claude/CLAUDE.md` and a regular `.claude/settings.json` instead of replacing them. The old copies of `snap-pipeline` stayed untouched.
- Passed: a second run changed nothing, and `--check` then reported no difference. After a skill folder was added to the checkout, `--check` reported each package that lacked its link.

### `setup-project.sh`

- Passed: in a project with a skill of its own in `.claude/skills/` and a `.claude/settings.local.json` with a permission, it created `AGENTS.md` with the lines without the suite layer, `.snap/`, the links of every skill except `snap-suite-check`, the hook and the entries of `info/exclude`. `git status` listed only `AGENTS.md`, also in a worktree, the own skill stayed tracked and the permission stayed in the settings.
- Passed: in a package with an existing `AGENTS.md`, it added the lines on top with the suite layer and linked `snap-suite-check`, for each of the three forms of `origin`.
- Passed: a second run changed nothing. A run with `--checkout` of a second clone of `snap/` replaced the links and the hook, left one status hook in the settings and reported the change of the checkout.
- Passed: in a worktree made with `git worktree add` of a package whose main worktree was not set up, it set up the local files of both, with the hook only in the main worktree. In a worktree of `other`, which is not enabled, it added the lines to the `AGENTS.md` of the worktree only.
- Passed: a `.claude/settings.local.json` that is no valid JSON was reported and left unchanged.
- Passed: outside a repository it reported that SNAP needs one. In `snap/`, it reported the committed setup and `git status` stayed the same.
- Passed: it reset a declined entry of `~/.claude.json` to both keys `false`, left an approved entry, an entry not answered yet with both keys `false`, a trusted entry without the keys and every other key unchanged, with the file identical byte for byte for the entry not answered yet, kept a 20-digit number as it was, and reset nothing with `--keep-approval`.
- Passed: the project's own `CLAUDE.md` without `@AGENTS.md`, and a `CLAUDE.md` of a parent folder, were reported. A project below `HOME` with the link `~/.claude/CLAUDE.md` reported nothing.
- Passed: called through `~/.claude/skills/snap-setup/scripts/setup-project.sh`, it used the checkout the link points to.
- Passed: the call of `snap-pipeline-branch` with `--keep-approval` and the checkout of another clone set up a new worktree of an enabled package without a change to `git status`, left a declined answer in `~/.claude.json` and reported it as a problem instead of the approval dialog. Without `--keep-approval`, the same run reset the answer and named the dialog.

### `status.sh`

- Passed: with a hook input whose `cwd` is the workspace folder, `snap/`, `docs/` of `snap/`, a worktree of `snap/`, `other`, a clone of a package with the lines but without `.snap/`, an enabled package, its subfolder and a worktree without local files, it reported the state of `### Status` of [1-task.md](1-task.md) for each.
- Passed: for an enabled package, it reported a dangling link of a skill, a link into a second checkout, a `CLAUDE.md` in a parent folder, a `.snap/` into another checkout than the workspace `AGENTS.md`, a missing link of a new skill and a link of a removed one. Running `setup-project.sh` again cleared the last two.
- Passed: it reported approved, declined, not answered yet and a trusted folder without the keys, and the declined answer of the main worktree for a session in a worktree.
- Passed: it reported the checkout as one commit behind after a commit was pushed to its remote, and left the checkout at its commit. With an unreachable remote, it ended after the timeout of 10 seconds and reported the failed fetch.
- Passed: the command of the hook, run after the checkout was moved, printed the report that names the expected path of `status.sh`.
- Passed: the output with `--hook` is valid JSON with `systemMessage` and `hookSpecificOutput.additionalContext`.
- Passed: in the workspace folder, a package without `.snap/` and a package without the lines were listed as not set up. A package that lacks the link of a new skill was listed with that problem only.

### `experiment.py`

With a stub `claude` on the `PATH` that recorded its arguments and working folder:

- Passed: two options, one naming `HEAD~1`, which has the committed setup, and one without a commit, each started in a worktree of its own, detached at the commit of its option, under `.worktrees/experiments/<experiment>/` of the main checkout, with `--add-dir` to the main checkout. The records held `pipeline` and `commit`, equal for an item of `snap/`.
- Passed: for a run started from a package, `commit` was the commit of the package and `pipeline` the commit of `snap/`, and `compare` showed the pipeline in **Ran with**.
- Passed: a commit without `CLAUDE.md`, and an item whose folder is committed in the main checkout but missing at the commit, were rejected before any run started.
- Passed: the branch, the `HEAD` and `git status` of the main checkout were the same before and after the runs, apart from the experiment's folder.

### Documentation

- Passed: no file outside `docs/todo/` mentions `agents/workspace/`, `@../snap/agents/AGENTS-shared.md`, the copying of skills or a re-run of `setup.sh` after a change to a skill. `docs/todo/claude-permissions/todo.md` and `docs/todo/action-modes-settings/todo.md` name the new section and path.

### Left to the user at the handover

Every check of **Left to the user at the handover** of [2-plan.md](2-plan.md), after the steps of its step 12, since each needs a session of Claude Code with the setup of the machine. The behavior of Claude Code the setup relies on was not tested again in this stage.

## Metrics

- **Build and test failures**: no build. One test run failed, caused by a wrong `jq` expression of the test itself, not by the scripts.
- The scripts run with the `bash` 3.2 of macOS, so they avoid features of later versions, such as associative arrays.
- The output of `setup-project.sh` first listed every link of a skill on a line of its own, which made the report of `setup.sh` hard to read. It now lists the linked skills of a project on one line.

## Decisions

### How does setup.sh --check tell a package apart?

- **Options**:
  - `setup-project.sh --check-package`, which applies the same comparison of `origin` with `packages.json`.
  - A copy of the comparison in `setup.sh`.
- **Choice**: `--check-package`.
- **Reason**: The rules of a set-up project live in the script of `snap-setup`, as `### Where do the rules of a set-up project live?` of [2-plan.md](2-plan.md) decides. A copy could disagree on which repository is a package.

### How do status.sh and setup.sh read the result of --check?

- **Options**:
  - The first lines of `--check` state `State: <state>` and `Checkout: <path>`, which the callers read and leave out of their report.
  - An exit code for each state.
- **Choice**: The lines.
- **Reason**: They stay readable for a person who runs `--check`, and an exit code keeps its meaning of whether the project is set up.

### Where does setup.sh write the files of the workspace folder?

- **Options**:
  - In the parent of the folder of the checkout, as before.
  - In the parent of the main worktree of the checkout, with the imports of the workspace `AGENTS.md` relative to it.
- **Choice**: The parent of the main worktree.
- **Reason**: A run of `setup.sh` from a worktree of `snap/` would otherwise write the files of the workspace folder into `.worktrees/`. From the main checkout, both are the same.

### Which layers does setup-project.sh link?

- **Options**:
  - The global layer, and the suite layer in a package.
  - The same, and every layer of the checkout that the `AGENTS.md` of the worktree imports from `.snap/`.
- **Choice**: Also every layer that `AGENTS.md` imports.
- **Reason**: A clone of a package whose `origin` does not match `packages.json`, such as a fork, keeps the committed import of the suite layer. Without its link, the session would skip the layer without a sign.

### Which parent folders count for an instruction file that keeps AGENTS.md out?

- **Options**:
  - Every parent folder, apart from `~/.claude/CLAUDE.md`.
  - The same, apart from the committed files of the main worktree for a worktree below it.
- **Choice**: Without the committed files of the main worktree.
- **Reason**: The committed `CLAUDE.md` of the main worktree does not reach a worktree, as `## Worktrees` of [claude-code-loading.md](claude-code-loading.md) records, while its `CLAUDE.local.md` does. Counting the committed file would report every worktree below a main worktree with a `CLAUDE.md` that imports `@AGENTS.md`.
