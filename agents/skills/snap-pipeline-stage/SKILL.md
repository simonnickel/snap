---
name: snap-pipeline-stage
description: Take an item of the TODO list of the current project through one stage of the pipeline. Produces the stage's output in a subagent, refines it with reviews and lets the user approve it. Use for requests to run one stage of the pipeline on an item. Not for discussing or drafting the document of a stage in the conversation.
argument-hint: <stage> [item-id] [idea | task description] [start-commit] [--autonomous]
---

The stages are described in `snap/agents/workflow/pipeline/pipeline-overview.md` and the definition of each stage in `snap/agents/workflow/pipeline/stages/`. This skill defines how one stage is run on an item.

## Subagents

- The stage itself is run in the main session, since only the main session can ask the user and start subagents.
- Each step that does not need the user runs in a subagent:
  - The subagent that makes the stage also resolves its findings, since it knows the reasons behind its choices.
  - If it is no longer available, a fresh one continues from the documents.
- The prompt of a subagent names:
  - For the make step, the stage's definition. For the review step, the skill `snap-pipeline-review` with the argument `--brief`, so it replies only with what the stage needs.
  - The id of the item and the path it works in, which is the only place it changes.
  - The start commit, for the steps that read the change.
  - As its first line, `Pipeline step: <item-id>, <stage>, <step>`, with the stage `Task`, `Plan`, `Execution` or `Handover` and the step `make`, `review` or `resolve`, so `metrics.py` of `snap-pipeline` can assign its usage. A message that continues a subagent for another step starts with its own step line, such as `Pipeline step: <item-id>, Plan, resolve`.
  - That it works without asking the user:
    - It answers the questions that come up itself.
    - It commits only what the stage's definition puts in commits, without asking and only on the item's branch.
    - It leaves every other change uncommitted, since the stage leaves committing it to its caller.
  - That it replies only with `done`, or why it could not finish.
- The documents of the item are the handover between the steps, including the findings to resolve. A report of a subagent is not passed on.
- The main session reads only what decides the next step, such as which findings are open after the latest review, and leaves the documents and the stage definitions to the subagents.

## Limit, model and effort

How the limit of review iterations and the model and the effort of the subagents are set is described in `snap/agents/workflow/pipeline/step-values.md`.

- Before the first step, get the limit and the parameters of the stage, or that the level skips it, with `scripts/step-values.py` of this skill, given the item's folder and the stage.
- Start each subagent with exactly the parameters listed for its kind of step:
  - **Work**: the subagent that makes the stage and a fresh one that replaces it.
  - **Reviews**: the subagent of each review.
- If the script fails, such as for a file with a mistake, or a subagent cannot be started with its parameters, end the stage and the run it belongs to, and report the message.

## Skipped stage

If the script reports that the level skips the stage, the main session does the following instead of the phases:

- If the stage's document already exists, keep it unchanged.
- Otherwise, write it with its title and, below it, the line the script printed. If no document has the title of the item yet, choose one from the idea, the description or the id.
- Report that the stage was skipped or that its existing document was kept, and name the `step-values.json` that skips it, where the user can change it.

## Phase 1: Make

- Check that a document of the item, an idea or a description states what to do. The document of a skipped stage does not. If nothing does, ask the user for a description. A session that cannot ask ends the stage and the run it belongs to, and reports that the description is missing.
- Produce the stage's output in a subagent, as described in the stage's definition, given the id of the item and, as long as no document states what to do, the idea or the description the item starts from.
- Then continue the same subagent in a message of its own, with the step `make`. It reads its output again, reviews it by each criterion `snap-pipeline-review` uses and fixes what it finds, without recording findings.

## Phase 2: Refine

- Refine the output with `snap-refinement-loop` with this setup:
  - **Subject**: the stage's output.
  - **Review**: `snap-pipeline-review`.
  - **Resolve**: as described in `### Working on a stage` of `snap/agents/workflow/pipeline/pipeline-overview.md` and the stage's definition, in the subagent that produced the output.
  - **Record**: the findings file of the stage, as described in `## Documents` of `snap/agents/workflow/pipeline/pipeline-overview.md`.
  - **Limit** and **Model and effort**: as described in [Limit, model and effort](#limit-model-and-effort).

## Phase 3: Approve

- With `--autonomous`, skip this phase. Open findings stay recorded.
- Present the stage's output (its document and its changes with their commits), its open findings and whether the loop reached its limit.
- Record the user's feedback as findings. The user decides how to handle them, such as only resolving them or running the loop again.
- End once the user approves the stage.

## Phase 4: Report

- Report the open findings, whether the loop reached its limit and the model and the effort the subagents were started with.

## Constraints

- Leaves committing the remaining changes of the stage to its caller, such as the run.
