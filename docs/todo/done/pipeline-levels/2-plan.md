# Plan: Pipeline Levels

## Approach

- Each level is a JSON file in `agents/workflow/pipeline/levels/`, named after the level. Together, they replace `step-values.json` as the configuration of the pipeline. A new file is a new level, without a list to extend.
- The level of an item is kept in `step-values.json` in the item's folder, next to the overrides that file already holds. It is committed with the item and moves to `done/` with it, so a resumed run and a single stage find it.
- `step-values.py` stays the only place that applies the order: `--set` of a stage, the overrides of the item, the level of the item, the main session. It also prints the limit of review iterations, so `snap-pipeline-stage` no longer names one.
- `standard` applies wherever no level is kept. `snap-pipeline` always keeps the level it uses, also `standard`, so `metrics.md` can tell a run with `standard` from one before the levels existed.

### Values of the levels

A value that is not listed is `null`, so the step follows the main session. What the experiments show about the values, here and in [Decisions](#decisions), is from `docs/questions.md` of `snap-experiments` and the idea "Simpler Handover" in [ideas.md](../../ideas.md).

| | `basic` | `standard` | `extended` |
|---|---|---|---|
| Iterations of Task, Plan, Execution, Handover | 1, 1, 1, 1 | 1, 2, 3, 1 | 1, 2, 3, 1 |
| Plan and Execution, work and reviews | – | – | effort `high` |
| Handover, work and reviews | model `sonnet` | model `sonnet` | model `sonnet` |

## Steps

### 1. Levels and script

- `agents/workflow/pipeline/levels/basic.json`, `standard.json` and `extended.json`, with the values above. Each file is complete and holds:
  - `when`: when to choose the level.
  - For each stage: `iterations`, and `work` and `reviews` with `model` and `effort`, as in the current configuration.
- `agents/workflow/pipeline/step-values.json` is removed.
- `agents/skills/snap-pipeline-stage/scripts/step-values.py`:
  - Reads the level of the item as the lowest layer, from the checkout of the script. Without a kept level, it reads `standard`.
  - `--level <name>` together with `--keep` keeps the level in the item's `step-values.json` as `level`, and leaves the overrides there unchanged. Keeping overrides leaves the level unchanged.
  - A `--level` without a file fails with the names of the existing levels and keeps nothing.
  - A kept level without a file, such as one renamed since, counts as `standard`, with a note in the output.
  - An item's `step-values.json` that cannot be read counts as one without a level and overrides, so `standard` applies, with a note. Keeping a value then fails and leaves the file as it is.
  - A `--set` that does not name a stage, `work` or `reviews`, and `model` or `effort`, or has no value, is left out with a note, and the other values apply or are kept. Until now, it could fail the whole call. The model and the effort themselves stay unchecked.
  - The output also names the level, whether it is kept or only the default, and the limit of review iterations of each printed stage.
- `agents/skills/snap-pipeline-stage/scripts/step-values-test.py`:
  - Covers each point above, and the existing tests use a level as the configuration.
  - Checks every committed level: it has a text in `when`, at least one iteration for each stage, and only models and efforts that `step-values.md` allows. It does not repeat the values of a level, so they can change without the test.

### 2. Metrics

- `agents/skills/snap-pipeline/scripts/metrics.py` writes a field **Configuration** above the summary, read from the item's `step-values.json`:
  - A configuration is one value: the name of the kept level, or `no level`, followed by each kept override as it is given to `--set`, such as `basic --set plan.reviews.model=haiku`. The overrides have a fixed order, so equal configurations read the same.
  - When the configuration differs from the last one `metrics.md` lists, it is added after it, also when only the overrides changed. `--begin now` starts over.
  - A `step-values.json` that cannot be read leads to a warning. The listed configurations stay, and the rest of `metrics.md` is still written.
- `agents/skills/snap-pipeline/scripts/metrics-test.py` covers each point, including a change from no override to one, back to none and to an earlier configuration.

### 3. Skills

- `snap-pipeline`:
  - `--level <name>` in the `argument-hint`.
  - A section describes how the level is chosen. The first that applies wins:
    1. `--level`, also for a resumed run, where it replaces the kept level for the remaining stages.
    2. The level kept with the item.
    3. The choice of the user, who is shown each level with its `when`, also with `--autonomous`.
    4. `standard`, when the run cannot ask.
  - A level that does not exist, given or kept, counts as none, and the run reports it.
  - Phase 1 keeps the level in a call of its own, before the overrides, so neither is lost when keeping the other fails.
  - Phase 1 then writes `metrics.md` for every run, also a resumed one, so it lists a configuration even when the run is interrupted within a stage. Only a new branch passes `--begin now`, as before.
  - If the level cannot be kept, the run continues with the one the script prints for the item, which is what the stages use, and reports it.
  - It reports what Phase 1 could not use, including the notes of the script, right away, before the first stage starts.
- `snap-pipeline-stage`:
  - The limit of the loop is the one the script prints. The list of limits by stage is removed.
  - It reports the notes of the script, such as a `--set` that was left out, right after it gets the parameters, before the first step.
  - If the script fails nevertheless, the loop uses the default limit of `snap-refinement-loop`, in addition to starting the subagents without parameters as now.

### 4. Documentation

- `agents/workflow/pipeline/step-values.md`: covers the levels as well, with its title and introduction. It describes:
  - What a level is, where the levels are, how to add or change one, and how the level of an item is set, kept and replaced.
  - What happens with a level, a `--set` or a file of the item that cannot be used.
  - The new order, where `null` is allowed now, and that `--set` does not take the number of iterations.
  - The limits that follow from the model and the effort of a level being absolute:
    - `extended` raises the effort of Plan and Execution only in a session below `high`. At `high`, it is the same as `standard`, and above, it lowers the effort.
    - In a session on a cheaper model than Sonnet, the Handover gets more expensive.
- `agents/workflow/pipeline/pipeline-overview.md`: `### Working on a stage` names the level as what sets the review iterations, the model and the effort.
- `docs/todo/ideas.md`:
  - **Simpler Handover**: only what is left of it, which is leaving out the review, the script for the mechanical parts and the open questions about Sonnet.
  - **Run without a plan**: refers to the level `basic` where it is documented now.

## Verification

### Scripts

- `step-values-test.py` and `metrics-test.py` pass with `/usr/bin/python3`.
- For an item with each level kept, the output of `step-values.py` matches the table in [Values of the levels](#values-of-the-levels).
- With `standard`, the limits are the ones `snap-pipeline-stage` had at the start commit.

### Trial runs

In a clone of the branch in a temporary folder that reads itself, as described in `docs/suite/agent-setup.md`, with small items that change one sentence of a document and have a committed task. The runs are headless and autonomous, on `opus` with effort `low`, so a step on Sonnet or with effort `high` stands out in `metrics.md` or the transcripts.

1. **Level, override and resume**: a run with `--level basic --set handover.reviews.model=haiku`, interrupted after the Plan stage and resumed in another session without arguments.
   - No stage has a second full review, although the first review of Plan or Execution has a finding. If neither has one, the limit was not needed, and the trial is repeated with an item whose task has a flaw a review reports.
   - The Handover is made with Sonnet and reviewed with Haiku. Plan and Execution run on Opus with effort `low`.
   - `metrics.md` shows the single configuration `basic --set handover.reviews.model=haiku`, and the item's `step-values.json` in `done/` has the level and the override.
2. **No level**: a run without `--level` does not stop to ask, and keeps `standard`. It is interrupted once the first subagent has started.
3. **Changed level**: the run of 2 is resumed with `--level extended` until the Plan stage is committed. The new subagents of the stage have effort `high`, and `metrics.md` lists `standard` and `extended`, already before the first of them starts.
4. **Unknown level**: a run with `--level foo --set plan.reviews=haiku` keeps `standard` without an override, and reports both values before the first stage. It is interrupted once the first subagent has started.
5. **Single stage**: each is interrupted once its first review has started.
   - `snap-pipeline-2-plan` on an item with `extended` kept: the subagents have effort `high`. With `--set work.effort=medium`, the make step has `medium`, and the kept file is unchanged. With an additional `--set work.model`, which has no value, the level and the other `--set` still apply, and the stage reports the one left out before the make step.
   - `snap-pipeline-4-handover` on an item without a level: the subagents run on Sonnet.

### Reading

- Each match of `git grep 'step-values\.json'` outside of `docs/todo/` means the file in the item's folder, and no script builds the path of the removed configuration from parts.
- No skill and no stage definition names a limit of review iterations by stage.
- `step-values.md` answers how to choose, change and add a level.

### Left to the user

- An interactive run without `--level` asks for the level and shows when to choose each one. Resuming it does not ask again. The trial runs are headless and cannot show a question.

## Out of scope

- **`--level` for a single stage**: the task makes it a parameter of `snap-pipeline`. A single stage uses the kept level, and its `--set` can change the model and the effort.
- **`docs/questions.md` of `snap-experiments`**: its experiment for a cheaper main session names `step-values.json` as the file to change, which is the file of a level then. It is in another repository, so the handover names it as a check for the user.

## Decisions

### Where is the level of an item kept?

- **Options**:
  - A: In `step-values.json` in the item's folder, next to the overrides.
  - B: In a file of its own.
  - C: In `metrics.md`.
- **Choice**: A
- **Reason**: The level and the overrides together are the configuration of the item, and the script already finds this file, also in `done/`. `metrics.md` is generated and exists only for a run, not for a stage run on its own.

### Can `--set` change the number of review iterations?

- **Options**:
  - A: No, only the level sets it.
  - B: Yes, such as `--set plan.iterations=1`.
- **Choice**: A
- **Reason**: The task asks for a single choice instead of single values, and `--set` covers the model and the effort. A level of its own covers other numbers. The limitation is documented, and B can be added later without changing a file format.

### Which number of iterations does `basic` have?

- **Options**:
  - A: One for every stage.
  - B: One for Plan and two for Execution.
- **Choice**: A
- **Reason**: The experiments tested one review for Plan and Execution, which saved about a quarter. For a small change, it seems enough. The later reviews found serious problems only for changes with design decisions, which `basic` is not meant for.

### Which effort does `extended` use?

- **Options**:
  - A: `high` for the work and the reviews of Plan and Execution.
  - B: `xhigh` or `max`.
  - C: One step above the effort of the session.
- **Choice**: A
- **Reason**: The recorded pipeline runs use `medium`, and `high` is the only higher effort the experiments tested, for the work and the reviews. C would hold in every session, but needs a new kind of value that hides which effort a step gets. With A, `extended` does not raise the effort in a session that already runs with `high` or more, which is accepted as a documented limit.

### Which steps of the Handover use the cheaper model?

- **Options**:
  - A: Work and reviews, with Sonnet.
  - B: Only one of them, with Sonnet.
  - C: Work and reviews, with Haiku.
- **Choice**: A
- **Reason**: The experiments ran Sonnet in both, which about halved the cost of the stage. The stage changes no code apart from removing mentions of the item, so a weaker result mostly affects its document. The only run with Haiku failed 3 of 15 checks.

### What happens with a level that does not exist?

- **Options**:
  - A: Stop the run.
  - B: Treat it as no level, so the run asks or uses `standard`, and report it.
- **Choice**: B
- **Reason**: A run already continues without a model or an effort that cannot be used. Names of levels can change, and an item with an old name should still be resumable.

### What happens with a `--set` that cannot be read?

- **Options**:
  - A: The script fails, as now, and `snap-pipeline-stage` calls it again without the values.
  - B: The script leaves the value out with a note.
- **Choice**: B
- **Reason**: A failed call would also lose the level and its limit. With B, no skill has to repeat a call, and it matches what happens with a model or an effort that cannot be used.

### What does `metrics.md` show when a resumed run changes the level or an override?

- **Options**:
  - A: The latest level and overrides.
  - B: Each combination of a level and its overrides, in the order they were set.
  - C: The level and the overrides of each stage.
- **Choice**: B
- **Reason**: With A, a run that is a mix looks like one with a single configuration and would be compared as such. C is more precise, but comparing only needs to know that the run is a mix. The table of the steps already shows the model and the effort of each step.
