# Agent Setup

How the instructions and the skills of SNAP reach a session, in which projects, and how to set them up on a machine.

SNAP applies only to a project that enables it. Globally, a session only learns whether SNAP is enabled, and can enable it.

## Layers

- **Global** — `snap/agents/AGENTS-global.md` and the files it imports: `snap/docs/documentation.md`, every convention file via `snap/docs/conventions/index.md`, `snap/agents/workflow/pipeline/pipeline-overview.md` and `snap/agents/workflow/resolving-findings.md`.
- **Suite** — `snap/agents/AGENTS-shared.md` and the docs it imports. Only in `snap/`, a package of the suite and the workspace folder.
- **Project** — the project's own `AGENTS.md`.
- **Skills** — `snap/agents/skills/`, linked into each enabled project.

Only Claude Code gets the skills, the status and the approval of the import. The committed lines of `AGENTS.md` work for any agent that reads `AGENTS.md`, which then reads the files of `.snap/` itself.

## Global

What the machine holds, set up by `setup.sh`:

- `~/.claude/CLAUDE.md` as a link to `snap/agents/setup/check.md`. The check tells a session to show the SNAP status a hook reported, or else to say whether the project uses SNAP and that `/snap-setup` enables it or sets it up. A subagent skips it.
- `~/.claude/skills/snap-setup` as a link to `snap/agents/setup/snap-setup`, the only skill available in every project. It sets `disable-model-invocation: true`, so it runs only when the user types `/snap-setup`.

Both are links into the checkout, so a change to them needs no re-run of `setup.sh`.

## Enabling a project

`/snap-setup` enables the project it runs in, or sets up a clone or a worktree of a project that already uses SNAP. Its script, `snap/agents/setup/snap-setup/scripts/setup-project.sh`, holds the rules of a set-up project. `setup.sh` and `snap-pipeline-branch` use it as well.

### Committed

The lines at the top of the project's `AGENTS.md`, which `snap-setup` adds and the user commits:

```markdown
This project uses SNAP. Its instructions are in `.snap/`, set up by `snap-setup`.

@.snap/AGENTS-global.md
@.snap/AGENTS-shared.md
```

- The import of the suite layer is part of it only in a package of the suite: a repository whose remote `origin` matches a URL of `snap/packages.json`, compared by host, owner and name.
- The lines name no path of the checkout, so each clone and worktree points to its own. A clone without `.snap/` skips the imports without an error.
- A `CLAUDE.md`, `CLAUDE.local.md` or `.claude/CLAUDE.md` keeps `AGENTS.md` from loading, unless the project's own file imports `@AGENTS.md`. Such a file in a parent folder keeps it out in any case. `snap-setup` and the status report such a file instead of changing it.

### Local

In each clone and each worktree, listed in `.git/info/exclude`, which holds for every worktree of the repository:

- `.snap/` with a link for each layer into `agents/` of the checkout. The links are the whole record of the checkout.
- A link in `.claude/skills/` for each skill of the checkout, named like the skill, next to the skills the project defines itself. A `snap-suite-*` skill is linked only in a package of the suite.
- In the main worktree only, a `SessionStart` hook in `.claude/settings.local.json` that runs `snap/agents/setup/status.sh` of the checkout, for every source of `SessionStart`. The hook of the main worktree reaches every worktree of the repository.

Running `snap-setup` again adds the link of a new skill and removes the link of a removed one. It keeps the checkout of the existing links of `.snap/` where they resolve, and otherwise uses the checkout of its own script. It reports when the checkout of a project changes.

### Approval of the import

The links of `.snap/` point outside the repository, so Claude Code asks once to approve the import:

- The first session after setting up shows the dialog "Allow external CLAUDE.md file imports?", which selects "No". Choose "Yes, allow external imports".
- The approval holds for every worktree and every subfolder of the repository. It is stored in `~/.claude.json` as `hasClaudeMdExternalIncludesApproved` of the main worktree.
- A declined answer is stored as well, and Claude Code does not ask again. The session then has the skills without the instructions, which the status reports. Every run of `snap-setup` or `setup.sh` resets a declined answer, so the next session asks again. `snap-pipeline-branch` does not.

### Worktrees

- A worktree gets its own `.snap/` and links of the skills, so it reads its own layers. The committed `AGENTS.md` of the main worktree does not reach it.
- `snap-pipeline-branch` creates them with the worktree, pointing to the checkout its session reads, where the `AGENTS.md` of the new worktree imports from `.snap/`.
- A worktree created another way, such as with `git worktree add`, is reported as not set up until `snap-setup` runs in it. Without its own links, it gets the skills of the main worktree, but no layers of its own.

## `snap/` itself

`snap/` holds its layers and skills in its own repository, so it commits its whole setup:

- `AGENTS.md` imports both layers from inside the repository.
- `CLAUDE.md` imports `@AGENTS.md` and states that the repository is set up through its committed files, which the check of `~/.claude/CLAUDE.md` relies on. It keeps the `AGENTS.md` of the workspace folder from loading, so a session of `snap/` reads no layers of another checkout.
- `.claude/skills` as a relative link to `../agents/skills`.
- `.claude/settings.json` with the status hook.

Every clone and worktree of `snap/` reads its own pipeline at its own commit, committed or not, without `snap-setup`. A session started in a subfolder, such as `docs/`, asks once to approve the imports and shows no status, since a hook of `.claude/settings.json` does not run there.

## Workspace folder

The folder that holds `snap/` and the packages is no repository, so `setup.sh` writes its files directly:

- `AGENTS.md`, importing the global and the suite layer from `snap/`. The imports stay inside the folder of the session, so they need no approval.
- `.claude/skills` as a link to `snap/agents/skills`.
- `.claude/settings.json` as a link to `snap/agents/setup/workspace-settings.json`, with the status hook of the workspace.

The workspace `AGENTS.md` also loads in a session of a package, next to the package's own `AGENTS.md`. A layer that both import from the same checkout loads once. A package set up with another checkout reads both, which the status reports.

The workspace folder gets no `CLAUDE.md`, since it would keep the `AGENTS.md` of every package from loading.

## Status

`snap/agents/setup/status.sh` reports at the start of a session, for the folder the session starts in:

- **Workspace folder** — the git status of every repository and the result of `setup.sh --check`, including each package that is not set up or whose local files are broken.
- **`snap/`** — that it is set up through its committed files, and whether the checkout is behind its remote.
- **Not enabled** — `AGENTS.md` has no import of `.snap/`.
- **Not set up here** — `AGENTS.md` imports `.snap/`, but the clone or worktree has no `.snap/`.
- **Enabled** — the path of the checkout, whether it is behind its remote, the approval of the import and any broken local files: a dangling link, links into different checkouts, a missing or extra link of a skill, a missing hook, a file that keeps `AGENTS.md` from loading, or a `.snap/` that points to another checkout than the workspace `AGENTS.md`.

It fetches the checkout with a timeout and never pulls. It changes no file. Where the checkout moved, the hook reports the path of the status script it expected.

## Behavior of Claude Code

The setup relies on this behavior of Claude Code, tested with version 2.1.353 or stated by its documentation:

- `AGENTS.md` loads only where no `CLAUDE.md`, `CLAUDE.local.md` or `.claude/CLAUDE.md` exists in the folder of the session or a parent folder, apart from `~/.claude/CLAUDE.md`, unless such a file imports `@AGENTS.md`. `AGENTS.local.md` does not load.
- The `AGENTS.md` of a parent folder and of the repository both load. A file both import loads once.
- An `@` import outside the repository needs the one-time approval, also through a link, since Claude Code resolves the link first. An import that stays in the folder of the session needs none, also where that folder is no repository. A missing import is skipped.
- The committed `AGENTS.md` and `CLAUDE.md` of the main worktree do not reach a worktree. An `AGENTS.md` of a parent folder above the main worktree does.
- `.claude/skills` as a link to a folder of skills is found, also in a folder that is no repository, and so is a link for each skill inside a regular `.claude/skills/`. A link to a folder of skills inside `.claude/skills/` is not.
- A skill of `~/.claude/skills/` wins over a project skill of the same name. A skill of a folder added with `--add-dir` runs under a prefixed name next to it.
- A hook in `.claude/settings.local.json` runs also in a subfolder and in every worktree of the repository. A hook in `.claude/settings.json` does not run in a subfolder.
- A `SessionStart` hook receives `cwd` of the session in its input, and its `additionalContext` arrives in full up to about 10,000 characters.

## Setting up a machine

Clone the packages next to `snap/` in a shared workspace folder and run, from the main checkout:

```sh
$ snap/agents/setup.sh
```

- Creates the links of `~/.claude/` and the files of the workspace folder, and sets up every package of the suite in the workspace folder with this checkout.
- Replaces a file it owns whatever it holds. A regular `~/.claude/CLAUDE.md` or `.claude/settings.json` of the workspace folder can hold content of the user, so it is reported instead.
- `--check` reports what differs from the expected setup without changing anything.

A change to a skill, an instruction or the pipeline in a checkout reaches the next session of every project set up with it, without a re-run. A skill that is added or removed is reported by the status, and running `snap-setup` again in each enabled project brings it in step. `setup.sh` does this for every package.

To enable another project, run `/snap-setup` in a session there.

## Package context

The content of each package `AGENTS.md` below the committed lines is maintained with the `agents-md` part of the `snap-check-docs` skill. Its lines are checked by `snap-suite-check`.
