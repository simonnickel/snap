# Agent Setup

How SNAP reaches a session and how to set it up.

Every project of the machine gets a [status](#status) at the start of each session and the skill `/snap-setup-project`, which enables the instructions and the skills by importing `.snap/AGENTS-global.md` (a local link into the checkout of `snap/`).

## Layers

- **Global** — `snap/agents/AGENTS-global.md` and the files it imports.
- **Suite** — `snap/agents/AGENTS-suite.md` and the files it imports. Only in the repositories of the suite.
- **Project** — the project's own `AGENTS.md`.
- **Skills** — `snap/agents/skills/`, linked into each enabled project.

## Setting up a machine

Clone `snap/` and run the setup of the machine:

```sh
$ git clone https://github.com/simonnickel/snap
$ snap/agents/setup/setup-machine.sh
```

- Adds a hook to `~/.claude/settings.json` that runs the [status](#status).
- Links the skill `snap-setup-project` into `~/.claude/skills/`.

### Setting up the suite

To work on the suite, clone `snap/` into a workspace folder of its own instead, since the packages are cloned next to it, and run the setup of the suite after the one of the machine:

```sh
$ mkdir snaps && cd snaps
$ git clone https://github.com/simonnickel/snap
$ snap/agents/setup/setup-machine.sh
$ snap/agents/setup/setup-suite.sh --approve
```

- Clones each package of `snap/packages.json` that is missing next to `snap/`, without changing the Git state of an existing one.
- Sets up every repository of the suite, which is each one in the workspace folder whose `AGENTS.md` imports the suite layer.
- With `--approve`, stores the [approval of the import](#approval-of-the-import) for each of them.

## Enabling a project

`/snap-setup-project` enables the project it runs in, or sets up a clone or a worktree of a project that already uses SNAP. Its script, `snap/agents/setup/snap-setup-project/scripts/setup-project.sh`, writes the committed and the local files below, and every other setup uses it.

### Committed

The imports at the top of the project's `AGENTS.md`, here of a package of the suite:

```markdown
@.snap/AGENTS-global.md
@.snap/AGENTS-suite.md
```

- `snap-setup-project` adds the import of the global layer where `AGENTS.md` imports nothing from `.snap/`, and the user commits it.
- A new package has the import of the suite layer from `package-template/`, and no script adds it. `setup-suite.sh` reports a package of `snap/packages.json` without it.
- The status reports a `CLAUDE.md` that keeps `AGENTS.md` from loading, as described in [claude-code-behavior.md](claude-code-behavior.md), and no script changes it.

### Local

Created in each clone and each worktree:

- `.snap/` with a link into `agents/` of the checkout for each layer that `AGENTS.md` imports. Nothing committed names the checkout. The link of the global layer records which one the project reads.
- A link in `.claude/skills/` for each skill of the checkout, next to the skills of the project. A `snap-suite-*` skill is linked only where `AGENTS.md` imports the suite layer.

Their entries in `.git/info/exclude` hold for every worktree of the repository. The entries of the skills hide no folder, so Git still shows a skill folder of the project.

### Approval of the import

Claude Code loads the import only once it is approved for the repository, since it leads out of the folder the session starts in. Until then, a session has the skills without the instructions, and the status reports it. Only a session in the root folder of a checkout of `snap/` that reads itself needs no approval.

- Claude Code does not ask for an import of `AGENTS.md`, as described in [claude-code-behavior.md](claude-code-behavior.md). `/snap-setup-project` asks instead and stores the approval in `~/.claude.json`, where Claude Code keeps it.
- `setup-suite.sh --approve` stores it for every repository of the suite at once.
- The scripts store it only with `--approve`, so it stays a decision of the user.
- It holds for every worktree and subfolder of the repository, and covers every import from outside its folder.

### Worktrees

- A worktree needs its own `.snap/` and links of the skills, since the `.snap/` of the main worktree does not reach it.
- `snap-pipeline-branch` creates them with the worktree, pointing to the checkout its session reads.
- A worktree created another way, such as with `git worktree add`, is reported as not set up until `snap-setup-project` runs in it.

### After a change to the skills or instructions

- A change to an existing skill or instruction reaches the next session, since the links point into the checkout.
- An added or removed skill needs another run of `setup-suite.sh` for the suite, and of `/snap-setup-project` in each enabled project outside of it. The status reports it until then.

## `snap/` itself

`snap/` is set up like every other project. It adds the [status of the suite](#status-of-the-suite) and the [work across packages](#work-across-packages), and its worktrees read a different checkout:

- **Main worktree** — reads itself.
- **Worktree** — reads the main worktree, so work on a branch does not change the instructions it follows.
- **Worktree to try out its own instructions** — reads itself, after running the script of `snap-setup-project` with `--checkout <worktree> <worktree>`. The worktrees of experiment runs are set up this way.

### Work across packages

A session in `snap/` or one of its worktrees can work in every repository of the suite:

- `setup-suite.sh` lists each of them under `permissions.additionalDirectories` in `.claude/settings.local.json` of the main worktree.
- The `AGENTS.md` of another repository does not load in such a session, so `AGENTS-suite.md` asks to read it before working there.

The folder that holds `snap/` and the packages has no files of SNAP. An `AGENTS.md` there would load in every session below it, next to the one of the project, so a project that reads another checkout would get the layers of both.

## Status

`snap/agents/setup/status-project.sh` reports at the start of every session, also after `/clear`, through the hook that `setup-machine.sh` adds, each with its fix:

- Whether the project enables SNAP and is set up in this clone or worktree.
- Whether its checkout is behind its remote, after a fetch with a timeout. It never pulls.
- Every broken local file.

A subagent does not run it, and it changes no file. Where the checkout moved, the hook reports that the status script is missing.

### Status of the suite

A session in `snap/` or one of its worktrees also gets the report of `snap/agents/setup/status-suite.sh`, through a hook that `snap/` commits in `.claude/settings.json`:

- The Git status of every repository of the suite, for `snap/` that of its main worktree. It fetches each of them with a timeout. It never pulls.
- The problems `setup-suite.sh --check` reports, including each package that is missing and each repository that is not set up.

A session in a subfolder of `snap/` does not get it.

## Supported agents

- Claude Code gets every layer, the skills, the status and the approval of the import. What the setup relies on from it is in [claude-code-behavior.md](claude-code-behavior.md).
- Another agent that reads `AGENTS.md` sees the imports, but whether it follows them to the files of `.snap/` is untested. It gets no skills, no status and no approval.
- For support of other agents, see the idea "Generic agent support" in [ideas.md](../todo/ideas.md).

## Scripts

The scripts of the setup lie in `snap/agents/setup/`. The header of each states what it does and what runs it.

### Changing a script

The test of a script lies next to it, named like the script with the suffix `-test`, such as `snap/agents/setup/setup-machine-test.sh`. Run it after changing the script:

- A change to `setup-project.sh` needs the tests of `setup-suite.sh` and of `experiment.py` in `snap-experiments`, described in [experiments.md](../experiments.md), as well, since both call it.
- A change to `snap/agents/setup/test-fixture.sh`, which the tests share, needs every test, including the one in `snap-experiments`.
- A change to `setup-suite.sh` needs the test of `status-suite.sh` as well, which shows its report.
- A change to `suite-repositories.sh`, which has no test of its own, needs the tests of `setup-suite.sh` and `status-suite.sh`, since both call it.
- `status-project.sh` has no test, since it changes no file of a project and its output shows at the start of a session.

A test works in a temporary folder of its own, so it leaves the setup of the machine unchanged and can run at the same time as the others.
