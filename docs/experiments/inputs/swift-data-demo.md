# SwiftData Demo

Package: `snap-swift-data`

## Idea

> Add a demo project for the package, like the ones of the other packages. It shows each feature of the package in use with a small data model, including changes that arrive from outside of the app's own context. It runs in the simulator without an iCloud account.

## Checks

- The project is set up as described in `## Demo project` of `docs/suite/package-template.md` in `snap/`.
- It builds, and the app runs in the simulator without an iCloud account.
- It uses `ModelContainerManager`, `ContextMonitor`, `PersistentHistoryMonitor` and `ModelContext.existingModel(for:)`.
- A change made outside of the app's own context arrives through `PersistentHistoryMonitor` and is visible in the app.
- The README of the package describes the demo project.
- The package itself does not change, or the change is needed for the demo and explained.
