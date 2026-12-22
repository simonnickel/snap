# Shopping List

Package: `snap-style`

## Idea

> Add a shopping list as an example screen to `SnapStyleDemo`, reachable from the list of examples. The user can add items, check them off and delete them. It shows how a screen with changing content is built with the components of the package. The items do not have to be kept after the app is closed.

## Checks

- The screen is reachable from the list of examples.
- Items can be added, checked off, unchecked and deleted.
- Two items with the same name are checked off and deleted independently.
- A name without visible characters is not added.
- Deleting an item can be undone or asks for confirmation first, as `ux.md` requires.
- An empty list does not look broken, such as by telling the user how to start.
- Every action can be done with VoiceOver, and the screen is usable at the largest Dynamic Type size.
- The colors, fonts and spacing come from the package, not from fixed values.
- The view types, their names and their state follow `view-composition.md`.
- Previews cover the empty list and items in different states.
- The demo builds for iOS and macOS without new warnings.
