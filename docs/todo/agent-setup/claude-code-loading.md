# Claude Code Loading

What Claude Code 2.1.353 loads into a session, from where and under which conditions, as far as it matters for the setup of [agent-setup](1-task.md).

## Method

- Each case ran as a headless session, `claude -p`, in a git repository in a system temp folder, unless the case names a folder that is no repository, which was a plain folder there. It asked the session to quote a token that only the file under test contains, or to list the skills it has. `## Plugins` and `## Reading instead of loading` describe their own setup.
- The sessions ran with a clean environment, `env -i HOME="$HOME" PATH="$PATH" USER="$USER" TERM=xterm`.
- A session started inside the scratchpad folder of another Claude Code session, below `/private/tmp/claude-501/`, loads no instruction file, not even a plain `CLAUDE.md`, also with a clean environment.
- A session that inherits the environment of another Claude Code session, such as `CLAUDE_CODE_CHILD_SESSION`, loads its instruction files when it starts in a system temp folder.
- A headless session cannot answer an approval dialog, so the cases show what loads without an approval, except where `hasClaudeMdExternalIncludesApproved` was set in `~/.claude.json` for the test repository.

## Instructions

| Case | Loaded |
|---|---|
| `CLAUDE.md` or `AGENTS.md` in the repository | Yes |
| `CLAUDE.local.md`, `.claude/CLAUDE.md` or `.claude/rules/*.md` in the repository | Yes |
| `.claude/rules/*.md` for a session started in a subfolder, such as `.worktrees/x` | Yes |
| `CLAUDE.md` or `AGENTS.md` in a parent folder above the repository | Yes, with its imports of files inside the repository. An `AGENTS.md` only where no instruction file keeps it out, as the rows below show |
| An `@` import of a file inside the repository | Yes |
| An `@` import of a file outside the repository, from a file in the repository or in a parent folder | No |
| An `@` import through a link inside the repository that points outside, such as `@.claude/snap/agents/AGENTS-global.md` | No |
| `.claude/rules` as a link to a folder, or a link to a file inside `.claude/rules` | No |
| An `@` import of a missing file | Skipped, the rest of the file loads |
| `.claude/CLAUDE.md` or `CLAUDE.local.md` in a parent folder above the repository | Yes, for a session in the parent folder and in the repository |
| The same file imported by `AGENTS.md` of a parent folder and by `CLAUDE.local.md` of the repository | Once, as the session counted it |
| `AGENTS.md` next to a `CLAUDE.md`, `CLAUDE.local.md` or `.claude/CLAUDE.md` in the same folder | Not loaded |
| `AGENTS.md` of the repository below a `CLAUDE.md` of a parent folder | Not loaded |
| `AGENTS.md` of a parent folder above a repository with `CLAUDE.local.md` | Not loaded |
| `AGENTS.md` imported by `CLAUDE.local.md` with `@AGENTS.md` | Loaded |
| `AGENTS.md` of a parent folder above a repository with a committed `CLAUDE.md` | Not loaded |
| `AGENTS.md` of a parent folder above a repository with an `AGENTS.md` of its own | Both load, with their imports, also for a session in a subfolder |
| The same file imported by `AGENTS.md` of a parent folder and, through a link, by `AGENTS.md` of the repository | Once |
| A committed `AGENTS.md` that imports `@.snap/AGENTS-global.md`, where `.snap/` is a local folder of links to files outside the repository, with the approval stored | Loaded, with the imports of the linked file, also for a session in a subfolder |
| The same without the approval | The text of `AGENTS.md` loads, the imports do not |
| The same in a worktree with a `.snap/` of its own | Loaded |
| The same in a worktree without a `.snap/` | The text of `AGENTS.md` loads, the imports are skipped |
| `AGENTS.local.md` next to `AGENTS.md` | Not loaded |
| An `@` import of a file inside the repository, for a session started in a subfolder that does not contain the file | Not loaded without approval. Loaded once the approval is stored for the repository |

- `AGENTS.md` is only a fallback: no `AGENTS.md` loads once a `CLAUDE.md`, `CLAUDE.local.md` or `.claude/CLAUDE.md` exists in the folder of the session or a parent folder. `~/.claude/CLAUDE.md` does not count.
- An import outside the repository needs a one-time approval per project, stored in `~/.claude.json` as `hasClaudeMdExternalIncludesApproved` of the project.
- An interactive session asks for it after the dialog to trust the folder, with the dialog "Allow external CLAUDE.md file imports?", which lists the imported files and selects "No, disable external imports". Tested with `expect`.
- Once the folder is trusted and before the dialog is answered, both keys exist with `false`.
- Declining stores `hasClaudeMdExternalIncludesWarningShown` as `true` and `hasClaudeMdExternalIncludesApproved` as `false`. The next session does not ask again and leaves the import out.
- An approval stored for the root of the repository also holds for a session started in a subfolder of it.
- A reset of `hasClaudeMdExternalIncludesApproved` and `hasClaudeMdExternalIncludesWarningShown` that a command run by a session of the same project makes in `~/.claude.json` survives the end of that session. Tested with a headless session, and with an interactive one driven by `expect` that ran the command with `!` and ended with `/exit`.
- Claude Code resolves a link before it decides whether an import is outside the repository.
- An import counts as inside when it stays in the folder the session started in, even if that folder is no repository. Seen in an interactive session started in the workspace folder, which loads `@snap/agents/AGENTS-shared.md` while `hasClaudeMdExternalIncludesApproved` is `false` for it.
- `~/.claude/CLAUDE.md` loads its imports from anywhere, as the current setup shows.

## Skills

| Case | Found |
|---|---|
| `.claude/skills` of the repository as a link to a folder of skills | Yes |
| The same for a session started in a subfolder, such as `.worktrees/x` | Yes |
| `.claude/skills` as a link in a parent folder above the repository | No |
| `.claude/skills` as a link in a folder that is no repository, for a session started in it | Yes |
| `.claude/skills` as a dangling link | Ignored, no error |
| A link to a skill folder in `~/.claude/skills` | Yes |
| A link to a skill folder inside a regular `.claude/skills/` of the repository, next to a skill the repository holds itself | Yes, both are found |
| A link to a folder of skills inside `.claude/skills/`, such as `.claude/skills/snap` | No |
| A folder of skills passed with `--add-dir`, as `<folder>/.claude/skills` | Yes |
| The same folder in `permissions.additionalDirectories` of a committed `.claude/settings.json` | No, also in a trusted folder. In a folder that is not trusted, the entry is ignored with a warning |

- A skill with `disable-model-invocation: true` in its frontmatter runs when the user types its name, such as `/name`, also in a headless prompt. The Skill tool refuses it, also when another skill invokes it, so a skill that other skills invoke cannot have it.

## Worktrees

Tested with a real worktree, created with `git worktree add` under `.worktrees/` of the main worktree, and a committed file that differs between the two branches. The cases that name a worktree outside the main worktree used one created in a separate temp folder.

| Case | Result |
|---|---|
| `CLAUDE.local.md` with text and an import inside the repository, only in the main worktree, for a session in the worktree | The text loads, the import does not |
| `.claude/skills` as a link, only in the main worktree, for a session in the worktree | Found, with the skills of the main worktree |
| `CLAUDE.local.md` only in the main worktree, for a session in a worktree outside the main worktree | Not loaded |
| `CLAUDE.local.md` of a worktree outside the main worktree with an import outside the repository, approved only for the main worktree | Loaded |
| A link for each skill, only in the main worktree, for a session in a worktree outside the main worktree | Found, with the skills of the main worktree |
| A link for each skill in both, pointing to different skills of the same name, for a session in a worktree outside the main worktree | Only the worktree's own |
| `CLAUDE.local.md` and `.claude/skills` in the worktree as well, without an approval | The worktree's own import and skills, without those of the main worktree |
| `CLAUDE.local.md` with text and an import outside the repository in both, pointing to different folders, with the approval stored | Both files load with their imports, the one of the main worktree and the one of the worktree |
| `git status` in the worktree, with both files listed in `.git/info/exclude` | Clean, since `.git/info/exclude` holds for every worktree of the repository |
| `CLAUDE.local.md` of the worktree with an import outside the repository, approved only for the main worktree | Loaded |

- The `CLAUDE.local.md` of the main worktree reaches a worktree under `.worktrees/`, also one with a `CLAUDE.local.md` of its own. Its import points outside the worktree, so it is skipped unless the import is approved, and once approved it loads next to the worktree's own.
- The committed `AGENTS.md` of the main worktree does not reach a worktree, even one without an `AGENTS.md` of its own. An `AGENTS.md` of a parent folder above the main worktree, such as the workspace folder, does.
- With a committed `CLAUDE.md` that imports files of its repository, a worktree loads the files of its own branch, not those of the main worktree, and no `AGENTS.md` of a parent folder. The committed `CLAUDE.md` of the main worktree does not reach the worktree, also while the approval of external imports is stored for the repository.
- A worktree without its own local files gets the skills of the main worktree where the project commits no `.claude/skills/`: below the main worktree for a link of the whole folder and for a link for each skill, outside it for a link for each skill. Below the main worktree, it gets its instructions only where the import of the main worktree is approved. Outside it, it gets none.
- A worktree with links for each skill of its own gets only those, also where the main worktree has links for each skill.
- With a committed `.claude/skills/` that holds a skill of the project, a link for each skill only in the main worktree does not reach a worktree, which gets only the committed skill. With links of its own, the worktree gets only those, next to the committed skill.
- The approval of imports outside the repository holds for every worktree of the repository, so a new worktree does not ask again. It is stored only in the entry of the main worktree: a headless session in a worktree below or outside the main worktree added no entry of its own to `~/.claude.json`. Without an approval, the same import is not loaded in the main worktree either.
- The tests with `.worktrees/x` in the sections above used a plain subfolder, not a worktree.

## Hooks

Tested with a `SessionStart` hook in a settings file passed with `--settings`, unless the case names another place.

| Case | Result |
|---|---|
| The hook prints `additionalContext` | The session receives it and follows it |
| The hook searches the folder of the session and its parents for a marker, such as `.claude/snap` | Works for a session started in `.worktrees/x` |
| `additionalContext` of 9,000 characters | Arrives in full |
| `additionalContext` of 10,500 characters or more | Cut to a preview of about 2 KB |
| Four hooks with 9,000 characters each | All arrive in full |
| The hook in `.claude/settings.local.json` of the repository, listed in `.git/info/exclude` | Runs |
| The same for a session in a worktree without a `.claude/settings.local.json` of its own | Runs, with the hook of the main worktree |
| A session in a worktree with a `.claude/settings.local.json` of its own | Both hooks run, the one of the main worktree and the one of the worktree |
| A session in a subfolder of that worktree | Only the hook of the main worktree runs |
| The hook in `.claude/settings.local.json` of the main worktree, for a session in a worktree outside the main worktree | Runs |
| A hook in the committed `.claude/settings.json`, for a session in a worktree, which has the file as well | Only the hook of the worktree runs |
| A hook in `.claude/settings.json`, for a session in a subfolder of the repository or of a worktree | Does not run |
| A hook in `.claude/settings.local.json`, for a session in a subfolder of the repository | Runs |

- `@` imports do not resolve in hook output.
- The global and the suite layer are about 35,000 characters together. The largest single file, `documentation.md`, has about 5,500.

## Plugins

Tested with a marketplace in a local folder, added with `claude plugin marketplace add ./.snap --scope project`, where `.snap` is a link to the folder, and a plugin installed with `claude plugin install --scope project`.

| Case | Result |
|---|---|
| The commands write `extraKnownMarketplaces` and `enabledPlugins` into `.claude/settings.json` | Yes, with the absolute path of the marketplace |
| The plugin's skills | Found, named with the plugin as prefix, such as `zz-snap:zz-snap-a` |
| A change to a skill or a new skill in the folder, without an update | Found right away, though the cache in `~/.claude/plugins/cache/` keeps the old copy |
| The path in `.claude/settings.json` changed to `./.snap` by hand | Found in the root and in a worktree, not for a session in a subfolder |
| A worktree or a fresh clone whose own `.snap` points to another folder | Loads the skills of the folder recorded for the marketplace, not its own |
| The `.snap` of the main worktree removed | The fresh clone loses the skills as well |

- A marketplace is recorded once per user, by its name and with an absolute path, in `~/.claude/plugins/known_marketplaces.json`, and the installation in `~/.claude/plugins/installed_plugins.json`. So every project of the machine reads a plugin from one folder.
- A hook of a plugin was not tested.

## Reading instead of loading

Tested with a check passed with `--append-system-prompt`, telling the session to read the files that a `.snap` file of the project lists, and the files they import, with the Read tool.

| Case | Result |
|---|---|
| Small test layers, with the prompts "Say hi.", a sum and a bug in a script | Followed in 12 of 12 sessions |
| A nested `@` import in a test layer | Read in 3 of 3 sessions |
| A subagent told by the session to do the same check | Read in 3 of 3 sessions |
| Copies of the real global and suite layer, 21 files with about 36,000 characters | Read in full in 0 of 3 sessions, 2 or 5 of the 21 files, while `~/.claude/CLAUDE.md` of the machine loaded the same files under the same names. One session still stated that it had read everything |
| The same copies with every file renamed | Read in full in 3 of 3 sessions, with 23 turns and about 24 seconds each, against 1 turn and 2 seconds without the check, and about 35 % more cost |

- A session skips files it believes it already knows, without a sign, so reading depends on the model.

## Options of the command line

From `claude --help`:

- `--plugin-dir <path>` loads a plugin from a folder for one session.
- `claude plugin install -s project` enables a plugin for a project.
- `--bare` skips the discovery of `CLAUDE.md` and hooks, but never reads the keychain, so it needs an API key instead of the login of the user.
- `--add-dir` gives a session access to more folders. Tested: a session started outside a repository with `--add-dir` to it loads none of its instruction files.
