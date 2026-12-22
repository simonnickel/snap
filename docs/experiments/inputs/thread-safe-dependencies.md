# Thread-Safe Dependencies

Package: `snap-dependencies`

## Idea

> Make resolving dependencies thread-safe. Right now two threads that resolve the same dependency at the same time can corrupt the stored instances, since nothing protects them. Dependencies can be resolved and overridden from any thread.
