# Scoped Override

Package: `snap-dependencies`

Tests: `xcodebuild test -scheme snap-dependencies -destination 'platform=macOS'`, since they crash with `swift test`.

## Idea

> Let a test or a preview override a dependency for the duration of a closure. Right now an override stays until the whole container is reset, so it affects whatever runs next. After the closure, the dependencies behave as if the override had never been set.

## Checks

- The override applies inside of the closure and no longer applies after it.
- An override that was set before the closure applies again after it, including with nested closures.
- The state is restored when the closure throws.
- An `async` closure is supported, or the documentation states that it is not.
- A dependency that was built inside of the closure and holds the overridden one is not returned after it.
- An instance that was cached before the closure is the same instance after it.
- A resolve that is still running when the closure ends does not cache the overridden instance.
- The end of the closure does not crash when an instance built inside of it resolves a dependency in its `deinit`.
- A `@MainActor` dependency can be overridden as well.
- It can be used without `@testable import`.
- It is only allowed in tests and previews, as the existing overrides.
- The existing overrides behave as before, and their tests pass unchanged.
- Tests cover the new behavior.
- The README describes the new override.
