# Configuration Screens

Package: `snap-style`

## Idea

> Refactor the screens in `Screens/Configuration` of `SnapStyleDemo` to follow the conventions. They were written before the conventions and break several of them. The configuration behaves the same as before.

## Checks

- The four configuration rows do not copy a value of `DemoConfiguration` into a `@State` property that is kept in sync with `onAppear` and `onChange`.
- The preview of `CornerRadiusConfigurationRow` shows that row. Before, it shows `FontWidthConfigurationRow`.
- The unused environment values are removed: `style` of the four rows and `environment` of `ConfigurationColorScreen`.
- The content for each mode of `ConfigurationColorScreen` is a view of its own instead of a computed property, or a reason for the property is given.
- No `TODO` without the id of an item is left, and what it describes is not lost.
- Each option still changes the style of the whole demo right away and is still selected when the screen is opened again.
- Source files outside of `Screens/Configuration` only change where the refactoring requires it.
- The demo builds without new warnings.
