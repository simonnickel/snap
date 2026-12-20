# Handover: Agent Setup per Project

## Summary

- SNAP applies only to a project that enables it. The machine holds two links, set up by `agents/setup.sh`:
  - `~/.claude/CLAUDE.md` links to `agents/setup/check.md`. The check tells a session to show the SNAP status a hook reported, or else to say whether the project uses SNAP and that `/snap-setup` enables it or sets it up here. A subagent skips it.
  - `~/.claude/skills/snap-setup` links to `agents/setup/snap-setup/`, the only skill in every project. It sets `disable-model-invocation: true`, so only typing `/snap-setup` runs it.
- `agents/setup/snap-setup/scripts/setup-project.sh` holds every rule of a set-up project. `snap-setup`, `setup.sh`, `snap-pipeline-branch` and the status all use it, so they agree on what a broken project is.
  - It adds committed lines at the top of the project's `AGENTS.md` that state that the project uses SNAP and import the layers through `.snap/`. The import of the suite layer is part of them only in a package of the suite, told by its `origin` matching `packages.json`.
  - It creates local files, listed in `.git/info/exclude`: `.snap/` with a link for each layer into the checkout, a link in `.claude/skills/` for each skill next to the project's own skills, and in the main worktree a `SessionStart` hook in `.claude/settings.local.json` that runs `agents/setup/status.sh` of the checkout.
  - In a worktree it sets up the worktree's own local files, and those of the main worktree where missing.
  - It resets a declined approval of the external imports in `~/.claude.json`, unless `--keep-approval` is given, and reports a `CLAUDE.md` that keeps `AGENTS.md` from loading.
  - With `--check`, it reports the state of a folder and each broken local file without changing anything.
- `agents/setup/status.sh`, moved from `agents/workspace/`, reports at the start of a session for the workspace folder, `snap/`, a project that is not enabled, one that is not set up here and an enabled one. For an enabled project, it adds the checkout, whether it is behind its remote after a fetch with a timeout, the state of the approval and every broken local file.
- `snap/` commits its whole setup, so every clone and worktree reads its own pipeline at its own commit, committed or not, without `snap-setup`: `AGENTS.md` imports both layers from inside the repository, `CLAUDE.md` imports `@AGENTS.md` and keeps the workspace `AGENTS.md` out, `.claude/skills` links to `../agents/skills` and `.claude/settings.json` holds the status hook.
- `setup.sh` writes the machine links and the files of the workspace folder (`AGENTS.md` with both layers, `.claude/skills` and `.claude/settings.json` linking to `agents/setup/workspace-settings.json`), and sets up every package of the suite in the workspace folder with `setup-project.sh`. It copies no skills, and `--check` includes the check of every package. It describes only the final state and removes nothing of the old setup.
- `snap-pipeline-branch` sets up a new worktree of an enabled project with `--keep-approval` and the checkout its own skill folder resolves to, where the `AGENTS.md` of the new worktree imports from `.snap/`. A worktree of `snap/` or of a start branch without the lines gets nothing.
- `experiment.py` of `snap-pipeline-experiment` starts each run in a worktree of `snap/` of its own, detached at the commit its option names, with `--add-dir` to the main checkout of the item's repository. The record holds `pipeline` next to `commit`, and the main checkout no longer changes during the runs.
- `package-template/AGENTS.md` holds the committed lines. `docs/suite/agent-setup.md` is rewritten for the new setup, including the behavior of Claude Code it relies on, and `README.md`, `docs/documentation.md`, `docs/suite/skills.md`, `docs/suite/package-template.md` and `snap-suite-check` follow.
- The scripts were verified in temp folders with `HOME` pointing into them, as `## Verification` of [3-execution.md](3-execution.md) records. No session of Claude Code ran with the new setup, so its behavior in sessions is left to the checks below.
- The lines of `claude-permissions`, `action-modes-settings` and **Generic agent support** in `ideas.md` that named this item now describe the new setup.

## Decisions to check

### Task

- **What stays global?** A check as an instruction in `~/.claude/CLAUDE.md`, and `snap-setup`. A hook replaces the instruction if sessions do not report the result reliably.
- **How does an enabled project report its status?** A local `SessionStart` hook of the project.
- **Where does enabling a project live?** Committed in `snap/`. In every other project, committed lines in `AGENTS.md` that import through `.snap/`, and local files.
- **How do the instructions reach an enabled project?** An import in the committed `AGENTS.md`, through `.snap/`.
- **How does the setup stay open to other agents?** The committed lines of `AGENTS.md` for any agent, with the parts specific to Claude Code kept apart.
- **Which tools get the skills?** Only Claude Code.
- **Does setup.sh remove the old setup?** No, it describes only the final state.
- **How is the import approved?** The dialog of Claude Code.
- **Where does snap-setup live?** A folder of its own, `agents/setup/snap-setup/`.
- **Does a session in a subfolder of snap/ show a status?** No.
- **How does an enabled project get the skills?** A local link for each skill, which the status reports as missing or dangling, fixed by running `snap-setup` again.
- **How does the status learn whether the import is approved?** The status script reads `~/.claude.json`.
- **How do the layers of the workspace and of a package go together?** Both load, and the status reports a package set up with another checkout.
- **How do experiment runs read the pipeline under test?** A worktree of `snap/` at a commit, as part of this item.

### Plan

- **Where do the files of the setup live?** Everything in `agents/setup/`, with `setup.sh` staying at `agents/setup.sh`.
- **Where do the rules of a set-up project live?** In the script of `snap-setup`, with `--check`.
- **Which runs of the script reset a declined approval?** Only `snap-setup` and `setup.sh`.
- **Which checkout does snap-pipeline-branch pass?** The checkout its own skill folder resolves to.
- **Which repositories does setup.sh set up?** The repositories that match `packages.json`.
- **Which checkout does setup.sh pass for a package?** The checkout `setup.sh` runs from.
- **When is the hook of a project already there?** When the hook of the current checkout is there.
- **Who changes the machine and the packages?** The user, after the merge.
- **Which commit does a run read, and what does its record hold?** `pipeline` next to `commit`.
- **Does a run get a worktree of its own?** One per run, kept.
- **How does the session of a run reach the main checkout?** `--add-dir`.
- **Where does snap-setup add the lines when it runs in a worktree?** In the `AGENTS.md` of the worktree.

### Execution

- **How does setup.sh --check tell a package apart?** `setup-project.sh --check-package`.
- **How do status.sh and setup.sh read the result of --check?** Lines `State: <state>` and `Checkout: <path>` at the start of the output.
- **Where does setup.sh write the files of the workspace folder?** In the parent of the main worktree of the checkout.
- **Which layers does setup-project.sh link?** The global layer, the suite layer in a package, and every layer that the `AGENTS.md` of the worktree imports from `.snap/`.
- **Which parent folders count for an instruction file that keeps AGENTS.md out?** Every parent folder, apart from `~/.claude/CLAUDE.md` and the committed files of the main worktree for a worktree below it.

## Checks for the user

### After the merge

In this order, as decided in `### Who changes the machine and the packages?` of [2-plan.md](2-plan.md). A copy left in `~/.claude/skills/` wins over the links of a project, so the removal comes first.

1. Remove the copied `snap-*` skills from the skill folders of Claude Code, Claude in Xcode, Codex CLI and Codex in Xcode. This takes them from every running session:

   ```sh
   for dir in ~/.claude/skills ~/Library/Developer/Xcode/CodingAssistant/ClaudeAgentConfig/skills "${CODEX_HOME:-$HOME/.codex}/skills" ~/Library/Developer/Xcode/CodingAssistant/codex/skills; do
       find "$dir" -mindepth 1 -maxdepth 1 -name 'snap-*' -print -exec rm -rf {} + 2>/dev/null
   done
   ```

2. Run `snap/agents/setup.sh` from the main checkout, then `snap/agents/setup.sh --check`, which reports no difference.
3. In each package, remove `@../snap/agents/AGENTS-shared.md` from `AGENTS.md` and commit the lines `setup.sh` added, in the package's own repository.

### Sessions

Each needs a session of Claude Code with the setup of the machine, as **Left to the user at the handover** of `## Verification` of [2-plan.md](2-plan.md) lists:

- A session in a project without SNAP outside the workspace folder says that SNAP is not enabled and lists only `snap-setup` of the skills of SNAP.
- `/snap-setup` in that project, then a new session: the dialog "Allow external CLAUDE.md file imports?" appears, and after "Yes, allow external imports" the layers, the skills and the status load.
- A session in the workspace folder, in a package, in `snap/` and in a worktree of `snap/` shows its status and loads its layers. A session in `docs/` of `snap/` asks once for the approval.
- A change to a skill in a worktree of `snap/`, uncommitted, is the one a new session in that worktree reads.
- `snap-pipeline-branch` in an enabled package with a declined approval creates a worktree with `.snap/` and the links of the skills into the checkout of the session, leaves the declined answer in `~/.claude.json`, and a new session in the worktree shows the status as enabled. In `snap/`, in a project that is not enabled and in an enabled project whose lines are not committed yet, the worktree it creates has no local files and no change to `AGENTS.md`.
- None of the four skill folders holds a `snap-*` skill other than the link `~/.claude/skills/snap-setup`, and `/snap-pipeline` in an enabled project runs the skill its link points to.
- The status shows again after `/clear`, and a subagent does not report the check.
- Typing `/snap-setup` runs it, while the model cannot invoke it.
- A real experiment run with an option that names a commit reads the skills of its worktree: the transcript shows that every skill the run invoked, through `/snap-pipeline` or the Skill tool, was read from the run's worktree, not one of the main checkout under a prefixed name.
