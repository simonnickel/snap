# Color Adjust

Package: `snap-core`

## Idea

> Fix `Color.adjusted`, which returns a wrong color when an adjustment leaves the valid range of a value. Adding `0.25` to a hue of `0.9` gives a red instead of the yellow at a hue of `0.15`. Every adjustment results in a valid color.

## Checks

- Adding `0.25` to a hue of `0.9` gives the color at a hue of `0.15`.
- A hue that drops below `0` gives a valid color as well.
- Saturation, brightness and alpha stay in `0...1`, with `add`, `multiply` and `replace`.
- Adjustments that stay in the range give the same color as before.
- A test covers the fix and fails without it.
