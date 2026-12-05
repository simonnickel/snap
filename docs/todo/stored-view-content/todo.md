# Verify Stored View Content

`## Invalidation` in `docs/conventions/swiftui.md` prefers storing content built in `init` over a `@ViewBuilder` closure. The claim that SwiftUI cannot compare closures, and therefore updates the view on every parent update, is unverified.

- Verify it, for example with `Self._printChanges()` or Instruments on a container in both forms.
- If it holds, migrate the package types that store a builder closure without a reason for it, such as `ScrollViewWith` in `snap-core` and `StyleScreen` in `snap-style`.
- If it does not, remove the rule and revert `Container` in `code-reference/Composition`.
