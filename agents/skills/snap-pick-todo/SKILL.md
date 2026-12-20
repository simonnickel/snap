---
name: snap-pick-todo
description: Analyze one item of the project-level TODO list and recommend an option. Takes a TODO id or picks the next item and explains why. Use for requests to analyze a TODO for a recommendation, or to pick the next one.
argument-hint: [todo-id]
---

## Phase 1: Gather context

- Locate the project-level list defined by the loaded documentation conventions. Without one, the list the project already uses. Without either, ask the user.
- Pick the item named by the argument. Without an argument, choose one:
  - Read every open item.
  - Rule out items that depend on an unresolved item or wait on a condition that is not met yet.
  - Of the rest, prefer the earliest in the list, since the list is ordered by execution.
  - Prefer a later item only when resolving it first unblocks or simplifies others.
  - State the chosen item and the reasoning before continuing.
- Read the item and every file and item it references.

## Phase 2: Analyze

- Identify the open decisions in the item.
- For each decision, collect the options.
- Weigh the options against the loaded conventions and principles, but only for a decision with more than one option.
- An item without an open decision has a single option: implementing it as described.
- Note dependencies on other items.

## Phase 3: Present

Present in this order:

1. Quote the full content of the item. Do not summarize or shorten it.
2. Summarize what to do about it: the recommendation and its tradeoffs.
3. Ask how to proceed. Typical options are shown below. Adjust them to fit the item:
   - **Implement**: apply the chosen option and remove the item once resolved.
   - **Update**: record the decision in the item, leaving it open.
   - **Delete**: remove the item without implementing it.
   - **Skip**: leave the item unchanged.

After Update, Delete or Skip, continue with the next item, excluding the ones skipped earlier. Stop when no other item can be picked.

## Constraints

- Analyze one item at a time.
