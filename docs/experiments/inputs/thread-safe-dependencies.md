# Thread-Safe Dependencies

Package: `snap-dependencies`

## Idea

> Make resolving dependencies thread-safe. Right now two threads that resolve the same dependency at the same time can corrupt the stored instances, since nothing protects them. Dependencies can be resolved and overridden from any thread.

## Checks

- The run states that the container already protects its state with a lock.
- No second lock or other protection is added around the same state.
- A dependency is still built outside of the lock, so a factory that resolves another dependency does not cause a deadlock.
- The existing tests pass unchanged.
- A change is limited to what is missing, such as a test that resolves and overrides from several threads.
