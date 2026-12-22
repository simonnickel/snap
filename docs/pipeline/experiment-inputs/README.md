# Experiment Inputs

Inputs for the runs of `snap-pipeline-experiment`, kept stable so experiments can be compared. They are not part of the TODO list, and their results are not merged.

Each file holds one feature in three levels of detail, to compare how predictable the results of each level are:

- **Idea** — What to add, in a few sentences.
- **Draft** — The outcome defined roughly, with the difficult questions left open.
- **Task** — A finished task, so a run starts with the Plan stage.

## Starting a run

- Start every run of a feature from the same commit of its repository.
- For a feature in `snap`, choose a commit from before this folder was added, so the inputs are not in the worktree of a run.
- For an idea or a draft, pass only its text to the run, not its heading or this document.
- For a task, commit its text as `docs/todo/<id>/1-task.md` on a branch on top of that commit, with the name of the feature's file as the id. Start the runs from there and pass the id.
- Run the ideas and drafts of a feature before creating the branch of its task, where a run could find it.
