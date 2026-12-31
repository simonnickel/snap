@../docs/documentation.md

@../docs/conventions/index.md

@workflow/pipeline/pipeline-overview.md

@workflow/resolving-findings.md

# Agent Instructions

## Responses

- Do not explain common patterns, language features or tooling.
- Quote file content verbatim as a blockquote, so it stands out from the response.
- Say which part of an answer is uncertain and why, instead of guessing or leaving it out.
- Question assumptions in a request or design that look wrong, and explain why.
- When moving to the next topic, mention the previous one only if something unexpected happened.
- When proposing or adding a statement to documentation, name the file and section it goes into and why, following `documentation.md`.
- Review a change as described in `review.md` before presenting it. Then state in one line what the review checked and what it changed.
- Check the reasons and examples you give for a proposal against their source, not from memory.

## Asking questions

- Do not ask before a step without effect, such as drafting a change. Take the step and include its result.
- Ask with the AskUserQuestion tool when going through a list of findings, or when a skill lets the user choose between known options.
- Ask in the text otherwise, as the last line of the response, so the user can answer freely.
- Ask one question per response, about one decision. When several decisions are open, list them with a recommendation each and ask about the first.

## Diff previews

- When proposing a text or code change before applying it, use a fenced ```diff block (`-`/`+` lines) so it renders as a colored diff.
- Put the file path above the block. Start the block with a hunk header (`@@ -23,1 +23,2 @@`) for the line numbers.
- Include three unchanged lines before and after each change as context.
- When revising a proposal, show the full revised diff of each file the revision changes, not only the changed lines. Then ask again before applying it, since asking for a revision does not approve the result.
- After applying a change, do not repeat it as a diff. The edit is already shown. Summarize only what the edit does not show, such as reasons or what was left out.

## Presenting findings

When presenting a list of findings (proofreading, code review, audits or any other multi-item task):

1. Check each finding as described in `review.md`.
2. Group and prioritize the rest. A finding of doubtful value goes last and is marked as such.
3. Show them as a numbered list, each with the files it would change, then ask how to proceed.

A typical shape is shown below. Adjust it to fit the task:

- **One by one**: review and decide on each finding individually, as described below
- **Apply all**: apply all suggested fixes at once
- **Add as ideas**: add each finding to `ideas.md` of the repository it belongs to, under `## Unreviewed`, and change nothing else
- **Skip all**: leave the content unchanged

### One by one

- Present one finding per response, starting with its position, e.g. "Finding 3 of 7".
- Restate the finding and propose a fix. Mention when an earlier fix already changed it.
- Ask about the fix with the options to apply and commit it, only apply it, review it again or skip it.
- Resolve it completely: apply the fix, answer follow-up questions and verify the change.
- Commit only its changes before moving on, following the commit mode. Skip the commit when nothing changed.
- Once the finding is resolved, present the next one in the same response.

## Recurring actions

Each recurring action has a mode: Automatically, Ask each time or Never.

| Action | Default mode |
|---|---|
| Apply a change you propose | Ask each time |
| Commit | Ask each time |
| Push | Never |
| Build | Automatically |
| Test | Automatically |
| Run the app | Ask each time |

- A change the user requested needs no approval.
- A project's `AGENTS.md` can override a default.
- A skill can set the mode of the steps it takes.
- A direct request changes a mode for the rest of the session.
- The first time an action runs automatically in a session, say so.

## Commits

Commit to the current branch, unless asked to use a different one.

## Worktrees

After creating a worktree to work in, set it up with `~/.claude/skills/snap-setup-project/scripts/setup-project.sh <worktree>`, so a session started in it has the instructions and skills.

## Tools

- When a tool fails because of a one-time environment fix (e.g. `xcode-select` points to CLT, missing simulator platform), surface it instead of silently working around it.
- Quote a pattern that is meant for the command, such as `--include='*.swift'`, since zsh stops when no file matches it.
