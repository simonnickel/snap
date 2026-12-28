# Swift

## Language

- Swift 6 with strict concurrency.
- All changes must compile without warnings.

## Modeling

- Model data that a state requires as an associated value of its case, so invalid states cannot be constructed.

## Closures

- Name closure parameters instead of using `$0` and `$1`, so a change in the closure's arity becomes a compile error.
- Exception: a short single-parameter closure that uses its parameter once, such as `.map { $0.title }`.

## Error handling

- No force unwraps, `try!` or `as!` without a justifying comment.
- Use `assertionFailure` instead of `fatalError`, log and fall back to a safe value.
- Avoid `try?` that hides an error the caller needs.
- Use typed `throws` where possible.

## Concurrency

- Avoid `@unchecked Sendable` and `nonisolated(unsafe)` unless internal synchronization is in place and documented on the type.

## Testing

- Tests use Swift Testing (`@Test`, `@Suite`), not XCTest.
- Unwrap with `try #require` instead of a force unwrap, so a failure stops only that test.
- Public behavior is covered by tests.
- Use `@testable import` only when a test needs an internal declaration, since it hides a missing `public`.
- New or fixed behavior comes with tests that fail when any part of it is removed.
- A change does not have to add tests for existing behavior, unless it changes the code behind it.
- Prefer a parameterized `@Test(arguments:)` over near-duplicate tests.
- Tests run in parallel, so those that share global state belong in one `.serialized` suite.
- Test own logic, not framework behavior.
- A test states the intended behavior, not whatever the code currently does.
  - Behavior that looks wrong is fixed or recorded as a TODO, not expected by a test.
