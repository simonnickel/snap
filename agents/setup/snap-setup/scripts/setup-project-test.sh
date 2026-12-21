#!/usr/bin/env bash
set -uo pipefail

# Tests setup-project.sh in a temporary workspace, as described in snap/agents/setup/test-fixture.sh.
# Usage: setup-project-test.sh

source "$(dirname "${BASH_SOURCE[0]}")/../../test-fixture.sh"

test_approval() {
    write_approval '{hasTrustDialogAccepted: true, hasClaudeMdExternalIncludesApproved: true}'
    run "$SETUP_PROJECT" --check "$CORE"
    check "An approved import is reported" has "✓ The import of the layers is approved."
    write_approval '{hasTrustDialogAccepted: true}'
    run "$SETUP_PROJECT" --check "$CORE"
    check "A missing key is reported" has "Its format may have changed"
    write_approval '{hasTrustDialogAccepted: true, hasClaudeMdExternalIncludesApproved: false, hasClaudeMdExternalIncludesWarningShown: false}'
    run "$SETUP_PROJECT" --check "$CORE"
    check "An unanswered approval is reported" has "not approved yet"
    check "An unanswered approval is no problem" succeeds

    write_approval '{hasTrustDialogAccepted: true, hasClaudeMdExternalIncludesApproved: false, hasClaudeMdExternalIncludesWarningShown: true}'
    run "$SETUP_PROJECT" --keep-approval "$CORE"
    check "--keep-approval reports a declined approval" has "was declined"
    check "--keep-approval keeps it" json "$CLAUDE_JSON" '.projects[].hasClaudeMdExternalIncludesWarningShown'
    run "$SETUP_PROJECT" "$CORE"
    check "Setting up resets a declined approval" json "$CLAUDE_JSON" '.projects[].hasClaudeMdExternalIncludesWarningShown == false'
    check "It announces the question of the next session" has "The next session asks"
    check "It keeps the rest of the file" json "$CLAUDE_JSON" '.other == 1'

    write_approval '{hasClaudeMdExternalIncludesApproved: false, hasClaudeMdExternalIncludesWarningShown: true}'
    mv "$CLAUDE_JSON" "$ROOT/linked.json"
    ln -s "$ROOT/linked.json" "$CLAUDE_JSON"
    run "$SETUP_PROJECT" "$CORE"
    check "A linked file stays a link" test -L "$CLAUDE_JSON"
    check "The file it points to is reset" json "$ROOT/linked.json" '.projects[].hasClaudeMdExternalIncludesWarningShown == false'
    rm "$CLAUDE_JSON"

    echo '{' > "$CLAUDE_JSON"
    run "$SETUP_PROJECT" --check "$CORE"
    check "An unreadable file is reported" has "could not be read"
    rm "$CLAUDE_JSON"
}

test_enabling() {
    local project="$WORKSPACE/project" file="$WORKSPACE/project/AGENTS.md"
    chmod 644 "$file"
    run "$SETUP_PROJECT" "$project"
    check "The import is added above the content" \
        test "$(cat "$file")" = "$(printf '@.snap/AGENTS-global.md\n\n# Project')"
    check "The permissions of the file are kept" test "$(stat -f %Lp "$file")" = 644
    check "A project outside the suite gets no suite skill" not test -e "$project/.claude/skills/snap-suite-check"

    project="$WORKSPACE/not-enabled"
    git -C "$project" worktree add -q -b enable "$project/.worktrees/enable"
    run "$SETUP_PROJECT" "$project/.worktrees/enable"
    check "A worktree is enabled" test -L "$project/.worktrees/enable/.snap/AGENTS-global.md"
    check "Its main worktree gets the hook" json "$project/.claude/settings.local.json" '.hooks.SessionStart | length == 1'
    check "Its main worktree gets no links without the import" not test -e "$project/.snap"
}

test_worktrees_of_snap() {
    local worktree="$SNAP/.worktrees/branch"
    git -C "$SNAP" worktree add -q -b branch "$worktree"
    rm -rf "$SNAP/.snap" "$SNAP/.claude/skills"
    run "$SETUP_PROJECT" --keep-approval --checkout "$worktree/docs" "$worktree"
    check "A worktree can read itself" links_to "$worktree/.snap/AGENTS-global.md" "$worktree/agents/AGENTS-global.md"
    check "It needs no approval then" lacks "The next session asks"
    check "A main checkout that is not set up still reads itself" \
        links_to "$SNAP/.snap/AGENTS-global.md" "$SNAP/agents/AGENTS-global.md"
    run "$SETUP_PROJECT" --checkout "$SNAP" "$worktree"
    check "A change of the checkout is reported" has "changes from $worktree to $SNAP" "The next session asks"
}

test_repair() {
    local settings="$STYLE/.claude/settings.local.json"
    rm "$STYLE/.claude/skills/snap-reflect"
    ln -s /nowhere/agents/skills/snap-old "$STYLE/.claude/skills/snap-old"
    run "$SETUP_PROJECT" --check "$STYLE"
    check "Broken links of skills are reported" has "The skill snap-reflect has no link" "snap-old points to /nowhere"

    jq '.hooks.SessionStart[0].hooks[0].command = "/old/agents/setup/status.sh --hook"
        | .hooks.SessionStart += [{hooks: [{type: "command", command: "own"}]}]' "$settings" > "$ROOT/settings.json"
    cp "$ROOT/settings.json" "$settings"
    run "$SETUP_PROJECT" "$STYLE"
    run "$SETUP_PROJECT" --check "$STYLE"
    check "Setting up again repairs the links and the hook" has "✓ The local files are set up."
    check "It keeps a hook of the user" grep -q '"own"' "$settings"
    check "It replaces the hook of another checkout" not grep -q "/old/" "$settings"

    ln -sfn "$ROOT/gone/agents/AGENTS-global.md" "$STYLE/.snap/AGENTS-global.md"
    run "$SETUP_PROJECT" --check "$STYLE"
    check "A checkout that is gone is reported" has "$ROOT/gone does not exist"
    check "It is reported only once" test "$(grep -c '^✗' <<< "$OUTPUT")" = 1
    run "$SETUP_PROJECT" "$STYLE"
    run "$SETUP_PROJECT" --check "$STYLE"
    check "Setting up again points to an existing checkout" has "✓ The local files are set up."

    echo "Text" > "$WORKSPACE/CLAUDE.md"
    run "$SETUP_PROJECT" --check "$STYLE"
    check "A CLAUDE.md that keeps AGENTS.md from loading is reported" has "$WORKSPACE/CLAUDE.md in a parent folder"
    rm "$WORKSPACE/CLAUDE.md"

    echo "# Package" > "$STYLE/AGENTS.md"
    run "$SETUP_PROJECT" --check "$STYLE"
    check "A missing import is reported" has "its AGENTS.md does not import it"
    git -C "$STYLE" checkout -q AGENTS.md
    rm -rf "$STYLE/.snap"
    run "$SETUP_PROJECT" --check "$STYLE"
    check "A clone that is not set up is reported" has "it is not set up here"
}

test_invalid_hooks() {
    local settings="$STYLE/.claude/settings.local.json" content
    for content in '{"hooks":[]}' '{"hooks":{"SessionStart":"text"}}'; do
        echo "$content" > "$settings"
        run "$SETUP_PROJECT" "$STYLE"
        check "An invalid part of the settings is reported: $content" has "has no valid format"
        check "An invalid part of the settings is kept: $content" json "$settings" "contains($content)"
    done
}

create_fixture
for repository in "$SNAP" "$CORE" "$STYLE"; do
    "$SETUP_PROJECT" "$repository" > /dev/null
done
test_approval
test_enabling
test_worktrees_of_snap
test_repair
test_invalid_hooks
finish
