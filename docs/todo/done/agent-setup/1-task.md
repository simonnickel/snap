# Task: Agent Setup per Project

## Scenarios

Each scenario works once the item is done.

- **Project without SNAP**: A session in a project outside the workspace folder that does not use SNAP says at its start that SNAP is not enabled, and that `snap-setup` enables it. It gets nothing else from SNAP.
- **Enabling a project**: The user runs `snap-setup` in a session. It adds a few lines to the project's `AGENTS.md`, which the user commits, and local files that are not committed. From the next session on, SNAP is enabled for the project.
- **Project with SNAP**: A session in an enabled project gets the global layer and the skills from the checkout of `snap/` its local files point to.
- **Status of an enabled project**: A session started in the root of an enabled project, or in any folder of a project other than `snap/`, shows at its start that SNAP is enabled, the path of the checkout of `snap/` it reads, whether that checkout is behind its remote and whether the local files of the project are broken. It does not update the checkout.
- **Not set up here**: A session in a clone or a worktree of a project that uses SNAP, but has no local files of its own, says at its start that the project uses SNAP and that `snap-setup` sets it up here.
- **Package of the suite**: A session in an enabled package also gets the suite layer.
- **Workspace folder**: A session started in the workspace folder gets the global layer, the suite layer and the skills.
- **Workspace status**: A session started in the workspace folder shows the status of its repositories and whether the setup holds, including which packages are not set up.
- **Worktree of `snap/`**: A session in a worktree of `snap/` is enabled, however the worktree was created, and reads the pipeline of that worktree, not the one of the main checkout.
- **Test run in a worktree**: A change to the pipeline in a worktree of `snap/`, committed or not, reaches the next session started in that worktree.
- **Worktree of another project**: A session in a worktree that `snap-pipeline-branch` creates for an enabled project is enabled as well. A worktree created another way is reported as not set up by the status, until `snap-setup` runs in it.
- **New clone**: A fresh clone of `snap/` is enabled. A fresh clone of a package or another project that uses SNAP is not set up until `snap-setup` runs in it.
- **Change to the pipeline**: A change to a skill or an instruction in a checkout of `snap/` reaches the next session of every project set up with that checkout, without a re-run of `setup.sh`. A skill that is added or removed is reported by the status, and running `snap-setup` again brings the project in step.
- **Skills of a project**: An enabled project keeps the skills it defines in `.claude/skills/` itself, next to the skills of SNAP.
- **Experiment run**: A run of a pipeline experiment reads the pipeline at the commit its option names, while the main checkout and the sessions of other projects keep reading theirs.

## Goal

- SNAP applies only to a project that enables it. Globally, a session only learns whether SNAP is enabled and can enable it.
- A project commits that it uses SNAP, without naming where SNAP lies. Each clone and worktree points to a checkout of `snap/` with local files.
- A session in an enabled project reads the instructions and the skills from the checkout of `snap/` its local files point to.
- The runs of a pipeline experiment read the pipeline at the commit under test, without changing the main checkout.

## Motivation

- Today the setup applies to every project on the machine: `~/.claude/CLAUDE.md` links to `AGENTS-global.md` of the main checkout, and `setup.sh` copies the skills into the skill folders of the machine. A project that has nothing to do with SNAP still gets its conventions, its workflow and its skills.
- Every session on the machine shares the pipeline of the main checkout. Testing a change to the pipeline with an experiment means applying it in the main checkout and running `setup.sh` before the runs, and restoring both after them, as the docstring of `experiment.py` describes.

## Setup

How the scenarios are reached. It builds on what Claude Code loads, as tested in [claude-code-loading.md](claude-code-loading.md).

The setup has a part any agent that reads `AGENTS.md` can use, the import of the layers in `### Enabling a project`, and parts only Claude Code uses: the skill links, the status hook, `~/.claude/CLAUDE.md` and the approval of the import, as decided in `### How does the setup stay open to other agents?`.

### Global

- `~/.claude/CLAUDE.md` holds only the check, as a link to a file of the check in the checkout, so a change to it needs no re-run of `setup.sh`, as decided in `### What stays global?`.
- The session tells from the status hook whether SNAP is set up: the workspace folder, every set-up main worktree of a project other than `snap/` and every clone and worktree of `snap/` have one, and no other project does. Where no hook runs, such as in a fresh clone of a package or in a subfolder of `snap/`, the check relies on the text of the instruction files, which loads without an approval. It does not rely on whether the layers loaded, since inside the workspace folder they also load through the workspace `AGENTS.md`. A subagent loads `~/.claude/CLAUDE.md` as well, but no output of the hook of its session, so the check excludes it. It reads:
  > A subagent skips this check. At the start of a session, show the SNAP status if a hook reported one. If no hook reported one and an instruction file states that the project uses SNAP and none states that it is set up through its committed files, say that SNAP is not set up here and that `/snap-setup` sets it up. If no hook reported one and no instruction file states that the project uses SNAP, say that SNAP is not enabled for this project and that `/snap-setup` enables it.
- `snap-setup` is the only skill available in every project. It enables the project it runs in, or sets up a clone or a worktree of a project that already uses SNAP, through a script next to it that `snap-pipeline-branch` and `setup.sh` use as well. In `snap/`, it reports that `snap/` is set up through its committed files, and resets a declined approval of the repository, as described in **A declined approval** of `### Enabling a project`.
- `snap-setup` lives in `agents/setup/snap-setup/`, outside `agents/skills/`, as decided in `### Where does snap-setup live?`. `~/.claude/skills/snap-setup` is a link to it, which Claude Code finds, so a change to it needs no re-run of `setup.sh`. It sets `disable-model-invocation: true`, so it runs only when the user types `/snap-setup`, as recorded in `## Skills` of [claude-code-loading.md](claude-code-loading.md). No other skill invokes it, since `snap-pipeline-branch` and `setup.sh` call its script.
- `setup.sh` sets up `~/.claude/CLAUDE.md`, the link of `snap-setup` and the workspace folder from the checkout it runs from. It no longer copies skills.
- `setup.sh` writes the files it owns whatever they hold, so their old content needs no removal of its own: the `AGENTS.md` and the link of `.claude/skills` of the workspace folder, and the links of `~/.claude/CLAUDE.md` and `~/.claude/skills/snap-setup`. A regular `~/.claude/CLAUDE.md` or `.claude/settings.json` of the workspace folder can hold content of the user, so `setup.sh` reports it instead of replacing it, as it does today.

### `snap/` itself

`snap/` holds its layers and its skills in its own repository, so it commits its whole setup, as decided in `### Where does enabling a project live?`:

- Its `AGENTS.md` states that the repository uses SNAP and is set up through its committed files, and imports the global and the suite layer from inside the repository, such as `@agents/AGENTS-global.md`, next to its repository-specific context. So an agent that reads only `AGENTS.md` finds the layers in `snap/` as well.
- Its `CLAUDE.md` imports `@AGENTS.md`, and states that the repository uses SNAP, set up through its committed files, and that a session started in a subfolder needs the approval of the imports. Its text loads without an approval. A `CLAUDE.md` keeps the `AGENTS.md` of the workspace folder from loading, so a session of `snap/` reads no layers of another checkout, as tested in `## Instructions` and `## Worktrees` of [claude-code-loading.md](claude-code-loading.md).
- `.claude/skills` is a relative link to `../agents/skills`.
- `.claude/settings.json` holds the status hook, with a path inside the repository. A worktree runs only its own hook, so it shows one status.
- Every clone and every worktree of `snap/` gets these files with its commit, so it reads its own pipeline and needs no `snap-setup`.
- A session started in the root of a clone or a worktree needs no approval, since the imports stay in its folder. A session started in a subfolder, such as `docs/`, asks once to approve them, and the approval then holds for the repository. It runs no hook of `.claude/settings.json`, so it shows no status, as decided in `### Does a session in a subfolder of snap/ show a status?`.
- The committed `CLAUDE.md` of the main worktree does not reach a worktree under `.worktrees/`, also once the imports are approved, so a worktree of `snap/` loads only its own layers.

### Enabling a project

Enabling commits a few lines in the project's `AGENTS.md` and adds local files, in a project other than `snap/`, as decided in `### Where does enabling a project live?`.

Committed:

- `AGENTS.md` states that the project uses SNAP and that `snap-setup` sets it up, and imports the layers through `.snap/`, as decided in `### How do the instructions reach an enabled project?`:
  ```markdown
  This project uses SNAP. Its instructions are in `.snap/`, set up by `snap-setup`.

  @.snap/AGENTS-global.md
  @.snap/AGENTS-shared.md
  ```
- The import of the suite layer is part of it only in a package of the suite.
- `snap-setup` adds the lines at the top of `AGENTS.md`, creates the file where the project has none and leaves the change for the user to commit. Where the lines are already there, such as in a fresh clone, it changes nothing committed.
- A project with a `CLAUDE.md`, `CLAUDE.local.md` or `.claude/CLAUDE.md` loads its `AGENTS.md` only where that file imports `@AGENTS.md`, and a `CLAUDE.md`, `CLAUDE.local.md` or `.claude/CLAUDE.md` of a parent folder keeps it out, apart from `~/.claude/CLAUDE.md`, as tested in `## Instructions` of [claude-code-loading.md](claude-code-loading.md). `snap-setup` reports a project where such a file keeps `AGENTS.md` from loading, instead of changing a file.

Local, in each clone and each worktree:

- `.snap/` holds a link for each layer into the checkout of `snap/`, such as `.snap/AGENTS-global.md` to `agents/AGENTS-global.md` of the checkout. The links are the whole record of the checkout, with no file of settings.
- A link in `.claude/skills/` for each skill of the checkout that applies to the project, named like the skill, such as `.claude/skills/snap-pipeline`, next to the skills the project defines itself, as decided in `### How does an enabled project get the skills?`.
- A `SessionStart` hook in `.claude/settings.local.json` that shows the status of the project, as decided in `### How does an enabled project report its status?`. It runs for every source of `SessionStart`, also after `/clear` and a compaction, since the check stays loaded and would otherwise report the project as not set up. The hooks of `snap/` and of the workspace folder do the same.

How they are added:

- `.snap/`, the links of the skills and `.claude/settings.local.json` are listed in `.git/info/exclude`, which holds for every worktree of the repository. The links are matched by `.claude/skills/snap-*`, since every skill of the checkout starts with `snap-`, as `docs/suite/skills.md` names them, so a skill the project defines itself stays tracked.
- The script of `snap-setup` adds the hook only in the main worktree of a repository. In a worktree, it adds only `.snap/` and the links of the skills, since the hook of the main worktree reaches it, and it sets up the main worktree as well where that is not set up yet. It adds the hook to `.claude/settings.local.json` and keeps every other setting. It adds nothing when the hook is already there, and reports a file that is no valid JSON instead of changing it.
- A project is a package of the suite when the URL of its remote `origin` matches a URL of `packages.json` of the checkout, compared by host, owner and name of the repository, without the scheme, a user name or the suffix `.git`, since the remotes of the packages differ in these, such as an SSH remote.
- A `snap-suite-*` skill applies only to a package of the suite, since it works only within the suite, as `docs/suite/skills.md` describes. Every other skill applies to every enabled project.

Where these point:

- **The project**: the links of `.snap/` and of the skills point to a checkout of `snap/` outside the repository. The script keeps the checkout of the existing links of `.snap/` where they resolve, and otherwise uses the checkout it lies in, which for `~/.claude/skills/snap-setup` is the one `setup.sh` ran from. `snap-pipeline-branch` passes the checkout its session reads. The script reports when it changes the checkout of a project. Claude Code resolves a link before it decides whether an import is outside the repository, so the import needs an approval, as decided in `### How is the import approved?`. The first session after setting up shows the dialog "Allow external CLAUDE.md file imports?" of Claude Code, which selects "No". `snap-setup` tells the user to choose "Yes, allow external imports". The approval holds for every worktree of the repository, also one outside the main worktree, and for every subfolder.
- **A declined approval**: Claude Code stores it and does not ask again. The status reports it. Every run of `snap-setup` resets a declined answer of the repository, since running it is the consent of the user, so the next session asks again. This also covers an answer declined before the project was set up, such as for the workspace `AGENTS.md`, as described in `### Workspace folder`. The reset survives the end of the session that runs `snap-setup`, as tested in `## Instructions` of [claude-code-loading.md](claude-code-loading.md).
- **A worktree**: gets its own `.snap/` and links of the skills. Created by `snap-pipeline-branch`, they point to the checkout of `snap/` its session reads. `snap-pipeline-branch` creates them with the worktree. A worktree created another way, such as with `git worktree add`, gets them by running `snap-setup` in it.
  - Its committed `AGENTS.md` imports through its own `.snap/`, so it reads its own layers, not those of the main worktree, whose `AGENTS.md` does not reach it, as tested in `## Worktrees` of [claude-code-loading.md](claude-code-loading.md). Inside the workspace folder, it also reads the layers of the workspace `AGENTS.md`, as described in `### Workspace folder`.
  - With its own links of the skills, it gets only those. Without them, it gets the skills of the main worktree, where the project commits no `.claude/skills/`, and no layers of its own. Inside the workspace folder, it still gets the layers of the workspace `AGENTS.md`, as described in `### Workspace folder`. The status reports it as not set up in every case.
  - The status hook of the main worktree reaches it, also outside the main worktree, and a hook of its own would run in addition, so it gets none.

### Status

- One status script serves the workspace folder and a single enabled project, built from `status.sh`.
- It finds the project and the checkout from the folder the session starts in, not from where the hook is set up, so a session in a worktree reports the worktree.
- It tells these states apart, in this order, where the first that matches applies:
  - **Workspace folder**: the session starts in the folder that holds `snap/` and the packages. It reports as described in the last bullet.
  - **`snap/`**: the repository holds `agents/AGENTS-global.md` itself, so it is its own checkout. It reports that `snap/` is set up through its committed files and whether it is behind its remote. None of the broken cases below applies, since its imports and its `.claude/skills` link are committed. A session that needs the approval, in a subfolder, runs no hook, so it relies on the check, as decided in `### Does a session in a subfolder of snap/ show a status?`.
  - **Not enabled**: `AGENTS.md` has no import of `.snap/`.
  - **Not set up here**: `AGENTS.md` imports `.snap/`, but the clone or the worktree has no `.snap/`.
  - **Enabled**: both exist. It reports the path of the checkout and whether the checkout is behind its remote.
- In the state **Enabled**, it reports when the local files are broken, since a session then misses instructions or skills, or reads them from another checkout than its own, without a sign:
  - A link of `.snap/` or of a skill points to a file that does not exist.
  - The links of `.snap/` and of the skills point to different checkouts.
  - The project or one of its parent folders has a `CLAUDE.md`, `CLAUDE.local.md` or `.claude/CLAUDE.md` that keeps `AGENTS.md` from loading, since the project's own file does not import `@AGENTS.md` or the file lies in a parent folder. `~/.claude/CLAUDE.md` does not count.
  - In the workspace folder, `.snap/` points to another checkout than the workspace `AGENTS.md`, since a session then reads both, as described in `### Workspace folder`.
  - A skill of the checkout that applies to the project has no link, or a link points to a skill that no longer exists or does not apply. Running `snap-setup` again adds and removes the links.
- It only reports and changes no file of the project.
- It reports when the import is not approved, read from `hasClaudeMdExternalIncludesApproved` of the main worktree's entry in `~/.claude.json`, also for a session in a worktree, which adds no entry of its own, since the session then gets the skills without the instructions, as decided in `### How does the status learn whether the import is approved?`. It tells the cases apart: both `hasClaudeMdExternalIncludesApproved` and `hasClaudeMdExternalIncludesWarningShown` as `false` means the dialog has not been answered yet, and a trusted folder without the keys means that the file no longer has the format the research found, as recorded in `## Instructions` of [claude-code-loading.md](claude-code-loading.md).
- It fetches the checkout with a timeout, as `status.sh` does for the workspace, and never pulls.
- The command of the hook reports itself when the status script does not exist, such as after the checkout moved, since the script moves with the checkout. The report names the path it expected and that `setup.sh` and `snap-setup` set up the new place.
- For the workspace folder, it keeps reporting the status of every repository and whether the setup holds, including each package that is not set up or whose local files are broken.

### Workspace folder

- The workspace folder is no repository, so `setup.sh` writes its files directly: an `AGENTS.md` that imports the global and the suite layer from `snap/`, and `.claude/skills` as a link to `snap/agents/skills`, next to the link of `.claude/settings.json` it already sets up. A session in a folder that is no repository finds the skills of such a link, as tested in `## Skills` of [claude-code-loading.md](claude-code-loading.md).
- Its imports stay inside the folder the session starts in, so they need no approval.
- The workspace `AGENTS.md` loads next to the `AGENTS.md` of a package, as tested in `## Instructions` of [claude-code-loading.md](claude-code-loading.md). A layer that both import from the same checkout loads once, so a package set up with the checkout of the workspace reads each layer once, as decided in `### How do the layers of the workspace and of a package go together?`. A package set up with another checkout reads both, which the status reports.
- It reaches no session of `snap/`, since its committed `CLAUDE.md` keeps an `AGENTS.md` of a parent folder from loading.
- A project in the workspace folder that is not set up, such as a package cloned after `setup.sh` ran, gets the workspace `AGENTS.md`. Its first interactive session asks to approve the imports of the layers. Approved, the session loads the layers without the skills and the status until `snap-setup` runs. The workspace status reports a package of the suite that is not set up, and `snap-setup` resets an answer declined there.
- A `CLAUDE.md`, `.claude/CLAUDE.md` or `CLAUDE.local.md` of the workspace folder would reach every session below it and keep the `AGENTS.md` of each package from loading, so the workspace folder gets its layers only through its `AGENTS.md`.
- `setup.sh` sets up every package in the workspace folder other than `snap/`, with the script of `snap-setup`.
- The committed `AGENTS.md` of every package imports the layers through `.snap/`, in place of its import of the suite layer from `../snap/`. The `AGENTS.md` of `snap/` imports both layers from inside the repository, as described in `### snap/ itself`. `package-template.md` and `package-template/` follow.

### Experiment runs

As decided in `### How do experiment runs read the pipeline under test?`:

- Each run starts its session in a worktree of `snap/` at the commit under test, which carries the setup as committed files.
- A commit from before this item carries no setup, so its run would read neither the layers nor the skills. `experiment.py` rejects a commit without the committed `CLAUDE.md` of `snap/`.
- The worktree lies under `.worktrees/` of the main checkout, as `snap/docs/conventions/git.md` describes, and is detached at the commit. A worktree of `snap/` reads its own pipeline wherever it lies, as described in `### snap/ itself`.
- An option of `options.json` names the commit. Without one, a run uses the current commit of the checkout the script is started from.
- The record of a run in `runs.jsonl` holds the commit it read.
- The branch and the worktree of a run's item are created in the repository of the main checkout, where `compare` finds them.
- A run reads its input from the main checkout, which `experiment.py` names in the system prompt as the checkout the item belongs to, since the run's worktree holds the TODO list as of the commit under test. `snap-pipeline-branch` moves an uncommitted folder of the item from the main worktree into the item's worktree, as it does today. For an item of `snap/`, `experiment.py` rejects an item whose folder is committed in the main checkout but missing at the commit under test, since its branch starts from that commit and would hold no task.
- For an item of `snap/`, the branch of the item starts from the commit under test, so its worktree holds the pipeline under test. For an item of a package, the local files of the item's worktree point to the run's worktree, since `snap-pipeline-branch` points them to the checkout the session reads.
- The session of a run gets access to the main checkout of the item's repository with `--add-dir`. For an item of a package, `--add-dir` loads none of its instruction files, as tested in `## Options of the command line` of [claude-code-loading.md](claude-code-loading.md). For an item of `snap/`, the main checkout is a parent folder of the run's worktree, whose committed `CLAUDE.md` does not reach it, as tested in `## Worktrees`.
- The steps of a run are subagents of the run's session, so they read the instructions and the skills the session loaded in the run's worktree, not those of the item's worktree. The status of the package reports the item's worktree as pointing to another checkout, which is expected during a run.

## Requirements

- Only Claude Code gets the skills, as decided in `### Which tools get the skills?`.
- `setup.sh`, its `--check` and the status hook of the workspace describe only the final state of the setup, as decided in `### Does setup.sh remove the old setup?`.
- The old setup is removed from this machine once: the copied `snap-*` skills in the skill folders of Claude Code, Claude in Xcode, Codex CLI and Codex in Xcode.
- `experiment.py`, its docstring and `snap-pipeline-experiment` follow the new experiment runs. The manual applying and restoring of a change is gone.
- The documentation about the setup describes the new one:
  - `docs/suite/agent-setup.md` describes the setup as a whole: what is global, the committed lines of `AGENTS.md`, `snap-setup` and the local files it creates, the workspace folder, worktrees, the status, the one-time approval of the import and how to set up a machine.
  - It also states the behavior of Claude Code the setup relies on, from [claude-code-loading.md](claude-code-loading.md), since the folder of the item is only kept for reference once it is done.
  - The other documentation that describes the setup matches it, such as `## Global` and `## SNAP suite` of `docs/documentation.md`, `## Setup` of `docs/suite/skills.md`, `### Usage` of `README.md`, `package-template.md` and the `setup` and `template` parts of `snap-suite-check`.

## References

- [claude-code-loading.md](claude-code-loading.md) — What Claude Code loads into a session, from where and under which conditions, tested for this item.
- [agent-setup.md](../../../suite/agent-setup.md) — The current layers and setup.
- [setup.sh](../../../../agents/setup/setup-machine.sh) and [status.sh](../../../../agents/setup/status-project.sh) — The current setup and its check at the start of a session in the workspace.
- [AGENTS-global.md](../../../../agents/AGENTS-global.md) and [AGENTS-shared.md](../../../../agents/AGENTS-suite.md) — The global and the suite layer.
- [package-template.md](../../../suite/package-template.md) — The `AGENTS.md` a new package starts with.
- [experiment.py](../../../../agents/skills/snap-pipeline-experiment/scripts/experiment.py) and [snap-pipeline-experiment](../../../../agents/skills/snap-pipeline-experiment/SKILL.md) — How experiment runs start today.
- **Generic agent support** in [ideas.md](../../ideas.md) — How Codex and other agents get the skills and the status of SNAP.
- [action-modes-settings](../../action-modes-settings/) and [claude-permissions](../../claude-permissions/) — Both consider settings that `setup.sh` puts into `~/.claude`. This item limits what is global to the check and `snap-setup`, and adds local settings to an enabled project, which changes their options.

## Decisions

### What stays global?

- **Source**: user
- **Options**:
  - The global layer and the skills, as today.
  - A check, as an instruction in `~/.claude/CLAUDE.md`, and the skill `snap-setup`.
  - A check, as a `SessionStart` hook in the user settings, and the skill `snap-setup`.
- **Choice**: A check as an instruction, and `snap-setup`. A hook replaces the instruction if sessions do not report the result reliably.
- **Reason**: A project that does not use SNAP gets no conventions, workflow or skills it did not ask for, apart from the one skill that enables it. An instruction stays closest to the system and needs no script. A hook reports in every session without relying on the model, as tested in `## Hooks` of [claude-code-loading.md](claude-code-loading.md), so it remains the fallback.

### How does an enabled project report its status?

- **Source**: user
- **Options**:
  - The check in `~/.claude/CLAUDE.md` also reports that SNAP is enabled, without a status.
  - A local `SessionStart` hook of the project that runs a status script of the checkout.
- **Choice**: A local hook of the project.
- **Reason**: A status, such as whether the checkout is behind its remote, has to be computed at the start of a session. A hook computes it without relying on the model and without tool calls of the session, and the workspace already reports its status this way. The hook lives in the project's local settings, so it applies only to a project set up on the machine, and it reaches every worktree of the repository, as tested in `## Hooks` of [claude-code-loading.md](claude-code-loading.md). A hook in a committed `.claude/settings.json` runs neither in a subfolder nor in a folder that is not trusted.

### Where does enabling a project live?

- **Source**: user
- **Options**:
  - Committed in the project, with an import of the checkout in `AGENTS.md` and a link in `.claude/skills`.
  - Local files that the repository ignores through `.git/info/exclude`.
  - Committed in `snap/`, whose layers and skills lie in its own repository, and local files in every other project.
  - Committed in `snap/`. In every other project, lines in `AGENTS.md` that import the layers through `.snap/`, and local files that point `.snap/` and the skills to a checkout.
  - A Claude Code plugin enabled per project, such as with `claude plugin install -s project`.
- **Choice**: Committed in `snap/`. In every other project, committed lines in `AGENTS.md` that import through `.snap/`, and local files.
- **Reason**: The committed lines state that the project uses SNAP without naming where SNAP lies, so each clone and worktree points to its own checkout. The status tells from them whether a project is not enabled or only not set up here, such as a fresh clone. The cost is a committed change in each enabled project, also in the public packages, where a clone without `.snap/` skips the imports without an error. A committed import of the checkout itself points to a path that only exists in one layout. In `snap/`, the imports and the link point inside its own repository, so they hold in every clone and every worktree, at its own commit and without a step, which a test run in a worktree and an experiment run build on.

### How do the instructions reach an enabled project?

- **Source**: user
- **Options**:
  - An `@` import in `CLAUDE.local.md`.
  - An `@` import in the committed `AGENTS.md`, through the local links of `.snap/`.
  - An instruction of the check that tells the session to read the layers a file of the project lists.
  - `SessionStart` hooks that pass in the layers.
  - Copies of the layer files in the project.
- **Choice**: An import in the committed `AGENTS.md`, through `.snap/`.
- **Reason**: An import resolves the layers as they are, with their own imports, and an `AGENTS.md` keeps loading, since no `CLAUDE.local.md` keeps it out. It accepts that a project other than `snap/` asks once to approve the import, since `.snap/` points outside the repository. `AGENTS.local.md` is not loaded, so `AGENTS.md` has no local variant. `CLAUDE.local.md` is Claude-specific and keeps a committed `AGENTS.md` from loading unless it imports it. Reading the layers works, but takes about 24 seconds and 22 more turns at the start of every session and subagent, and a session skips files it believes it already knows, as tested in `## Reading instead of loading` of [claude-code-loading.md](claude-code-loading.md). Hooks need no approval, but each passes at most about 10,000 characters and resolves no imports. Copies go stale with every change to the pipeline.

### How does the setup stay open to other agents?

- **Source**: user
- **Options**:
  - A setup only for Claude Code.
  - Every agent reads the layers with its tools, told by a global check.
  - What the project commits works for any agent that reads `AGENTS.md`, and only the parts that need it are specific to Claude Code.
- **Choice**: The committed lines of `AGENTS.md` for any agent, with the parts specific to Claude Code kept apart.
- **Reason**: Most agents read `AGENTS.md`, so the committed lines already tell another agent that the project uses SNAP and where its instructions are. An agent without `@` imports would have to read the files of `.snap/` itself. Claude Code did so when told explicitly, as tested in `## Reading instead of loading` of [claude-code-loading.md](claude-code-loading.md), but no other agent was tested, which **Generic agent support** in `ideas.md` leaves open. Claude Code keeps loading the layers through imports, which costs nothing at the start of a session. The skills, the status hook and the approval have no neutral form, so they stay specific to Claude Code, and **Generic agent support** in `ideas.md` covers them for other agents.

### Which tools get the skills?

- **Source**: user
- **Options**:
  - Claude Code, Claude in Xcode, Codex CLI and Codex in Xcode, as today.
  - Only Claude Code.
- **Choice**: Only Claude Code.
- **Reason**: The user does not need Claude in Xcode. The skill folders of the other tools belong to the machine, not to a project, so keeping them keeps a part of the setup that applies to every project. **Generic agent support** in `ideas.md` covers how other agents get the skills again.

### Does setup.sh remove the old setup?

- **Source**: user
- **Options**:
  - `setup.sh` removes what the old setup left on the machine.
  - `setup.sh` describes only the final state, and the old setup is removed once outside of it.
- **Choice**: Only the final state.
- **Reason**: `setup.sh` states what the setup is supposed to be. A step that removes the old setup is needed once on a machine and afterwards stays in the script without a purpose.

### How is the import approved?

- **Source**: agent
- **Options**:
  - The dialog of Claude Code in the first session after setting up, with the status reporting a declined approval and `snap-setup` resetting the stored answer.
  - `snap-setup` stores the approval in `~/.claude.json` itself.
- **Choice**: The dialog of Claude Code.
- **Reason**: The user approves in the dialog that Claude Code shows for every external import, which stays close to the system and keeps the warning it gives. Writing the approval relies on the format of a file Claude Code owns and rewrites while sessions run. Only the rare case of a declined approval writes to it, by resetting the stored answer.

### Where does snap-setup live?

- **Source**: agent
- **Options**:
  - In `agents/skills/` with the other skills.
  - In a folder of its own, such as `agents/setup/snap-setup/`.
- **Choice**: A folder of its own.
- **Reason**: An enabled project gets a link for each skill of `agents/skills/`, so a skill there would appear a second time next to the global link. `snap-setup` is the only skill that serves projects without SNAP.

### Does a session in a subfolder of snap/ show a status?

- **Source**: agent
- **Options**:
  - No. The `CLAUDE.md` of `snap/` states that SNAP is set up through it, so the check stays silent once the imports load.
  - Yes, through a hook in `.claude/settings.local.json` of `snap/`, which runs in a subfolder, set up by `setup.sh` or `snap-setup`.
- **Choice**: No status in a subfolder.
- **Reason**: A session of `snap/` starts in its root in nearly every case. A local hook would bring back a step for every clone and worktree of `snap/`, which committing its setup removes.

### How does an enabled project get the skills?

- **Source**: user
- **Options**:
  - `.claude/skills` as a link to the skills folder of the checkout.
  - A local link for each skill in `.claude/skills/`, which the status keeps in step with the checkout.
  - A local link for each skill, which the status only reports as missing or dangling, fixed by running `snap-setup` again.
  - A committed link for each skill to `.snap/skills/`, which dangles where `.snap/` is missing.
  - A Claude Code plugin from a marketplace in `.snap/`, enabled in the committed `.claude/settings.json`.
- **Choice**: A local link for each skill, which the status reports as missing or dangling, fixed by running `snap-setup` again.
- **Reason**: A link of the whole folder leaves no room for skills the project defines itself, and a link to a folder of skills inside `.claude/skills/` is not found. Links for each skill sit next to the project's own, as tested in `## Skills` of [claude-code-loading.md](claude-code-loading.md). Committed links need a commit in every project for each new skill. A plugin reads its skills from one folder for every project of the machine, whatever the `.snap/` of a clone or worktree points to, and prefixes the name of every skill, as tested in `## Plugins`, so a run could not test the skills at another commit. The status only reports, and `snap-setup` makes every change to the project, so a session never changes the files of a project without the user running a step.

### How does the status learn whether the import is approved?

- **Source**: agent
- **Options**:
  - The check in `~/.claude/CLAUDE.md` notices that the instructions are missing.
  - The status script reads `hasClaudeMdExternalIncludesApproved` of the repository in `~/.claude.json`.
- **Choice**: The status script reads `~/.claude.json`.
- **Reason**: A script reports it in every session, without relying on the model to notice missing instructions. It only reads the file, and `snap-setup` writes to it only to reset a declined answer. The cost is a dependence on the format of a file Claude Code owns, which shows as a report of its own when the key is missing.

### How do the layers of the workspace and of a package go together?

- **Source**: agent
- **Options**:
  - Both `AGENTS.md` load. A layer imported by both from the same checkout loads once, and the status reports a package set up with another checkout.
  - Each package commits a `CLAUDE.md` that imports `@AGENTS.md`, which keeps the workspace `AGENTS.md` out.
  - The workspace folder gets no layers.
- **Choice**: Both load, and the status reports another checkout.
- **Reason**: A package is set up with the checkout of the workspace in nearly every case, where the layers load once, as tested in `## Instructions` of [claude-code-loading.md](claude-code-loading.md). A committed `CLAUDE.md` in every package adds a file specific to Claude Code to public repositories for a case that only arises inside the workspace folder. Without layers, a session in the workspace folder loses the instructions it works with.

### How do experiment runs read the pipeline under test?

- **Source**: user
- **Options**:
  - Apply the change in the main checkout before the runs and restore it after them, as today.
  - Start each run in a worktree of `snap/` at the commit an option names, as part of this item.
  - The same in an item of its own.
- **Choice**: A worktree of `snap/` at a commit, as part of this item.
- **Reason**: The main checkout stays unchanged during the runs, and the worktree carries the setup of its commit as committed files, so a run needs no folder set up around it. A worktree at a commit holds no uncommitted changes, so `runs.jsonl` records exactly which pipeline a run read. The runs are the first use of a session that reads the pipeline of the checkout it starts in, so they show whether the new setup holds.
