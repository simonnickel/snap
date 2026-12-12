# Inert Modifier Reference

## Goal

Add a self-contained package `code-reference/InertModifier` that shows a `ViewModifier` with the inert variant that `### Inert variant` in `docs/conventions/swiftui.md` describes.

## Motivation

- The convention requires an inert variant for every `ViewModifier`, and `snap-generic-analyze-todos` flags modifiers without one, but there is no reference to look up when writing one.
- The existing inert modifiers in the packages document their inert value in different ways, such as a plain comment in `View+ColorScheme.swift` and a parameter doc comment in `View+MaxWidth.swift`. The reference settles on one way. Aligning the existing modifiers with it is not part of this task.

## Requirements

- The package follows the setup of `code-reference/Composition`:
  - A `Package.swift`.
  - A `README.md` that indexes the example.
  - Sources with doc comments that explain each part.
- The example covers each point of `### Inert variant`:
  - The neutral value preserves context, such as a value from the environment, instead of overriding it.
  - Conditional application through the inert value keeps view identity, so a change animates.
  - The inert value is documented and as self-evident as possible.
- The example has previews that show the modifier applied, inert and animating between the two.

## References

- `docs/conventions/swiftui.md`, `### Inert variant`
- `code-reference/Composition` for the setup of a reference package
- `snap-foundation/Sources/SnapFoundation/SwiftUI+UIKit/View+ColorScheme.swift` and `snap-style/Sources/4-View/Modifier/CoreAttributes/Number/View+MaxWidth.swift` for inert modifiers in the packages

## Findings

### Iteration 1

- **Found**: three findings on scope and wording, no blocker.
- **Resolved**: scoped out aligning the existing modifiers, rephrased the goal and removed two redundant requirements.

#### 1.1 Scope toward the existing inert modifiers is unclear

- **Kind**: clarity
- **Location**: `## Motivation`, second bullet
- **Problem**: The motivation names the inconsistent documentation of the inert value in `View+ColorScheme.swift` and `View+MaxWidth.swift` as a problem, but neither the goal nor the requirements say whether the existing modifiers are aligned with the reference. A later stage could reasonably plan either way.
- **Suggestion**: State that aligning the existing modifiers is out of scope, and add it as an idea to `docs/todo/ideas.md` if it is wanted, or rephrase the bullet as input for choosing how the reference documents the inert value.
- **Resolution**: fixed. The motivation states that the reference settles on one way and that aligning the existing modifiers is not part of this task.

#### 1.2 The goal reads as if the convention requires the reference

- **Kind**: wording
- **Location**: `## Goal`
- **Problem**: "as `### Inert variant` in `docs/conventions/swiftui.md` requires" can be read as the convention requiring a reference package, while it only requires the inert variant. This is open to misinterpretation, against `writing-style.md`.
- **Suggestion**: Rephrase, such as "that shows a `ViewModifier` with the inert variant that `### Inert variant` in `docs/conventions/swiftui.md` describes".
- **Resolution**: fixed, as suggested.

#### 1.3 Two requirements restate existing rules

- **Kind**: redundant
- **Location**: `## Requirements`, the last two bullets
- **Problem**: "The package builds without warnings" restates `swift.md` ("All changes must compile without warnings"). "`code-reference/` stays independent of the suite packages" restates "self-contained" from the goal and from `code-reference/` in `AGENTS.md`.
- **Suggestion**: Remove both bullets, or keep only what they add beyond the existing rules.
- **Resolution**: fixed, both bullets removed.

### Iteration 2

- **Found**: one wording finding, no blocker.
- **Resolved**: split the setup requirement into one sub-bullet per part.

#### 2.1 The setup requirement can be read two ways

- **Kind**: wording
- **Location**: `## Requirements`, first bullet
- **Problem**: "a `README.md` that indexes the example and sources with doc comments that explain each part" can be read as the `README.md` indexing both the example and the sources, instead of listing the sources as a third part of the setup. This is open to misinterpretation, against `writing-style.md`, which also prefers splitting items into bullets over joining them with punctuation.
- **Suggestion**: Split the parts of the setup into sub-bullets: a `Package.swift`, a `README.md` that indexes the example, sources with doc comments that explain each part.
- **Resolution**: fixed, split into sub-bullets as suggested.

### Iteration 3

- **Found**: nothing.
