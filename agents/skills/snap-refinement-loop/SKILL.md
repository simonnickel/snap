---
name: snap-refinement-loop
description: Refine a subject in the current project, such as a document, a code change or existing code, by repeating a review and resolving its findings until no finding is open. Use for requests to refine a subject in a loop, or to review and fix it until nothing is left.
argument-hint: <subject> [review] [resolve] [record] [limit] [model and effort]
---

## Phase 1: Set up

Take the settings from the arguments, or from the skill that runs the loop:

| Setting | Description | Default |
|---|---|---|
| **Subject** | What to refine | — |
| **Review** | The instructions for reviewing the subject | [Default rules](#review) |
| **Resolve** | The instructions for resolving the open findings | [Default rules](#resolve) |
| **Record** | Where the findings are recorded, as described in `snap/agents/workflow/recording-findings.md` | A temporary file outside the project |
| **Limit** | The most iterations the loop runs | 3 |
| **Model and effort** | The parameters `model` and `effort` to start the subagents with, separately for the review and the resolve step | None passed |

## Phase 2: Iterate

Repeat these steps until the review step finds nothing, or until the limit is reached.

A subagent does not see this skill, so its prompt names the settings and rules that apply to its step.

### Review

- Review the subject in a fresh subagent, so it does not share the assumptions of the context that made the subject or resolved its findings.
- Review the whole subject in each iteration, not only what resolving the findings changed.
- Record the findings, even when there are none.
- Default rules, unless the instructions say otherwise:
  - Review as described in `snap/docs/conventions/review.md`.

### Resolve

- Resolve in a subagent, and continue the same one in each iteration. If the instructions include asking the user, resolve in the main session instead.
- Resolve all open findings.
- Record the resolution of each finding and what resolving the findings changed.
- Default rules, unless the instructions say otherwise:
  - Resolve as described in `snap/agents/workflow/resolving-findings.md`.
  - Decide where a finding leaves a choice, without asking the user.
  - Apply the changes without asking and leave them uncommitted.

### Check

- Review with a scope of the changes the resolve made to the subject and how they fit the rest of it, so a problem the resolve introduced is fixed in the same iteration.
- Review in the subagent of the review, since it knows the subject and did not make the changes.
- Resolve the findings as in the resolve step.

## Phase 3: Report

When the loop runs on its own, report:

- The subject.
- What the loop changed in the subject.
- The choices the loop made where a finding left one.
- The rejected findings and why.
- The findings added to the TODO list.
- The findings that are still open or whose resolution was not reviewed.
- The path of the record.
- Whether the loop reached its limit.

## Constraints

- Runs in the main session, since it starts the subagents.
- Each step reads the record before it acts. Nothing passes between the steps apart from the subject and the record.
- The review changes only the record, so every change to the subject answers a recorded finding.
