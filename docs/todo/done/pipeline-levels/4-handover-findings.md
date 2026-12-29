# Handover Findings: Pipeline Levels

## Review 1

- **Found**: 2 findings
- **Resolved**: The summary names both behaviors of the script that a test described differently before. The interactive check can be done before the merge.

### 1.1 The summary leaves out that a missing configuration now fails the script

- **Kind**: missing output
- **Location**: `4-handover.md`, `## Summary`, "Changed behavior"
- **Problem**: The summary has to name each behavior the change reverses that a test describes as intended. It names only the `--set` without a value. At the start commit, `test_missing_configuration` in `step-values-test.py` also expected the script to work without its configuration file and to apply and keep the `--set` values. The change removes this test. Without `levels/standard.json`, the script now fails with a `ValueError` for an item without another level (tried in a copy with `--stage plan --set work.effort=high`), so the stage runs without its parameters, including the `--set`, and with the default limit of `snap-refinement-loop`. `step-values.md` documents this, but the user does not learn from the handover that it was different before. It is rare, since the file is committed.
- **Suggestion**: Add it to "Changed behavior": the script worked without its configuration file, and now fails when the file of `standard` cannot be read where it applies.
- **Doubt**: The file is part of the repository and only missing after a mistake, so the user may not need to know.
- **Resolution**: Fixed as suggested, with what it means for a stage. The doubt does not outweigh it, since the definition of the stage asks for every reversed behavior.

### 1.2 The interactive check waits for the merge although it can be done before

- **Kind**: wrong effect
- **Location**: `4-handover.md`, `## Checks for the user`, "An interactive run without `--level`", "after the merge"
- **Problem**: The User Review is there to find problems before the change is merged, but this check, the only one of the behavior of the change, is placed after it. A problem with the question for the level would then already be on `main`, which every project uses. The step gives no reason for waiting. The reason is that a worktree of `snap/` reads the main worktree, but `docs/suite/agent-setup.md` describes a worktree that reads itself for trying out its own instructions, and the trial runs of the Execution used such a setup.
- **Suggestion**: Let the user do the check before the merge in a checkout of the branch that reads itself, with a link to that section, or state why it has to wait.
- **Doubt**: The setup takes extra steps, and the handover of `step-model-effort` placed its interactive check after the merge as well.
- **Resolution**: Fixed, with the first option: the check uses the worktree of the item, set up to read itself, and says what to clean up afterward. The extra steps are worth it, since a problem is then found before it reaches `main`.

## Review 2

- **Scope**: the changes of the resolve of review 1 to the handover and how they fit the rest of it
- **Found**: nothing
