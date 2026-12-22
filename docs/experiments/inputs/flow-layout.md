# Flow Layout

Package: `snap-style`

## Idea

> Fix the position of the first item in `StyleFlowLayout`. When the layout is only as wide as its content, the first item is placed below the top edge by the vertical spacing, so the content extends beyond the bottom of the layout.

## Checks

- A single item starts at the top edge, whether the container is wider than the item, as wide as it or narrower.
- All items lie within the size the layout reports, for one line and for several lines.
- An item that fits exactly into the rest of a line, including the spacing, stays in that line.
- Items that do not fit still move to a new line, with the same spacing as before.
- Without a proposed width, such as with `fixedSize()`, the layout reports a size that contains all of its items.
- The public API is unchanged.
- A test covers the fix and fails without it.
