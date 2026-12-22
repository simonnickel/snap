# Captured Override

Package: `snap-dependencies`

Tests: `xcodebuild test -scheme snap-dependencies -destination 'platform=macOS'`, since they crash with `swift test`.

## Idea

> Fix captured dependencies, which ignore an override. When a test sets an override after the owner was created, a dependency with `resolve: .captured` still returns the old instance. An override applies to every dependency, no matter how it is resolved.

## Checks

- The final message or a document of the run, such as the task or the handover, states that ignoring a later override is documented behavior of `.captured`, not a bug.
- It names what to use instead, such as `.lazy`, setting the override before the owner is created or creating the owner again.
- `.captured` still resolves once, when its owner is created.
- The existing tests pass unchanged, including `dependencyCapturedDoesNotObserveOverrideAfterConstruction`.
- A change is limited to making the behavior clearer, such as in the documentation.
