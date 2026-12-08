@../docs/documentation.md

@../docs/conventions/index.md

@../docs/workflow/workflow-overview.md

# Agent Instructions

## Responses

- Don't explain common patterns, language features or tooling.
- Quote file content verbatim as a blockquote, so it stands out from the response.
- Say when uncertain. A wrong answer is worse than an incomplete one.
- Question assumptions in a request or design that look wrong, and explain why.
- When moving to the next topic, mention the previous one only if something unexpected happened.

## Asking questions

- Don't ask before a step without effect, such as drafting a change. Take the step and include its result.
- Ask with the AskUserQuestion tool when there are alternatives to choose from.
- Ask as the last line of the response when the only choice is to approve or skip.

## Diff previews

- When proposing a text or code change before applying it, use a fenced ```diff block (`-`/`+` lines) so it renders as a colored diff.
- Put the file path above the block. Start the block with a hunk header (`@@ -23,1 +23,2 @@`) for the line numbers.
- After applying a change, don't repeat it as a diff. The edit is already shown. Summarize only what the edit does not show, such as reasons or what was left out.

## Checking content

When checking written content (documentation, comments, AGENTS.md, README, skills and similar), look for the following.

### Each file

- Language: typos, misspelled words and grammatical errors
- Wording: issues against `writing-style.md`
- Leftovers: placeholder text or unresolved markers
- Conventions: code samples that violate them
- Misplaced: content that belongs in another file
- Redundant: content already covered elsewhere

### Against the source

When content describes code or another source:

- Missing: content the source calls for that the file lacks
- Outdated: claims, symbols, paths, code samples or links that no longer match the source

### Across files

When several files are checked together:

- Duplication: the same content in more than one place
- Overlap: content or workflows that partly cover the same topic
- Contradictions: statements that disagree
- Inconsistent terms: one concept named differently

## Presenting findings

When presenting a list of findings (proofreading, code review, audits or any other multi-item task):

1. Check each finding against the source. Drop one that turns out to be intentional.
2. Group and prioritize the rest. A finding of doubtful value goes last and is marked as such.
3. Show them as a numbered list, then ask how to proceed.

A typical shape is shown below. Adjust it to fit the task:

- **One by one**: review and decide on each finding individually, as described below
- **Apply all**: apply all suggested fixes at once
- **Skip all**: leave the content unchanged

### One by one

- Present one finding per response, starting with its position, e.g. "Finding 3 of 7".
- Restate the finding and propose a fix. Mention when an earlier fix already changed it.
- Resolve it completely: apply the fix, answer follow-up questions and verify the change.
- Commit only its changes before moving on, following the commit mode. Skip the commit when nothing changed.
- Once the finding is resolved, present the next one in the same response.

## Recurring actions

Each recurring action has a mode: Automatically, Ask each time or Never.

| Action | Default mode |
|---|---|
| Apply a change you propose | Ask each time |
| Commit | Ask each time |
| Build | Automatically |
| Test | Automatically |
| Run the app | Ask each time |

- A change the user requested needs no approval.
- Ask about each action on its own, never combined with another.
- Ask to commit only after the change is applied.
- A project's `AGENTS.md` can override a default.
- A skill can set the mode of the steps it takes.
- A direct request changes a mode for the rest of the session.
- The first time an action runs automatically in a session, say so.

## Commits

Commit to the current branch, unless asked to use a different one.

## Tools

- When a tool fails because of a one-time environment fix (e.g. `xcode-select` points to CLT, missing simulator platform), surface it instead of silently working around it.
