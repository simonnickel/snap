# Color Adjust

Package: `snap-core`

## Idea

> Fix `Color.adjusted`, which returns a wrong color when an adjustment leaves the valid range of a value. Adding `0.25` to a hue of `0.9` gives a red instead of the yellow at a hue of `0.15`. Every adjustment results in a valid color.
