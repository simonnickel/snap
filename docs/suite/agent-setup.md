# Agent Setup

How the instructions and the skills of SNAP reach a session, in which projects, and how to set them up on a machine.

SNAP applies only to a project that enables it, by importing `.snap/AGENTS-global.md` in its `AGENTS.md`. Globally, a session only learns whether SNAP is enabled, and the user can enable it with `/snap-setup-project`.

## Layers

- **Global** — `snap/agents/AGENTS-global.md` and the files it imports.
- **Suite** — `snap/agents/AGENTS-suite.md` and the docs it imports. Only in `snap/` and the packages of the suite.
- **Project** — the project's own `AGENTS.md`.
- **Skills** — `snap/agents/skills/`, linked into each enabled project.

Only Claude Code gets the skills, the status and the approval of the import. Another agent that reads `AGENTS.md` sees the imports, but whether it follows them to the files of `.snap/` is untested.

`.snap/` is the single configuration of which checkout of `snap/` a project reads, also in `snap/` itself.

## Setting up a machine

Clone `snap/` into a workspace folder of its own, since the packages are cloned next to it, and run the setup:

```sh
$ mkdir snaps && cd snaps
$ git clone https://github.com/simonnickel/snap
$ snap/agents/setup/setup-machine.sh
```

- Links `snap-setup-project` and adds the status hook in `~/.claude/`.
- Clones each package of `snap/packages.json` that is missing next to `snap/`. It never pulls, switches a branch or changes a remote of an existing one.
- Sets up `snap/` and every package with this checkout and gives `snap/` access to the packages. A package without the import of the suite layer is reported and left as it is.
- Runs only from the main worktree of `snap/`. From another worktree, it would point the whole machine to a folder that is removed later. To try out a branch, set up a single worktree with it, as described in [`snap/` itself](#snap-itself).
- Keeps every other setting and hook of the settings files it changes.
- `--check` reports what differs from the expected setup without changing anything.

To enable another project, run `/snap-setup-project` in a session there.

### After a change to SNAP

- A change to a skill, an instruction or the pipeline in a checkout reaches the next session of every project set up with it, without a re-run.
- A skill that is added or removed is reported by the status. Running `snap-setup-project` again in each enabled project brings it in step, and `setup-machine.sh` does this for `snap/` and every package.

## Global

What the machine holds, set up by `setup-machine.sh`:

- A `SessionStart` hook in `~/.claude/settings.json` that runs `snap/agents/setup/status-project.sh` for every source of `SessionStart`. It runs in every project, worktree and subfolder and shows whether SNAP is enabled, as described in [Status](#status). A subagent has no session start, so it reports nothing.
- `~/.claude/skills/snap-setup-project` as a link to `snap/agents/setup/snap-setup-project`, the only skill available in every project. It sets `disable-model-invocation: true`, so it runs only when the user types `/snap-setup-project`.

Both point into the checkout, so a change to them needs no re-run of `setup-machine.sh`.

## Enabling a project

`/snap-setup-project` enables the project it runs in, or sets up a clone or a worktree of a project that already uses SNAP. Its script, `snap/agents/setup/snap-setup-project/scripts/setup-project.sh`, holds the rules of a set-up project. `setup-machine.sh`, `snap-pipeline-branch` and `experiment.py` of `snap-pipeline-experiment` use it as well.

### Committed

The imports at the top of the project's `AGENTS.md`, here of a package of the suite:

```markdown
@.snap/AGENTS-global.md
@.snap/AGENTS-suite.md
```

- `snap-setup-project` adds the import of the global layer where `AGENTS.md` imports nothing from `.snap/`, and the user commits it.
- The import of the suite layer tells that a repository belongs to the suite. A new package has it from `package-template/`, and no script adds it.
- The lines name no path of the checkout, so each clone and worktree points to its own. A clone without `.snap/` skips the imports without an error.
- A `CLAUDE.md`, `CLAUDE.local.md` or `.claude/CLAUDE.md` keeps `AGENTS.md` from loading, unless the project's own file links to it or imports it with `@AGENTS.md`, or `@../AGENTS.md` in `.claude/`. Such a file in a parent folder keeps it out in any case. `snap-setup-project` and the status report such a file instead of changing it.

### Local

In each clone and each worktree, listed in `.git/info/exclude`, which holds for every worktree of the repository:

- `.snap/` with a link for each layer into `agents/` of the checkout. The links are the whole record of the checkout.
- A link in `.claude/skills/` for each skill of the checkout, named like the skill, next to the skills the project defines itself. The exclude entries match only links, so Git still shows a skill folder of the project. A `snap-suite-*` skill is linked only where `AGENTS.md` imports the suite layer.

Running `snap-setup-project` again adds the link of a new skill and removes the link of a removed one. It keeps the checkout of the existing links of `.snap/` where they resolve, and otherwise uses the checkout of its own script. It reports when the checkout of a project changes.

### Approval of the import

Where the checkout that the links of `.snap/` point to lies outside the folder a session starts in, Claude Code asks once to approve the import. That is every session, except one in the root folder of the main worktree of `snap/` or of a worktree of `snap/` that reads itself:

- The first session after setting up shows the dialog "Allow external CLAUDE.md file imports?", which selects "No". Choose "Yes, allow external imports".
- The approval holds for every worktree and every subfolder of the repository. It is stored in `~/.claude.json` as `hasClaudeMdExternalIncludesApproved` of the main worktree.
- A declined answer is stored as well, and Claude Code does not ask again. The session then has the skills without the instructions, which the status reports. Every run of `snap-setup-project` or `setup-machine.sh` resets a declined answer, so the next session asks again. `snap-pipeline-branch` does not.

### Worktrees

- A worktree gets its own `.snap/` and links of the skills, so it reads its own layers. The committed `AGENTS.md` of the main worktree does not reach it.
- `snap-pipeline-branch` creates them with the worktree, pointing to the checkout its session reads, where the `AGENTS.md` of the new worktree imports from `.snap/`.
- A worktree created another way, such as with `git worktree add`, is reported as not set up until `snap-setup-project` runs in it. Without its own links, it has no layers of its own. It gets the skills of the main worktree, unless the project commits a skill in `.claude/skills/`, which is then the only one it gets.

## `snap/` itself

`snap/` is set up like every other project. It only adds the [status of the suite](#status-of-the-suite). What differs is which checkout its worktrees read:

- **Main worktree** — reads itself.
- **Worktree** — reads the main worktree, so work on a branch does not change the instructions it follows.
- **Worktree to try out its own instructions** — reads itself, after running the script of `snap-setup-project` with `--checkout <worktree> <worktree>`. The worktrees of experiment runs are set up this way.

### Work across packages

A session in `snap/` or one of its worktrees can work in every package:

- `setup-machine.sh` lists each package of `snap/packages.json` that it set up under `permissions.additionalDirectories` in `.claude/settings.local.json` of the main worktree.
- The `AGENTS.md` of a package does not load in such a session, so `AGENTS-suite.md` asks to read it before working in the package.

The folder that holds `snap/` and the packages has no files of SNAP. An `AGENTS.md` there would load in every session below it, next to the one of the project, so a project that reads another checkout would get the layers of both.

## Status

`snap/agents/setup/status-project.sh` reports at the start of a session, for the folder the session starts in:

- **No repository** — the folder is not inside a Git repository, which SNAP needs.
- **Not enabled** — `AGENTS.md` has no import of `.snap/`, and the clone or worktree has no `.snap/`.
- **Import missing** — the clone or worktree has a `.snap/`, but `AGENTS.md` does not import it.
- **Not set up here** — `AGENTS.md` imports `.snap/`, but the clone or worktree has no `.snap/`.
- **Checkout missing** — `AGENTS.md` imports `.snap/`, but the checkout its links point to does not exist.
- **Enabled** — the path of the checkout, whether it is behind its remote, the approval of the import and any broken local files: a dangling link, links into different checkouts, a missing or extra link of a skill, a missing entry of `.git/info/exclude` or a file that keeps `AGENTS.md` from loading.

It fetches the checkout with a timeout and never pulls. It changes no file. Where the checkout moved, the hook reports that the status script is missing.

### Status of the suite

A session in `snap/` or one of its worktrees also gets the report of `snap/agents/setup/status-suite.sh`, through a hook that `snap/` commits in `.claude/settings.json`:

- The git status of every package next to the main worktree of `snap/`, after a fetch with a timeout. It never pulls.
- The problems `setup-machine.sh --check` reports, including each package that is missing or not set up.

It leaves out `snap/` itself, which the status above covers. A session in a subfolder of `snap/` does not get it.

## Changing the scripts

The test of a script lies next to it, named like the script with the suffix `-test`, such as `snap/agents/setup/setup-machine-test.sh`. Run it after changing the script:

- A change to `setup-project.sh` needs the tests of `setup-machine.sh` and of `experiment.py` in `snap-pipeline-experiment` as well, since both call it.
- A change to `snap/agents/setup/test-fixture.sh`, which the tests share, needs every test.
- `status-project.sh`, `status-suite.sh` and the `fetch.sh` they share have no test, since they change no file of a project and their output shows at the start of a session.

A test works in a temporary folder of its own, so it leaves the setup of the machine unchanged and can run at the same time as the others.

## Behavior of Claude Code

The setup relies on this behavior of Claude Code, tested with version 2.1.353 or stated by its documentation:

- `AGENTS.md` loads only where no `CLAUDE.md`, `CLAUDE.local.md` or `.claude/CLAUDE.md` exists in the folder of the session or a parent folder, apart from `~/.claude/CLAUDE.md`. A file of the repository that imports `@AGENTS.md` loads it after all. `AGENTS.local.md` does not load.
- The `AGENTS.md` of a parent folder and of the repository both load.
- An `@` import outside the repository needs the one-time approval, also through a link, since Claude Code resolves the link first. An import that stays in the folder of the session needs none. A missing import is skipped, while the session still sees its line.
- The committed `AGENTS.md` and `CLAUDE.md` of the main worktree do not reach a worktree. An `AGENTS.md` of a parent folder above the main worktree does.
- A link for each skill inside a regular `.claude/skills/` is found. A link to a folder of skills inside `.claude/skills/` is not.
- A skill of `~/.claude/skills/` wins over a project skill of the same name. A skill of a folder added with `--add-dir` runs under a prefixed name next to it.
- `.claude/settings.local.json` of the main worktree holds also for a subfolder and every worktree of the repository, such as its `permissions.additionalDirectories`.
- `permissions.additionalDirectories` gives access to a folder without loading its `AGENTS.md`.
- A hook in a committed `.claude/settings.json` runs in the root of the repository and of each worktree, which runs only its own. It does not run in a subfolder.
- A `SessionStart` hook receives `cwd` of the session in its input, and its `additionalContext` arrives in full up to about 10,000 characters.
