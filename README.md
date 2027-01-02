# SNAP - SN App Packages

SNAP is a set of Swift packages I use to build iOS apps. This repository is the overview for the suite. The packages live in their own repositories.

The packages contain shared code and reusable implementations of common app features. [snap-template](https://github.com/simonnickel/snap-template) shows them all together in action and is the starting point for a new app.

The suite is shaped around my own needs, see the [mission statement](./docs/suite/mission-statement.md). It is unreleased, so public API can change at any time.


## Guides

You need rules to break them, so I made up some of my own: [conventions](./docs/conventions/).

Packages are set up as described in [package-template.md](./docs/suite/package-template.md).

Recurring code patterns are collected as examples in [code-reference](./code-reference/).


## Package dependencies

```mermaid
flowchart TD
%% Edges show only dependencies not already covered through another package.

    subgraph Snap-Packages
    C1[snap-foundation]
    C2[snap-core]
    M2(snap-style)
    M3(snap-settings-service)
    M4(snap-navigation)
    M5(snap-dependencies)
    M6(snap-swift-data)
    M1(snap-template)
    end
    
    A1{SnapTemplateDemo}

    subgraph Apps
    A3{... App}
    end

    C1 --> C2
    C1 --> M4
    C1 --> M5

    C2 --> M2
    C2 --> M3

    M2 --> M1
    M3 --> M1
    M4 --> M1
    M5 --> M1

    M1 --> A1

    A1 -.->|Copy| Apps
    M6 --> Apps
```
Mermaid: [Docs](http://mermaid.js.org/intro/), [Editor](https://mermaid.live/)


## Repositories

### snap-foundation

[snap-foundation](https://github.com/simonnickel/snap-foundation) contains basic extensions for Swift and Foundation.


### snap-core

[snap-core](https://github.com/simonnickel/snap-core) contains Swift, SwiftUI and UIKit extensions, helper implementations, convenience definitions and workarounds.


### snap-style

[snap-style](https://github.com/simonnickel/snap-style) is a semantic styling system for multi-platform SwiftUI apps. Define visual attributes such as colors, fonts, icons and spacing once, reference them by semantic key paths and apply them in views.


### snap-settings-service

[snap-settings-service](https://github.com/simonnickel/snap-settings-service) stores `Codable` values for `String` keys in `UserDefaults`, `NSUbiquitousKeyValueStore` or a custom store.


### snap-navigation

[snap-navigation](https://github.com/simonnickel/snap-navigation) defines SwiftUI navigation structure separately from presentation. It supports selectable destinations, stack pushes, modal presentation, deeplinks and multiple presentation styles.


### snap-dependencies

[snap-dependencies](https://github.com/simonnickel/snap-dependencies) provides a dependency injection container based on `Dependencies` key paths and a `@Dependency` property wrapper.


### snap-swift-data

[snap-swift-data](https://github.com/simonnickel/snap-swift-data) improves interoperability between SwiftData, CoreData objects and Persistent History Tracking.


### snap-template

[snap-template](https://github.com/simonnickel/snap-template) contains shared code and a demo Xcode project for using SNAP in an iOS app. The demo includes prepared app structure, navigation and infrastructure.


### snap-experiments

[snap-experiments](https://github.com/simonnickel/snap-experiments) is not a package. It contains the experiments that test changes to the instructions and skills described in [Agents](#agents).


## Agents

Coding agent sessions in the suite, and in every project that enables SNAP, share instructions and skills from this repository.

### Contents

- **Instructions** in [agents/](./agents/): how an agent works and collaborates in any project, and what is specific to the suite.
- **Conventions** in [docs/conventions/](./docs/conventions/): the rules for code, writing and UX, binding agents and humans alike.
- **Documentation map** in [documentation.md](./docs/documentation.md): where each kind of knowledge, decision or convention lives in a project.
- **Pipeline** in [agents/workflow/pipeline/](./agents/workflow/pipeline/pipeline-overview.md): the stages that take an item of the TODO list from a task to a finished change.
- **Skills** in [agents/skills/](./agents/skills/): recurring workflows, such as running the pipeline, reviewing a change or maintaining documentation and comments. Their naming and structure are described in [skills.md](./docs/suite/skills.md).

### Concepts

- **Harness**: The instructions, conventions and checks make up the user side of the agent's harness. The instructions and conventions steer the agent before it acts. Builds, tests and reviews check its output afterward.
- **Spec-driven workflow**: The pipeline runs on top of the harness. Each stage that runs writes a document that the later stages build on, so a run can be resumed from the documents.
- **Evaluator-optimizer loop**: In each stage that runs, a review in a fresh context checks the result, and the agent that made it resolves the findings. This repeats until no finding is open or an iteration limit is reached.
- **Traceability**: Decisions and findings are recorded with their reasons in the documents of the stages.
- **Not a software factory**: A run takes one item, starts on request and ends with a handover to the user, without merging or releasing anything.

### Usage

Clone `snap/` and run the setup of the machine:

```sh
$ git clone https://github.com/simonnickel/snap
$ snap/agents/setup/setup-machine.sh
```

It sets up the status and the skill `snap-setup-project` from [agents/setup/](./agents/setup/) for every project of the machine. A project enables SNAP by running `/snap-setup-project` in a session there.

To work on the suite, clone `snap/` into a workspace folder of its own and run `snap/agents/setup/setup-suite.sh --approve` after the setup of the machine. It clones the packages next to `snap/` and sets up SNAP for every repository of the suite, including the approval a session needs to load the instructions. A session in `snap/` then shows the status of all these repositories and can work across them. [agent-setup.md](./docs/suite/agent-setup.md) describes the setup in detail.


## History

- [snap-app-template](https://github.com/simonnickel/snap-app-template) was moved into [snap-template](https://github.com/simonnickel/snap-template) as its demo project.
- [snap-matching-navigation](https://github.com/simonnickel/snap-matching-navigation) was replaced by [snap-navigation](https://github.com/simonnickel/snap-navigation).
- [snap-theme](https://github.com/simonnickel/snap-theme) was replaced by [snap-style](https://github.com/simonnickel/snap-style).


## Package collections

`packages.json` defines a [Swift Package Collection](https://www.swift.org/blog/package-collections/) of the suite. It is not published yet. The setup of the suite clones the packages it lists.