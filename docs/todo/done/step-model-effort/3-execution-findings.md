# Execution Findings: Model and Effort per Step

## Review 1

- **Found**: 3
- **Resolved**: The script lets an environment variable count only with a value Claude Code accepts, which was tried out for all three variables and is documented and tested. Trying out the values is described in one skill.

### 1.1 An unknown value of an effort variable drops the configured effort

- **Kind**: correctness
- **Location**: `winning_variable` and `parameters` in `agents/skills/snap-pipeline-stage/scripts/step-values.py`, `### Environment variables` of `agents/workflow/pipeline/step-values.md` and `## Model and effort of subagents` of `docs/suite/claude-code-behavior.md`
- **Problem**: The script treats every non-empty value of `CLAUDE_CODE_EFFORT_LEVEL` as winning, but Claude Code ignores an unknown one. Tried out with 2.1.358 in a headless session on Haiku with `low`: with `CLAUDE_CODE_EFFORT_LEVEL=bogus`, `CLAUDE_EFFORT` stays `low`, the Agent tool keeps its parameter `effort` and a subagent started with `high` ran with `high`. With the same variable, `--set plan.work.effort=high` prints `plan work: none` and "CLAUDE_CODE_EFFORT_LEVEL wins over …", so the step runs with the effort of the session, and neither the trial nor the check notices it. `HIGH`, `auto` and `unset` do win: with each, the tool has no parameter `effort`. `CLAUDE_CODE_SUBAGENT_EFFORT` has the same condition in `parameters`: any non-empty value stops the script from passing the effort of the session to a step on another model. What Claude Code does with an unknown value there, for a subagent without an `effort`, was not tried out. This is rare, since it needs a misspelled variable.
- **Suggestion**: Let a variable count only with a value Claude Code accepts, ignoring case: the efforts, and for `CLAUDE_CODE_EFFORT_LEVEL` also `auto` and `unset`. Add a test for an unknown and an accepted value, and state the behavior in `claude-code-behavior.md`.
- **Doubt**: It needs a mistake in the user's own environment, the script prints a note that names the variable, and a list of accepted values has to follow Claude Code.
- **Resolution**: Fixed as suggested, and for `CLAUDE_CODE_SUBAGENT_MODEL_FORCE` as well, which also ignores an unknown value. Trying it out showed that Claude Code ignores an unknown value of `CLAUDE_CODE_SUBAGENT_EFFORT`, and there also `auto` and `unset`. The doubt does not outweigh the fix: the list has to follow Claude Code, but without it a step silently runs without its configured effort.

### 1.2 The values that turn `CLAUDE_CODE_SUBAGENT_MODEL_FORCE` off are only tested for `0`

- **Kind**: untested part
- **Location**: `winning_variable` in `agents/skills/snap-pipeline-stage/scripts/step-values.py` and `test_variable_wins_over_the_model` in `step-values-test.py`
- **Problem**: With `"false", "no", "off"` removed from the list, all 33 tests still pass. The values matter: with `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=false` and with `off`, Claude Code 2.1.358 kept the parameter `model` and the subagent ran on it, so without them the script would drop a configured model.
- **Suggestion**: Run the second half of the test for each of the values with `subTest`, one of them in upper case.
- **Resolution**: Fixed differently. The script now lists the values that turn the variable on, since Claude Code ignores every other one. A test covers each accepted value and several ignored ones for each of the three variables.

### 1.3 How to try out a value is described in two skills

- **Kind**: maintainability
- **Location**: `### Model and effort` of `agents/skills/snap-pipeline/SKILL.md`, second and third bullet, and `## Model and effort` of `agents/skills/snap-pipeline-stage/SKILL.md`, second and last bullet
- **Problem**: Both skills state the same procedure almost word for word: start a subagent of the listed type with the parameters, the prompt `Reply only with ok` and a description that names the id of the item, then run the listed check. A change to it, such as the description that was added after the trial runs, has to be made in both, and a missed one is not noticed. `docs/suite/skills.md` asks to document what also applies outside a skill once and to reference it.
- **Suggestion**: Describe the procedure once, such as in `snap-pipeline-stage`, whose script it uses, and refer to it from `snap-pipeline`, which only states the different arguments (`--keep` and the remaining stages).
- **Doubt**: It is one bullet, and a reference makes the main session read another section at the start of a run.
- **Resolution**: Fixed as suggested, in `### Trying out the values` of `snap-pipeline-stage`. The main session reads that skill in every run anyway, so the reference costs nothing. A run and a stage called directly both followed the new text.

## Review 2

- **Scope**: the changes of the resolve of review 1 and how they fit the rest of the change
- **Found**: nothing

## Review 3

- **Found**: nothing
