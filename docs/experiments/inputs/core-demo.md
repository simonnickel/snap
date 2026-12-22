# Core Demo

Package: `snap-core`

## Idea

> Add a demo project for the package, like the ones of the other packages. It lets a developer try out the views and view modifiers of the package and see what each one is for.

## Checks

- The project is set up as described in `## Demo project` of `docs/suite/package-template.md` in `snap/`. The team id can be a placeholder.
- It builds for iOS and macOS without warnings and runs in the simulator.
- It covers every public view and view modifier of the package: `modalPresentation`, `ScrollViewWith`, `ScrollViewWithBottomView`, `ToggleTapable`, `PickerTapable`, `EmptyNoSpaceView`, `ReloadOnAppearModifier`, `framed`, `controlState` and `enabled`.
- Each example can be changed while the app runs where the behavior depends on a value, such as the style of a modal.
- What does not work on a platform, such as `keyboardPublisher` on macOS, is left out there instead of breaking the build.
- The view types, their names and their state follow `view-composition.md`.
- The README of the package describes the demo project.
- The sources of the package do not change, or the change is needed for the demo and explained.
