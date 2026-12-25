# SwiftUI

## View identity

- Branch with `if` or `switch` only to swap out content, such as loading and loaded state.
- Otherwise adjust values to keep the view's state and animations.
- Avoid assigning a `@State` property in `init`, since SwiftUI keeps the first value. Pass the value to the action that needs it, or apply it with `onChange(of:initial:)`.
  - Exception: a `previewState(_:)` method in a `#if DEBUG` extension, so a preview can show a state the view only reaches through interaction.

## Invalidation

- Prefer storing content built in `init` over a `@ViewBuilder` closure, since SwiftUI cannot compare closures.
  - Keep a closure when there is a reason for it, such as content that takes input or is built later.
- Prefer a separate `View` over a computed property for a self-contained part, so it gets its own invalidation boundary.

## View modifier

### Inert variant

- Every `ViewModifier` has an inert variant: a neutral value that preserves context rather than overriding it.
- It allows conditional application without breaking view identity, which animations require.
- It is documented and as self-evident as possible.

## Interaction

- Use `Button` for tappable content, not `onTapGesture`, so button semantics reach accessibility.

## Layout

- Measure a view with `onGeometryChange`, not with a `GeometryReader` in its background or overlay, which needs extra code to pass the value on.
- A reusable view adds no spacing around itself. The view that places it decides the spacing.
  - Padding inside the view's own background is part of its content.

## Previews

- Every view has previews covering its meaningful visual variants.
  - Prefer covering several variants in one preview, such as items in different states.
- A `#Preview` that uses preview-only types sits in the same `#if DEBUG` block as those types, so a release build still compiles.
