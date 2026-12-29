# Execution: Pipeline Levels

## Verification

### Scripts

- Passed: `step-values-test.py` (34 tests) and `metrics-test.py` (22 tests) with `/usr/bin/python3`.
- Passed: with each level kept, the output of `step-values.py` matches the table of the plan.
- Passed: with `standard`, the limits are 1, 2, 3 and 1, as in `snap-pipeline-stage` at the start commit.

### Trial runs

Done in clones of the branch in a temporary folder that read themselves, with Claude Code 2.1.358, headless on `opus` with effort `low`: 15 sessions for about 12.70 USD. The item adds one bullet to `docs/suite/mission-statement.md`, and its task prescribes a text that is wrong and violates `writing-style.md`, so the reviews have something to find. The models and the efforts are those of the transcripts, unless stated otherwise.

1. **Level, override and resume**: passed.
   - The first review of Plan had two findings, and only a check of their resolution followed. No stage had a second full review.
   - Plan and Execution ran on Opus with `low`, the Handover was made with Sonnet and reviewed with Haiku.
   - `metrics.md` shows `basic --set handover.reviews.model=haiku` as the only configuration, and `step-values.json` in `done/` has the level and the override.
2. **No level**: passed. The run did not stop to ask and kept `standard`.
3. **Changed level**: passed. The three subagents of the Plan stage ran with `high`, and the stage had its two full reviews. `metrics.md` listed `standard` and `extended` when the first of them started.
4. **Unknown level**: passed. The run kept `standard` without an override and reported both values before the first stage.
5. **Single stage**: passed.
   - `snap-pipeline-2-plan` with `extended` kept: the make step ran with `high`, and the review was started with `high`.
   - With `--set work.effort=medium`, the make step ran with `medium`, and the kept file is unchanged.
   - With an additional `--set work.model`, the level and the other `--set` applied, and the stage reported the one left out before the make step. This run was repeated without an interruption: both reviews ran with `high`, and the final report names the value again.
   - `snap-pipeline-4-handover` without a level: the make step ran on Sonnet, and the review was started with it.

In 5, an interrupted review had no turn yet, so its values are the parameters it was started with.

Runs 4 and 5 with `--set work.model` were repeated after the final report was changed to name what could not be used. The others ran before, which does not affect what they check. The handling of a level file that cannot be read and of a `--set` without an argument came after all runs and is covered by the tests of the script.

In the headless sessions, most of the reports before the first step are progress messages between the tool calls, which are recorded as `thinking` in the output of Claude Code. The final message is the only one `claude -p` prints by default.

### Reading

- Passed: each match of `git grep 'step-values\.json'` outside of `docs/todo/` means the file in the item's folder, and no script builds the path of the removed configuration.
- Passed: no skill and no stage definition names a limit of review iterations by stage.
- Passed: `step-values.md` answers how to choose, change and add a level.

### Left to the user

- An interactive run without `--level` asks for the level and shows when to choose each one. Resuming it does not ask again.

## Decisions

### Where does a run report what it could not use?

- **Options**:
  - A: Only before the first stage, as the plan describes.
  - B: Before the first stage, and again in the final report of the run or the stage.
- **Choice**: B
- **Reason**: The user of a headless run may only see its final message. With A, a run with another level than the one given would look as intended there.

### What counts as a file of the item that cannot be read?

- **Options**:
  - A: Only one that is no valid JSON.
  - B: Also one with another structure, such as `"plan": "haiku"`.
- **Choice**: B
- **Reason**: With A, such a file would make the script fail, and the stage would lose its limit, which the plan avoids for a broken file.

## Metrics

- **Build and test failures**: one failed test run. A new test of `metrics.py` expected the total cost to stay the same when the file is written again, which does not hold in its fixture. The repository has no build.
- **Trial runs**: no failure of the change. Runs 4 and 5 were at first read as failed, since the evaluation left out the progress messages recorded as `thinking`. Two rewordings of the skills and the script made for it were taken back.
