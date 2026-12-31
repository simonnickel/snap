# Review

What a review looks for, in a code change or in written content.

## Each finding

- Check it against the source. Drop one that turns out to be intentional.
- Keep one of doubtful value and state the doubt. Whether it is worth a change is decided when it is resolved.

## Code

- **Build**: the change does not build, builds with warnings or a test fails.
- **Conventions**: a violation of a convention.
- **Correctness**: wrong or incomplete behavior, also together with existing code, a missed edge case, error handling or concurrency. The finding names the input or situation in which it goes wrong.
- **Maintainability**: code that is hard to follow, logic that is repeated or a solution where a simpler one would work.
- **Tests**: behavior the change adds or fixes without a test, or a test that states the current behavior instead of the intended one.
- **Documentation**: documentation or a comment the change makes outdated.

## Content

Written content covers documentation, comments, AGENTS.md, README, skills and similar.

### Each file

- **Language**: typos, misspelled words and grammatical errors.
- **Wording**: issues against `writing-style.md`.
- **Leftovers**: placeholder text or unresolved markers.
- **Conventions**: code samples that violate them.
- **Misplaced**: content that belongs in another file or section, following `snap/docs/documentation.md`.
- **Redundant**: content already covered elsewhere, including in the same file.
- **Missing context**: content that cannot be understood without context it does not contain or reference.
- **Self-contradiction**: parts of the file that contradict each other.
- **Overcomplicated**: a rule, step or exception where a simpler one would cover the cases that matter.
- **Wrong effect**: a rule, step or code sample that gives the wrong result when tried on a real example, such as a sample in the place a reader would put it.

### Against the source

When content describes code or another source:

- **Missing**: content the source calls for that the file lacks.
- **Outdated**: claims, symbols, paths, code samples or links that no longer match the source.

### Across files

When several files are reviewed together:

- **Duplication**: the same content in more than one place.
- **Overlap**: content or workflows that partly cover the same topic.
- **Contradictions**: statements that disagree.
- **Inconsistent terms**: one concept named differently.
