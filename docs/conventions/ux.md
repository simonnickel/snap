# UX

How an app behaves and reads for the people using it. Applies to everything a user sees or interacts with in an app.

## Platform

- Follow Apple's Human Interface Guidelines. A deviation has a reason in the app's purpose and is recorded in `docs/decisions.md`.
- Prefer system components and behavior, such as navigation, sheets and alerts, over custom ones, so the app behaves as users expect.

## Accessibility

- Every screen stays usable at the largest Dynamic Type size and with VoiceOver.
- Color is never the only carrier of information.
- An interactive element has a hit target of at least the minimum the HIG gives for the platform.

## Feedback

- An action whose result is not immediate shows its progress.
- A destructive action can be undone or asks for confirmation first.

## Writing

Text shown in an app, such as labels, buttons, alerts and onboarding.

- Address the user directly.
- Label a button with the action it performs, such as "Save" or "Delete", not "OK".
- An error message says what happened and what the user can do about it, without technical details or blaming the user.
- Name each concept the same way everywhere in an app.

### English

English text follows `## Language` and `## Clarity` of `writing-style.md`, except where this section differs.

- Use contractions that cannot be misread, such as "don't" and "can't", not "it'll" or "they'd", so the text reads like a conversation. Use them in all text of an app, never mixed with the full form.
