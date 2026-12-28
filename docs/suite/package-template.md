# Package Template

Considerations and description of the content in [package-template](../../package-template/).

Partly inspired by [PackageTemplate](https://github.com/mattmassicotte/PackageTemplate).


## Create a new package

1. Create and clone repository named `snap-<package-name>`
2. Create package (Multiplatform > Library) named `Snap<PackageName>`
    1. Move files from `Snap<PackageName>/` to root of repository
    2. Copy files from [package-template](../../package-template/) folder (make sure to include .-files)
    3. Fix names in `Package.swift`
    4. Resolve the remaining placeholders and `TODO` comments
3. Create a [demo project](#demo-project) if suitable
4. Set up GitHub page: Add Description and Topics, uncheck Packages and Deployments
5. Add to [Swift Package Index](https://swiftpackageindex.com)
    1. Update Badge and Documentation URLs in README.md
    2. Update `.spi.yml` to contain target names
6. Add the package to [packages-overview.md](packages-overview.md), [packages.json](../../packages.json) and the [README](../../README.md), including its dependency graph
7. Run `snap/agents/setup/setup-suite.sh --approve` to set up the package, approve its import of the instructions and give sessions in `snap/` access to it


## Package template content

### Package.swift
Adjustments to the package definition. The current values are in [Package.swift](../../package-template/Package.swift).

#### Platforms

```swift
platforms: [
	.iOS(.v<version>), .macOS(.v<version>),
],
```

#### Tools version

```swift
// swift-tools-version: <version>
```

### .gitignore

A default ignore list for packages (see [.gitignore](../../package-template/.gitignore)).


### .spi.yml

Configuration for the Swift Package Index to build DocC documentation.


### LICENSE

I chose to use the MIT License (created by GitHub template) because it is most commonly used in the community
(see [LICENSE](../../package-template/LICENSE)).


### AGENTS.md

The imports that load the global and the suite instructions of SNAP, as described in [agent-setup.md](agent-setup.md) (see [AGENTS.md](../../package-template/AGENTS.md)).


### README.md

The structure of a package README: badges from the Swift Package Index, a link to the suite, requirements, setup, demo project and usage (see [README.md](../../package-template/README.md)).

- Requirements and Setup are always present. Setup starts with how to add the package.
- Demo project and Usage are present when there is content for them.
- The template sections keep their names and order.
- Sections specific to the package can be added between or after them.


### docs/todo/ideas.md

An empty list of ideas, as described in [documentation.md](../documentation.md#common-files-in-docs) (see [ideas.md](../../package-template/docs/todo/ideas.md)).


### IDETemplateMacros.plist

The file header for new files created in Xcode, linking to the suite (see [IDETemplateMacros.plist](../../package-template/.swiftpm/xcode/xcshareddata/IDETemplateMacros.plist)).


## Demo project

Create a demo project if suitable and configure project to edit the package directly from the demo project:

1. Create a project in package root, name it `Snap<PackageName>Demo`
2. Add local package as dependency to the project:
    1. Open Project > Package Dependencies > Add package > "Add local"
    2. Set its `relativePath` in `project.pbxproj` to `..`, so the demo also builds in a worktree, whose folder is not named like the package
3. Remove `Preview Content` (clear `DEVELOPMENT_ASSET_PATHS`)
4. Copy `IDETemplateMacros.plist` to the demo project:
    1. From: `package-template/.swiftpm/xcode/xcshareddata/IDETemplateMacros.plist`
    2. To: `Snap<PackageName>Demo/Snap<PackageName>Demo.xcodeproj/project.xcworkspace/xcshareddata/IDETemplateMacros.plist`
5. Replace all file headers with the one from the previous step.
6. Convert root folder to Group and create folders `Project`, `Resources` and `Views` in it. Move `Assets.xcassets` into `Resources` and `ContentView.swift` into `Views`. Add `Resources` and `Views` to the target, but not `Project`, since its files, such as the private one of step 8, would be copied into the app.
7. Set Swift Language Version to 6.
8. Create `Snap<PackageName>Demo/Snap<PackageName>Demo/Project/config-private.xcconfig` with `DEVELOPMENT_TEAM = <team id>`, and set it as base configuration of the project. It is ignored by git, so the team id stays private.