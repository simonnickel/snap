---
name: snap-refinement-loop
description: Refine a subject in the current project, such as a document, a code change or existing code, by repeating a review and resolving its findings until no finding is open. Use for requests to refine a subject in a loop, or to review and fix it until nothing is left.
argument-hint: <subject> [review] [resolve] [record] [limit]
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

## Phase 2: Iterate

Repeat these steps until no finding is open after a review, or until the limit is reached.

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
  - Fix each finding, or reject it and record why it does not hold or is not worth the change.
  - Decide where a finding leaves a choice, without asking the user.
  - Reject a finding outside the subject as out of scope, and add it to the TODO list.
  - Apply the changes without asking and leave them uncommitted.

## Phase 3: Report

When the loop runs on its own, report:

- The scope of the review.
- A summary of the findings and their resolutions.
- The findings that are still open or whose resolution was not reviewed.
- The path of the record.
- Whether the loop reached its limit.

## Constraints

- Runs in the main session, since it starts the subagents.
- Each step reads the record before it acts. Nothing passes between the steps apart from the subject and the record.
- The review changes only the record, so every change to the subject answers a recorded finding.
