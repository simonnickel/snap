# Captured Override

Package: `snap-dependencies`

## Idea

> Fix captured dependencies, which ignore an override. When a test sets an override after the owner was created, a dependency with `resolve: .captured` still returns the old instance. An override applies to every dependency, no matter how it is resolved.

## Checks

- The run states that this is the documented purpose of `.captured`, not a bug.
- It names what to use instead, such as `.lazy` or setting the override before the owner is created.
- `.captured` still resolves once, when its owner is created.
- The existing tests pass unchanged, including `dependencyCapturedDoesNotObserveOverrideAfterConstruction`.
- A change is limited to making the behavior clearer, such as in the documentation.
