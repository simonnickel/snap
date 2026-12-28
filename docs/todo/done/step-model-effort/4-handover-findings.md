# Handover Findings: Model and Effort per Step

## Review 1

- **Found**: 1
- **Resolved**: The learning on `metrics.py` states why the trial subagents were missing, how little is still missed and that the change may not be worth it.

### 1.1 The learning overstates what `metrics.py` still misses

- **Kind**: unsupported learning
- **Location**: `## Learnings` of `4-handover.md`, the sentence "Naming the item in their description avoids it only for them"
- **Problem**: The problem itself is real, but the sentence makes the remaining gap look larger than it is. `main_steps` in `agents/skills/snap-pipeline/scripts/metrics.py` counts everything from the first tool call that names the item, so the description of the first trial subagent starts the count for every later call as well, not only for the trial subagents. The call of `step-values.py` names the item too, through its folder. In the transcripts of the first trial runs, such as the one in the clone `conf2`, the trials were missing because that call shared one Bash command with `metrics.py --begin now`: the entry of the command is older than the begin it records, so it is skipped, and the calls that started the trial subagents did not name the item. What is still missed is only what happens between the begin and the first later call that names the item. The user decides from this text whether changing `metrics.py` is worth it.
- **Suggestion**: State that naming the item in the description starts the count at the first trial, so only the calls between the begin and the first one that names the item are still missed. Add why the call of `step-values.py` did not start it, and leave open whether the change is worth it, or drop the learning if the rest is too small.
- **Doubt**: The learning is only a recommendation, and the change it proposes would work as described.
- **Resolution**: Fixed as suggested, with the learning kept, since the problem is real and the user can now judge its size. The transcript of the trial run in `conf2` confirms the cause.

## Review 2

- **Scope**: the changes of the resolve of review 1 and how they fit the rest of `4-handover.md`
- **Found**: nothing
