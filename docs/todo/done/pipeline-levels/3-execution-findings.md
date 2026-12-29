# Execution Findings: Pipeline Levels

## Review 1

- **Found**: 3 findings
- **Resolved**: The script treats a level file that cannot be read like a level that does not exist, and leaves out a `--set` without an argument, so a stage keeps its limit and its overrides. The documentation states which level applies after a `--level` that cannot be used.

### 1.1 A level file that cannot be read is kept and then fails every stage

- **Kind**: correctness
- **Location**: `agents/skills/snap-pipeline-stage/scripts/step-values.py`, `run` and `read_level`, and `agents/workflow/pipeline/step-values.md`, `## Values that cannot be used`
- **Problem**: Changing and adding levels by editing files is a documented use, but a level file that is no valid JSON or lacks a stage is not handled. `--keep --level <name>` only checks that the file exists, writes the level to the item and then fails with a traceback when it reads the level (tried with a `broken.json` that holds `{`: the item's file has `"level": "broken"` afterward).
  - The call that `snap-pipeline` falls back to, the script without `--keep`, reads the same level and fails as well, so there is no printed level to continue with.
  - Every stage then runs with the limit 3 of `snap-refinement-loop` and without parameters, so the overrides of the item and the `--set` of a stage are lost too. `metrics.md` still lists the level as the configuration.
  - `## Values that cannot be used` covers a level that does not exist and an unreadable file of the item, but not this case.
  - It is rare, since `step-values-test.py` finds such a file when it is run after the change, as documented.
- **Suggestion**: Read the given level before keeping it, so the call fails and keeps nothing. Treat a kept level that cannot be read like one that does not exist, with a note, and add the case to the documentation and the tests. A broken `standard` has no level to fall back to, so document that a stage then runs with the default limit and without parameters.
- **Resolution**: Fixed as suggested, also for a level file with another structure, such as one that lacks a stage.

### 1.2 The documentation leaves out the kept level when `--level` does not exist

- **Kind**: contradictions
- **Location**: `agents/workflow/pipeline/step-values.md`, `## Values that cannot be used`, "A level that does not exist"
- **Problem**: It says that the level "counts as none, so a run asks for the level or uses `standard`". By the order in `## Level` of `agents/skills/snap-pipeline/SKILL.md`, a given level that does not exist is skipped and the level kept with the item applies next. A run of an item with `basic` that is resumed with `--level foo` therefore continues with `basic`, without asking and without `standard`. The statement holds only for an item without a usable kept level. Trial run 4 used an item without a kept level, so it did not show this.
- **Suggestion**: Separate the two cases: with a `--level` that does not exist, the level kept with the item applies if there is one. Otherwise, and for a kept level that does not exist, the run asks or uses `standard`.
- **Resolution**: Fixed as suggested, together with 1.1 in the same bullet.

### 1.3 A `--set` without any argument still fails the whole call

- **Kind**: correctness
- **Location**: `agents/skills/snap-pipeline-stage/scripts/step-values.py`, `run`, the option `--set`
- **Problem**: The plan says that a `--set` that has no value is left out with a note, so a stage keeps its level and its limit. This holds for `--set work.model`, but a bare `--set` at the end of the arguments or before another option fails in `argparse` with "expected one argument" and prints no level (tried with `--stage plan --set`). A stage that passes it on runs with the default limit and without parameters.
- **Suggestion**: Accept a missing argument, such as with `nargs="?"` and an empty string as `const`, so `add_values` leaves it out with a note, and add the case to the tests.
- **Doubt**: The skill passes each `--set` on itself, and an agent probably leaves out an empty one. The error message is also clear enough to call the script again without it.
- **Resolution**: Fixed as suggested. The doubt holds in that it is unlikely, but the fix is a single option of `argparse` and the plan asks for it.

## Review 2

- **Scope**: the changes of the resolve of review 1 to the change and the document and how they fit the rest of it
- **Found**: nothing

## Review 3

- **Found**: 1 finding
- **Resolved**: The test of the committed levels reads only the files the script counts as levels.

### 3.1 The test of the committed levels fails on a file that is no level

- **Kind**: correctness
- **Location**: `agents/skills/snap-pipeline-stage/scripts/step-values-test.py`, `test_committed_levels`, `names = os.listdir(folder)`
- **Problem**: The test reads every entry of `agents/workflow/pipeline/levels/` as JSON, while `level_names` in `step-values.py` counts only files that end in `.json`. A `.DS_Store`, which Finder can create when the folder is opened, makes the test fail with a `JSONDecodeError`, although the script and all levels work (tried in a copy with an empty `.DS_Store`). The file is ignored by Git, so `git status` does not point to it. `step-values.md` tells the user to run this test after changing or adding a level, so the failure looks like a mistake in the level.
- **Suggestion**: Test only the levels the script finds, such as with `level_names` and `LEVELS` patched to the folder.
- **Doubt**: The failing subtest names the file, so the cause is quick to find, and it affects only the test.
- **Resolution**: Fixed as suggested. The doubt does not outweigh the small fix, since the documentation asks the user to run this test.

## Review 4

- **Scope**: the changes of the resolve of review 3 to the change and the document and how they fit the rest of it
- **Found**: nothing

## Review 5

- **Found**: nothing
