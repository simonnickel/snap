# Migrate TODO and Workaround Comments

`docs/conventions/code-comments.md` replaced tagged `// TODO <xyz>:` comments with items on the TODO list, marked in source with `// TODO-<id>:`, and with workaround comments. The packages still use the old formats.

- Rewrite workarounds as workaround comments: `// TODO FB:` comments, comments starting with a Feedback number, such as `// FB19669133: …`, and doc comments with a `Workaround:` line.
- Move `// TODO finetuning:` and `// TODO idea:` comments to the package's TODO list, or drop them.
- Treat other tags, such as `macOS` or `feature`, and plain `// TODO:` comments on main the same way.
