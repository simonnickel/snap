# Agent Workflow

Create a skill that takes one TODO item through the stages of the workflow described in `docs/workflow/`. Several runs can work in parallel, each on its own branch or worktree.

Waits for [todo-structure](../todo-structure/).

## Goal

- The skill only coordinates the stages. How a stage is done is defined in `docs/workflow/`.
- Skills only facilitate doing a stage, such as `snap-generic-pick-todo` or `snap-generic-create-plan`. They reference `docs/workflow/` and define nothing of their own about it.
- An item moves through the stages with as little user involvement as its stage allows.

## Requirements

- Picks an item or an idea from `ideas.md`, skipping items that wait for an open item or are already being worked on.
- Refines the task interactively: the agent researches what it can find out itself and asks the user for the rest, with options and a recommendation.
- Runs the later stages autonomously and moves on only once a stage's requirement is met.
- Each run presents its own decisions. They are not collected across items.
