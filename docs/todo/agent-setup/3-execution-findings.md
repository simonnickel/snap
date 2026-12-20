# Execution Findings: Agent Setup per Project

## Review 1

- **Found**: 2
- **Resolved**: `setup.sh --check` reports only the problems of an enabled package, and `setup-project.sh` reports a declined approval it keeps instead of promising a dialog.

### 1.1 setup.sh --check reports the state line of a broken package as a problem

- **Kind**: correctness
- **Location**: `agents/setup.sh`, `# MARK: - Packages`, the `case` that filters the output of `setup-project.sh --check`
- **Problem**: For a package whose local files are broken, the loop turns every line other than `State:`, `Checkout:` and `✓` lines into a problem. In the state **Enabled**, `--check` also prints the informational line `SNAP is enabled for this project, with the checkout <path>.`, so `setup.sh --check` reports `✗ snap-core: SNAP is enabled for this project, with the checkout …` next to the real problem and counts it. The workspace status takes every `✗` line of `setup.sh --check`, so a session in the workspace folder shows this line as a problem of the agent setup. Reproduced in a temp workspace by adding a skill folder to the checkout, and by setting up `snap-style` with `--checkout` of a second clone: each broken package got the extra line.
- **Suggestion**: Pass on only the lines of `--check` that start with `✗`, and keep the other lines for the states **Not enabled** and **Not set up here**, such as by forwarding a non-`✗` line only when the state is not `enabled`. Alternatively, mark the informational lines of `--check` so the callers can leave them out.
- **Resolution**: fixed with the first option. In the state **Enabled**, only the lines marked `✗` become problems. In the other states, every line does, since the state itself is the problem.

### 1.2 setup-project.sh with --keep-approval promises an approval dialog that a declined answer suppresses

- **Kind**: correctness
- **Location**: `agents/setup/snap-setup/scripts/setup-project.sh`, `# MARK: - Main`, the report after `reset_approval`
- **Problem**: After a change, the script prints that the next session asks "Allow external CLAUDE.md file imports?" whenever the import is not approved. With `--keep-approval` and a declined answer in `~/.claude.json`, the answer is not reset, so Claude Code does not ask again and the next session loads the skills without the instructions. `snap-pipeline-branch` runs the script with `--keep-approval` and reports what it printed, so it tells the user to expect a dialog that does not appear. Reproduced in a temp folder: a worktree of an enabled package with a declined entry of its main worktree, set up with `--keep-approval`, printed the line, and the status then reported the declined approval.
- **Suggestion**: Print the line only where the approval is not declined after `reset_approval`, and otherwise report that the import was declined earlier and that `/snap-setup` lets the next session ask again.
- **Resolution**: fixed as suggested. Where the answer stays declined, the script reports it as a problem, since the session then misses the instructions, so `snap-pipeline-branch` passes it on.

## Review 2

- **Scope**: the changes of the resolve of 1.1 and 1.2 and how they fit the rest of the change
- **Found**: nothing

## Review 3

- **Found**: 1
- **Resolved**: The verification records the entry of `~/.claude.json` that is not answered yet.

### 3.1 The verification does not report the entry of ~/.claude.json that is not answered yet

- **Kind**: failed verification
- **Location**: `### setup-project.sh` of `## Verification` in [3-execution.md](3-execution.md), the bullet on the reset of `~/.claude.json`
- **Problem**: The check of the plan's `## Verification` states that `setup-project.sh` "leaves an approved one, one not answered yet and every other key unchanged". The bullet of `3-execution.md` reports an approved entry, a trusted entry without the keys and every other key, but no entry that is not answered yet, with both keys `false`. So the record does not show that this case of the check was done.
- **Suggestion**: Run the case, with an entry whose `hasClaudeMdExternalIncludesApproved` and `hasClaudeMdExternalIncludesWarningShown` are both `false`, and add its result to the bullet.
- **Doubt**: `reset_approval` selects only an entry whose `hasClaudeMdExternalIncludesWarningShown` is `true`, so the case passes by reading the code, and the gap is only in the record.
- **Resolution**: fixed as suggested. The doubt holds for the code, but running the case cost one command, so the record now shows it: the file stayed identical byte for byte.

## Review 4

- **Scope**: the changes of the resolve of 3.1 and how they fit the rest of the change
- **Found**: nothing

## Review 5

- **Found**: 1
- **Resolved**: The last paragraph of the docstring of `experiment.py` wraps at 120 characters like the rest.

### 5.1 A line of the docstring of experiment.py breaks its wrapping

- **Kind**: maintainability
- **Location**: `agents/skills/snap-pipeline-experiment/scripts/experiment.py`, docstring, the paragraph that starts with "An experiment ends with a `compare`"
- **Problem**: The change appended "including the worktrees the runs started in." to a line of the docstring without rewrapping the paragraph, so the line has 162 characters, while the rest of the docstring wraps at 120. The paragraph reads unevenly in an editor and in `--help`-like views of the docstring.
- **Suggestion**: Rewrap the paragraph at 120 characters.
- **Doubt**: No convention covers the line length of Python, and the code of the file already has lines longer than 120, so it is only a matter of reading.
- **Resolution**: fixed as suggested. The doubt holds, but the rest of the docstring wraps at 120, so the fix keeps it consistent at no cost.

## Review 6

- **Scope**: the changes of the resolve of 5.1 and how they fit the rest of the change
- **Found**: nothing
