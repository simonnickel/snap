# Scroll View Conventions

Package: `snap-core`

## Idea

> Refactor `ScrollViewWith` and `ScrollViewWithBottomView` to follow the conventions. They were written before the conventions and break several of them. Both views behave the same as before.

## Checks

- No `GeometryReader` is left. Before, there are two in `ScrollViewWith` and one in `ScrollViewWithBottomView`.
- The content is built in `init` instead of stored as a closure, or a reason for the closure is given.
- The background of the bottom view is not switched with `AnyView`.
- Ignoring the keyboard safe area does not change the identity of the view, as the modifier `if` does.
- The placeholder `<#content description#>` is replaced.
- No `TODO` without the id of an item is left, and what they describe is not lost.
- The previews of `ScrollViewWithBottomView` cover content with and without overflow.
- The size of the bottom view is still measured before anything that changes its size, so a resize does not cause an infinite loop.
- `hasOverflow` still changes when the content or the scroll view changes its size.
- The bottom view still moves into the content while the keyboard is shown and the content overflows.
