# Profile Form

Package: `snap-style`

## Idea

> Add a profile form as an example screen to `SnapStyleDemo`, reachable from the list of examples. The user edits their name and email address and saves them. Saving is simulated: it takes a moment and can fail. It shows how a form is built with the components of the package.

## Checks

- The screen is reachable from the list of examples.
- Saving shows its progress and cannot be started a second time while it runs.
- Both a successful and a failed save can be reached in the running demo, without changing the code.
- After a successful save, the user can tell that it worked, and leaving does not warn about unsaved changes.
- When saving fails, the input is kept, and a message says what happened and what the user can do about it.
- An empty name or an invalid email address is not saved, and the user can tell which input is the problem without relying on color alone.
- Leaving with unsaved changes does not lose them silently.
- The text follows `## Writing` of `ux.md`, such as a button labeled with its action.
- Every control has a label that VoiceOver reads, and an error that appears after saving is announced or receives the focus.
- At the largest Dynamic Type size, no text or control is cut off or out of reach.
- The colors, fonts and spacing come from the package, not from fixed values.
- The view types, their names and their state follow `view-composition.md`.
- Previews cover the form while editing, while saving and after an error.
- The demo builds for iOS and macOS without new warnings.
