# Flow Layout

Package: `snap-style`

Tests: `swift test`.

## Idea

> Fix the position of the first item in `StyleFlowLayout`. When the first item takes up the whole width of the layout, it is placed below the top edge by the vertical spacing, so the content extends beyond the bottom of the layout.

## Loose idea

> Fix `StyleFlowLayout`. With a long item, there is sometimes a gap above the content, or the content overlaps the view below.

## Checks

- A single item starts at the top edge, whether the container is wider than the item, as wide as it or narrower.
- The size the layout reports encloses its items exactly, without extra space above the first or below the last line. This holds for one line, for several lines and when the first item is wider than the container.
- An item that fits exactly into the rest of a line, including the spacing, stays in that line.
- Items that do not fit still move to a new line, with the same spacing as before.
- Without a proposed width, such as with `fixedSize()`, the reported size also encloses the items exactly.
- The public API is unchanged.
- A test covers the fix and fails without it.
