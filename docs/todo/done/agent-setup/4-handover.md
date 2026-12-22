# Handover: Agent Setup per Project

## Summary

- SNAP applies only to a project that enables it. `agents/setup/setup-machine.sh`, which the earlier documents call `setup.sh`, sets up two things for the machine:
  - A `SessionStart` hook in `~/.claude/settings.json` runs `agents/setup/status-project.sh`, so every session shows whether SNAP is enabled.
  - `~/.claude/skills/snap-setup-project` links to `agents/setup/snap-setup-project/`, the only skill in every project. The earlier documents call it `snap-setup`. It sets `disable-model-invocation: true`, so only typing `/snap-setup-project` runs it.
- `agents/setup/snap-setup-project/scripts/setup-project.sh` holds every rule of a set-up project. `snap-setup-project`, `setup-suite.sh`, `snap-pipeline-branch` and the status all use it, so they agree on what a broken project is.
  - It adds the import of the global layer through `.snap/` at the top of the project's `AGENTS.md`, for the user to commit. The import of the suite layer, which a package has from `package-template/`, tells that a repository belongs to the suite. An `AGENTS.md` that imports from `.snap/` without the global layer is reported.
  - It creates local files, listed in `.git/info/exclude`: `.snap/` with a link for each layer into the checkout, and a link in `.claude/skills/` for each skill next to the project's own skills.
  - In a worktree it sets up only the worktree's own local files.
  - It resets a declined approval of the external imports in `~/.claude.json`, unless `--keep-approval` is given, and reports a `CLAUDE.md` that keeps `AGENTS.md` from loading.
  - With `--check`, it goes through the same steps, but reports what it would change.
- `agents/setup/status-project.sh`, moved from `agents/workspace/` and called `status.sh` in the earlier documents, reports at the start of a session for a project that is not enabled, one whose import is missing, one that is not set up here and an enabled one. For an enabled project, it adds the checkout, whether it is behind its remote after a fetch with a timeout, the state of the approval and every broken local file.
- `agents/setup/status-suite.sh` reports the git status of `snap/` and every package and the problems of `setup-suite.sh --check`, through a hook that `snap/` commits in `.claude/settings.json`.
- `snap/` is set up like every other project, with `.snap/` as the single configuration of which checkout it reads. Its main checkout reads itself, and a worktree reads the main checkout unless it is pointed to itself.
- `agents/setup/setup-suite.sh`, part of `setup.sh` in the earlier documents, is only needed to work on the suite. It clones the packages of `packages.json` that are missing, sets up `snap/` and every package with `setup-project.sh` and gives sessions in `snap/` access to the packages. Its `--check` includes the check of every repository. The workspace folder has no files of SNAP.
- `setup-machine.sh` and `setup-suite.sh` copy no skills. They describe only the final state and remove nothing of the old setup.
- `snap-pipeline-branch` sets up a new worktree of an enabled project with `--keep-approval` and the checkout its own skill folder resolves to, so the worktree reads the checkout the session reads. It stops where the start branch has no committed import of SNAP.
- `experiment.py` of `snap-pipeline-experiment` starts each run in a worktree of `snap/` of its own, detached at the commit its option names and set up to read itself, with `--add-dir` to the main checkout of the item's repository. The record holds `pipeline` next to `commit`, and the main checkout no longer changes during the runs.
- `package-template/AGENTS.md` holds the committed lines. `docs/suite/agent-setup.md` is rewritten for the new setup, including the behavior of Claude Code it relies on, and `README.md`, `docs/documentation.md`, `docs/suite/skills.md`, `docs/suite/package-template.md` and `snap-suite-audit`, called `snap-suite-check` in the earlier documents, follow.
- The scripts were verified in temp folders with `HOME` pointing into them, as `## Verification` of [3-execution.md](3-execution.md) records. After the changes of the merge review, they were verified the same way again, and short sessions in a set-up copy confirmed which layers `snap/` and its worktrees read, the access to the packages and the status. The fixes made after that are covered by the tests of the scripts, without another session. The rest of the behavior in sessions is left to the checks below.
- The lines of `claude-permissions`, `action-modes-settings` and **Generic agent support** in `ideas.md` that named this item now describe the new setup.

## Decisions to check

### Task

- **What stays global?** The status hook and `snap-setup-project`. Changed in the [merge review](#merge-review).
- **How does an enabled project report its status?** The global hook. Changed in the [merge review](#merge-review).
- **Where does enabling a project live?** Committed lines in `AGENTS.md` that import through `.snap/`, and local files. For `snap/`, changed in the [merge review](#merge-review).
- **How do the instructions reach an enabled project?** An import in the committed `AGENTS.md`, through `.snap/`.
- **How does the setup stay open to other agents?** The committed lines of `AGENTS.md` for any agent, with the parts specific to Claude Code kept apart.
- **Which tools get the skills?** Only Claude Code.
- **Does setup-machine.sh remove the old setup?** No, it describes only the final state.
- **How is the import approved?** The dialog of Claude Code.
- **Where does snap-setup-project live?** A folder of its own, `agents/setup/snap-setup-project/`.
- **Does a session in a subfolder of snap/ show a status?** Yes, since the hook is in the user settings. Changed in the [merge review](#merge-review).
- **How does an enabled project get the skills?** A local link for each skill, which the status reports as missing or dangling, fixed by running `snap-setup-project` again.
- **How does the status learn whether the import is approved?** The status script reads `~/.claude.json`.
- **How do the layers of the workspace and of a package go together?** The workspace folder has none. Changed in the [merge review](#merge-review).
- **How do experiment runs read the pipeline under test?** A worktree of `snap/` at a commit, as part of this item.

### Plan

- **Where do the files of the setup live?** Everything in `agents/setup/`, also the setup of the machine. Changed in the merge review.
- **Where do the rules of a set-up project live?** In the script of `snap-setup-project`, with `--check`.
- **Which runs of the script reset a declined approval?** Only `snap-setup-project` and `setup-suite.sh`.
- **Which checkout does snap-pipeline-branch pass?** The checkout its own skill folder resolves to.
- **Which repositories does setup-suite.sh set up?** `snap/` and every package of `packages.json`. Changed in the [merge review](#merge-review).
- **Which checkout does setup-suite.sh pass for a package?** The checkout `setup-suite.sh` runs from, which has to be the main worktree. Changed in the merge review.
- **Who changes the machine and the packages?** The user, after the merge.
- **Which commit does a run read, and what does its record hold?** `pipeline` next to `commit`.
- **Does a run get a worktree of its own?** One per run, kept.
- **How does the session of a run reach the main checkout?** `--add-dir`.
- **Where does snap-setup-project add the lines when it runs in a worktree?** In the `AGENTS.md` of the worktree.

### Execution

- **How does setup-suite.sh --check tell a package apart?** By `packages.json`. Changed in the [merge review](#merge-review).
- **How do status-project.sh and setup-suite.sh read the result of --check?** `setup-suite.sh` lists the lines that start with ✗, and `status-project.sh` reads the line `Checkout: <path>`.
- **Which layers does setup-project.sh link?** The global layer, the suite layer in a package, and every layer that the `AGENTS.md` of the worktree imports from `.snap/`.
- **Which parent folders count for an instruction file that keeps AGENTS.md out?** Every parent folder, apart from `~/.claude/CLAUDE.md` and the committed files of the main worktree for a worktree below it.

### Merge review

Decided with the user while reviewing the finished change. They replace the earlier decisions on the same questions in [1-task.md](1-task.md) and [2-plan.md](2-plan.md).

#### How is snap/ set up?

- **Options**:
  - Its whole setup is committed, with a `CLAUDE.md` that keeps the `AGENTS.md` of the workspace folder from loading.
  - Like every other project, through `.snap/`.
- **Choice**: Like every other project.
- **Reason**: `.snap/` is then the single configuration of which checkout is read, and the scripts need no rule for `snap/`. A worktree of `snap/` reads the main checkout unless it is pointed to itself, so work on a branch does not change its own instructions.

#### Where does work across packages start?

- **Options**:
  - In the workspace folder, with an `AGENTS.md` and settings of its own.
  - In `snap/`, with access to the packages through its local settings.
- **Choice**: In `snap/`.
- **Reason**: An `AGENTS.md` of the workspace folder loads in every session below it, so a worktree that reads another checkout gets the layers of both. The `AGENTS.md` of a package does not load in a session in `snap/`, so `AGENTS-suite.md` asks to read it.

#### What tells that a project uses SNAP?

- **Options**:
  - A sentence in `AGENTS.md` next to the imports.
  - The import of `.snap/`.
- **Choice**: The import.
- **Reason**: A session sees the line of the import also where `.snap/` is missing, so a sentence adds nothing. The status tells from it whether a project is not enabled or only not set up here.

#### What runs the status?

- **Options**:
  - A check as an instruction in `~/.claude/CLAUDE.md`, and a hook in the local settings of each enabled project.
  - One hook in `~/.claude/settings.json`.
- **Choice**: One hook in `~/.claude/settings.json`.
- **Reason**: The status already tells apart every state the check described, without relying on the model. `setup-machine.sh` adds one hook, instead of `setup-project.sh` adding one to the main worktree of every project. The script then runs at the start of every session of the machine, but fetches only where SNAP is enabled.

#### Where does the status of the packages show?

- **Options**:
  - In the global status, where the local settings give access to other repositories.
  - In a script of its own, through a hook committed in `snap/`.
- **Choice**: A script of its own.
- **Reason**: It only concerns `snap/`, so the script that runs in every project does not need to know about it. The local settings of another project can give access to a repository as well, which then showed the status of the suite there. A committed hook needs no setup.

#### What does the setup of a machine cover?

- **Options**:
  - The machine and the suite, in one script.
  - Only the machine, with a script of its own for the suite.
- **Choice**: Only the machine.
- **Reason**: Every project of the machine needs only `snap-setup-project` and the status hook, while the packages only serve work on the suite. A user outside the suite then clones nothing beyond `snap/`. The status of the suite checks `setup-suite.sh`. The setup of the machine needs no check at the start of a session, since a working hook shows in the status and the skill shows when it is typed.

#### Which packages does the setup of the suite cover?

- **Options**:
  - The repositories next to `snap/` whose `origin` matches a URL of `packages.json`.
  - The repositories next to `snap/` that import the suite layer.
  - Every package of `packages.json`, cloned where it is missing.
- **Choice**: Every package of `packages.json`.
- **Reason**: One run of `setup-suite.sh` is then the full setup of the suite. The list tells which packages to expect, so one that is missing or lacks the import of the suite layer is reported instead of skipped. The cost is that every machine used to work on the suite has every package.

## Checks for the user

### After the merge

As decided in `### Who changes the machine and the packages?` of [2-plan.md](2-plan.md):

Clean up the old setup and run the new one, following **Migrate machines with the old setup** in [ideas.md](../../ideas.md). It includes replacing the old import in each package, committed in the package's own repository.

### Sessions

Each needs a session of Claude Code with the setup of the machine, as **Left to the user at the handover** of `## Verification` of [2-plan.md](2-plan.md) lists:

- A session in a project without SNAP outside the workspace folder says that SNAP is not enabled and lists only `snap-setup-project` of the skills of SNAP.
- `/snap-setup-project` in that project, then a new session: the dialog "Allow external CLAUDE.md file imports?" appears, and after "Yes, allow external imports" the layers, the skills and the status load.
- A session in a package, in `snap/` and in a worktree of `snap/` shows its status and loads its layers. The first one in a package and in a worktree of `snap/` asks for the approval, and the one in `snap/` lists `snap/` and every package.
- A change to a skill in a worktree of `snap/` that is set up to read itself, uncommitted, is the one a new session in that worktree reads.
- `snap-pipeline-branch` in an enabled package with a declined approval creates a worktree with `.snap/` and the links of the skills into the checkout of the session, leaves the declined answer in `~/.claude.json`, and a new session in the worktree shows the status as enabled. In a project that is not enabled and in an enabled project whose import is not committed yet, it stops and asks to commit the import, without creating a branch or a worktree.
- None of the four skill folders holds a `snap-*` skill other than the link `~/.claude/skills/snap-setup-project`, and `/snap-pipeline` in an enabled project runs the skill its link points to.
- The status shows again after `/clear`, and a subagent does not report it.
- Typing `/snap-setup-project` runs it, while the model cannot invoke it.
- A real experiment run with an option that names a commit reads the skills of its worktree: the transcript shows that every skill the run invoked, through `/snap-pipeline` or the Skill tool, was read from the run's worktree, not one of the main checkout under a prefixed name.
