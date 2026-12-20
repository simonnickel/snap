# Plan Findings: Agent Setup per Project

## Review 1

- **Found**: 4
- **Resolved**: The documentation of Claude Code the plan relies on has a research file of its own, a worktree created by `snap-pipeline-branch` has a check, `snap-setup` in a worktree enables the worktree itself, and the Approach states that Execution starts no session to test the setup.

### 1.1 The research from the documentation of Claude Code is recorded in the plan, without a method

- **Kind**: misplaced
- **Location**: `## Approach`, the bullet on the documentation of Claude Code at code.claude.com
- **Problem**: Two points of behavior come from the documentation of Claude Code: a skill of `~/.claude/skills/` wins over a project skill of the same name, and a skill of a folder passed with `--add-dir` runs under a prefixed name when a project skill has the same name. Both are load-bearing: the order of the steps after the merge in `### Who changes the machine and the packages?` and the choice of `--add-dir` in `### How does the session of a run reach the main checkout?` rely on them. `### Research` of `pipeline-overview.md` asks for research a stage builds on to go into a file of its own in the folder of the item, stating how the results were found. The plan states them inline and names the pages only as "the pages on skills, hooks and permissions", so they cannot be checked or repeated. `claude-code-loading.md` records only that a folder of skills passed with `--add-dir` is found, not the prefix.
- **Suggestion**: Record the points in a research file in the folder of the item, such as `claude-code-docs.md`, with the URLs of the pages, the date or version read and the statement each point rests on, or test them and add them to `claude-code-loading.md`. Reference the file from `## Approach` instead of stating the results.
- **Resolution**: fixed with the first option. `claude-code-docs.md` records the points with the pages, the date and the statements they rest on, including what the pages do not state. `## Approach`, step 11 and the two decisions reference it.

### 1.2 The setup of a worktree by snap-pipeline-branch has no verification

- **Kind**: uncovered requirement
- **Location**: step 9 and `## Verification`
- **Problem**: The scenario **Worktree of another project** states that a session in a worktree that `snap-pipeline-branch` creates for an enabled project is enabled. Step 9 covers it, but no check of `## Verification` does: `setup-project.sh` is verified only in a worktree made with `git worktree add`, and the checks left to the user name no worktree of another project. Neither covers that `snap-pipeline-branch` calls the script with `--keep-approval` and the checkout its skill folder resolves to, nor that it leaves a worktree of `snap/` and of a project that is not enabled unchanged.
- **Suggestion**: Add a check, such as one left to the user at the handover: `snap-pipeline-branch` in an enabled project creates a worktree with `.snap/` and the links of the skills into the checkout of the session, keeps a declined approval, and a new session in that worktree shows the status as enabled. Add that a worktree of `snap/` and of a project that is not enabled gets no local files.
- **Resolution**: fixed as suggested, with a check left to the user at the handover, since `snap-pipeline-branch` runs only in a session.

### 1.3 Running snap-setup in a worktree of a project that is not enabled leaves the worktree not enabled

- **Kind**: correctness
- **Location**: step 2, **Worktree**
- **Problem**: In a worktree, the script adds no lines to its `AGENTS.md` and sets up the main worktree first where it is not set up. In a project that is not enabled yet, setting up the main worktree adds the lines to the `AGENTS.md` of the main worktree. The worktree the user runs `snap-setup` in gets `.snap/` and the links of the skills, but its `AGENTS.md` has no import of `.snap/`, so its state stays **Not enabled**, while an uncommitted change appears in a main worktree the user is not working in. The scenario **Enabling a project** and `### Global` of `1-task.md` state that `snap-setup` enables the project it runs in, without excluding a worktree.
- **Suggestion**: In a worktree whose `AGENTS.md` imports nothing from `.snap/`, add the lines to the `AGENTS.md` of the worktree, so the change is committed on its branch, and set up only the local files of the main worktree. Alternatively, report that a project is enabled from its main worktree and change nothing.
- **Doubt**: Enabling a project from a worktree is rare, so stating the limit in `## Out of scope` may be enough.
- **Resolution**: fixed with the first option, recorded in `### Where does snap-setup add the lines when it runs in a worktree?`. Step 2 and its check in `## Verification` follow.

### 1.4 The statement that no Claude Code session runs in the item is open to misreading

- **Kind**: wording
- **Location**: `## Approach`, the last bullet
- **Problem**: "No Claude Code session runs in this item before the merge" reads as if the item were worked on without Claude Code, while every stage runs in a Claude Code session. The intended meaning, from the rest of the bullet and `## Verification`, is that the Execution stage starts no session to test the setup, since a session writes to `~/.claude.json` and the setup exists on the machine only after `setup.sh` runs from the main checkout.
- **Suggestion**: State that the Execution stage starts no Claude Code session to test the setup.
- **Doubt**: The rest of the bullet makes the meaning clear enough for most readers.
- **Resolution**: fixed as suggested.

## Review 2

- **Scope**: The changes of the resolve of review 1 and how they fit the rest of the Plan.
- **Found**: 1
- **Resolved**: The reason for `--add-dir` claims only what the research states and leaves the skills the model picks to the check at the handover.

### 2.1 The reason for --add-dir claims more than the research states

- **Kind**: weak reason
- **Location**: `### How does the session of a run reach the main checkout?` of `## Decisions`, and `## Skills of the same name` of [claude-code-docs.md](claude-code-docs.md)
- **Problem**: The reason states that `/snap-pipeline` "and the skills it invokes by name" are those of the commit under test, "as `## Skills of the same name` of claude-code-docs.md states". The research states only which skill `/name` runs, and records that the page does not state how the model chooses between the skills it lists. The skills that `snap-pipeline` invokes are chosen by the model through the Skill tool, so the research backs only the first half of the claim. A run could then read a skill of the main checkout under its prefixed name, which is what the experiment run must avoid.
- **Suggestion**: Limit the reason to what the research states: `/snap-pipeline` runs the skill of the run's worktree. State that which skill the model picks among skills of the same name is not documented, and that the check of the transcript at the handover covers it.
- **Resolution**: fixed as suggested. The reason also states why `additionalDirectories` is no safer choice, and the check of the transcript at the handover names the skills the run invoked.

## Review 3

- **Found**: 3
- **Resolved**: The removal of the copied skills has a check at the handover, the checkout `setup.sh` passes for a package is a recorded decision, and `snap-pipeline-branch` decides from the `AGENTS.md` of the new worktree, so the lines never reach the item's change.

### 3.1 The removal of the copied skills has no verification

- **Kind**: uncovered requirement
- **Location**: step 12 and `## Verification`
- **Problem**: `## Requirements` of [1-task.md](1-task.md) asks that the old setup is removed from this machine once: the copied `snap-*` skills in the skill folders of Claude Code, Claude in Xcode, Codex CLI and Codex in Xcode. It also asks that only Claude Code gets the skills. Step 12 covers the removal with a command the handover gives, but no check of `## Verification` confirms it. The checks of `setup.sh` only state that it leaves the old copies untouched, and the checks left to the user name no skill folder. Since `setup.sh --check` and the status describe only the final state, nothing reports a copy that is left behind, and a copy in `~/.claude/skills/` wins over the links of a project, as `### Who changes the machine and the packages?` states.
- **Suggestion**: Add a check left to the user at the handover, after the steps of step 12: none of the four skill folders holds a `snap-*` skill other than the link `~/.claude/skills/snap-setup`.
- **Resolution**: fixed as suggested, with a second part: `/snap-pipeline` in an enabled project runs the skill of its link, which a copy left behind would shadow.

### 3.2 The checkout setup.sh passes for each package is not recorded as a decision

- **Kind**: missing decision
- **Location**: step 6, the bullet on the packages, and step 2, **Checkout**
- **Problem**: Step 2 keeps the checkout of the existing links of `.snap/` where they resolve, unless `--checkout` is given, as **The project** of `### Enabling a project` in [1-task.md](1-task.md) describes. Step 6 sets up every package "with the checkout `setup.sh` runs from", so a run of `setup.sh` from another checkout, such as a worktree of `snap/`, points every package to that checkout, also one the user set up with another checkout on purpose. The Task does not state which checkout `setup.sh` uses for a package. Keeping the checkout of each package is an option someone else could reasonably choose, and choosing the checkout of `setup.sh` has a reason worth recording: the workspace `AGENTS.md` imports from the checkout `setup.sh` runs from, and a package with another checkout reads both, which the status reports as broken.
- **Suggestion**: Record the question, such as `### Which checkout does setup.sh pass for a package?`, with the options of the checkout `setup.sh` runs from and the checkout the package already points to, and the reason for the choice.
- **Resolution**: fixed as suggested, recorded in `### Which checkout does setup.sh pass for a package?`, with the checkout `setup.sh` runs from. Step 6 names the `--checkout` it passes.

### 3.3 snap-pipeline-branch can add the lines of AGENTS.md to the item's branch

- **Kind**: correctness
- **Location**: step 9, and step 2, **Worktree**
- **Problem**: Step 9 sets up the new worktree where the `AGENTS.md` of the main worktree imports from `.snap/`. The worktree holds the `AGENTS.md` of the start branch, not of the working tree of the main worktree. Where the user ran `snap-setup` in the main worktree and has not committed the lines yet, the `AGENTS.md` of the worktree imports nothing from `.snap/`, so the script adds the lines there, as step 2 does for a worktree. The change then lies uncommitted in the item's worktree and becomes part of the item's change, which every later stage and its review sees, without being part of the item.
- **Suggestion**: Let step 9 test the `AGENTS.md` of the new worktree instead of the main worktree, so a branch without the lines gets no local files, or let the script add no lines when `snap-pipeline-branch` calls it, such as with an option.
- **Doubt**: It needs a project that is enabled but not committed when a pipeline run starts, and the report of `snap-setup` tells the user to commit the lines.
- **Resolution**: fixed with the first option. Step 9 tests the `AGENTS.md` of the new worktree, so a start branch without the committed lines gets no local files, and the check of `snap-pipeline-branch` in `## Verification` covers the case.

## Review 4

- **Scope**: The changes of the resolve of review 3 and how they fit the rest of the Plan.
- **Found**: 1
- **Resolved**: The decision on the checkout of `setup.sh` moved from step 2 into `## Decisions`, and the hook bullet of step 2 is whole again.

### 4.1 The decision on the checkout of setup.sh is inserted into step 2 and splits its hook bullet

- **Kind**: misplaced
- **Location**: step 2, **Main worktree**, the bullet on the status hook, and `## Decisions`
- **Problem**: The resolve of 3.2 put the options, the choice and the reason of the new decision into the middle of the bullet of step 2 that adds the status hook, inside the reference to `### When is the hook of a project already there?`. The bullet now ends with "as decided in `### Which checkout does setup.sh pass for a package?", followed by the decision without its heading, and the rest of the bullet continues as a line that starts with `### When is the hook of a project already there?`, which renders as a heading. `## Decisions` has no `### Which checkout does setup.sh pass for a package?`, so the references of step 6 and of the resolution of 3.2 point to nothing, the hook bullet references the wrong decision, and **Worktree** and the rest of step 2 now read as part of a section named after another decision.
- **Suggestion**: Restore the hook bullet of step 2 with its reference to `### When is the hook of a project already there?`, and move the decision under its own heading `### Which checkout does setup.sh pass for a package?` into `## Decisions`, such as after `### Which repositories does setup.sh set up?`.
- **Resolution**: fixed as suggested. The hook bullet of step 2 is restored, and the decision stands under its own heading in `## Decisions`, after `### Which repositories does setup.sh set up?`.
