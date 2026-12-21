#!/usr/bin/env bash
set -uo pipefail

# Tests setup-machine.sh in a temporary workspace, as described in test-fixture.sh.
# Usage: setup-machine-test.sh

source "$(dirname "${BASH_SOURCE[0]}")/test-fixture.sh"

test_machine() {
    run "$SETUP_MACHINE" --check
    check "--check before the setup reports problems" fails
    check "--check lists the packages without access" has "gives no access to: $CORE, $STYLE"
    check "--check changes nothing" not test -e "$SNAP/.snap" -o -e "$HOME/.claude/settings.json"

    run "$SETUP_MACHINE"
    check "The setup succeeds" succeeds
    check "It asks for a new session" has "Start a new session"
    run "$SETUP_MACHINE" --check
    check "--check after the setup reports no problem" succeeds
    run "$SETUP_MACHINE"
    check "A second run changes nothing" changed_nothing
    check "It says so" has "The machine is set up. Nothing to change."
    run "$SETUP_MACHINE" --check extra
    check "An unknown argument is rejected" has "Usage: setup-machine.sh"

    check "The workspace folder gets no files" not test -e "$WORKSPACE/AGENTS.md" -o -e "$WORKSPACE/.claude"
    check "snap/ has no change to commit" is_clean "$SNAP"
    check "A package has no change to commit" is_clean "$CORE"
    check "snap/ gets the suite skills" test -L "$SNAP/.claude/skills/snap-suite-audit"
    check "A package gets the suite skills" test -L "$CORE/.claude/skills/snap-suite-audit"
    check "A repository that is no package stays as it is" not test -e "$WORKSPACE/project/.snap"
}

test_worktree() {
    local worktree="$SNAP/.worktrees/branch"
    git -C "$SNAP" worktree add -q -b branch "$worktree"
    run "$worktree/agents/setup/setup-machine.sh"
    check "A run from a worktree is rejected" fails
    check "It names the main worktree" has "Run $SETUP_MACHINE"
    check "It changes nothing" links_to "$HOME/.claude/skills/snap-setup-project" "$SNAP/agents/setup/snap-setup-project"
}

test_packages() {
    rm -rf "$STYLE/.snap" "$STYLE/.claude"
    mv "$STYLE" "$ROOT/style"
    run "$SETUP_MACHINE" --check
    check "A missing package is reported" has "✗ The package $STYLE is missing"
    check "--check does not clone it" not test -e "$STYLE"
    run "$SETUP_MACHINE"
    check "A package that cannot be cloned is reported" has "could not be cloned to $STYLE"
    check "The rest is still set up" has "Setting up snap-core"
    mv "$ROOT/style" "$REMOTES/snap-style"
    run "$SETUP_MACHINE"
    check "A missing package is cloned and set up" test -L "$STYLE/.snap/AGENTS-suite.md"
    check "The setup succeeds with it" succeeds

    echo "# Package" > "$STYLE/AGENTS.md"
    run "$SETUP_MACHINE"
    check "A package without the import of the suite layer is reported" has "$STYLE/AGENTS.md does not import the suite layer"
    check "It is left as it is" test "$(cat "$STYLE/AGENTS.md")" = "# Package"
    git -C "$STYLE" checkout -q AGENTS.md

    echo '{' > "$SNAP/packages.json"
    run "$SETUP_MACHINE" --check
    check "An unreadable packages.json fails instead of counting as no packages" fails
    git -C "$SNAP" checkout -q packages.json
}

test_declined_approval() {
    write_approval '{hasTrustDialogAccepted: true, hasClaudeMdExternalIncludesApproved: false, hasClaudeMdExternalIncludesWarningShown: true}'
    run "$SETUP_MACHINE" --check
    check "A declined approval is a problem of the machine" has "✗ snap-core: The import of the layers was declined"
    rm "$CLAUDE_JSON"
}

# The files a user has on their own.
test_own_files() {
    local settings="$SNAP/.claude/settings.local.json"
    jq '.permissions.additionalDirectories = ["/own"] | .own = 1' "$settings" > "$ROOT/settings.json"
    cp "$ROOT/settings.json" "$settings"
    run "$SETUP_MACHINE"
    check "The access to the packages is added to own settings" \
        json "$settings" '.own == 1 and (.permissions.additionalDirectories | length == 3 and .[0] == "/own")'
    cp "$settings" "$ROOT/settings.json"
    local content
    for content in '{' '[]'; do
        echo "$content" > "$settings"
        run "$SETUP_MACHINE"
        check "Invalid settings are reported: $content" has "$settings has no valid format"
        check "Invalid settings are kept: $content" test "$(cat "$settings")" = "$content"
    done
    content='{"permissions":[]}'
    echo "$content" > "$settings"
    run "$SETUP_MACHINE"
    check "An invalid part of the settings is reported: $content" has "$settings has no valid format"
    check "An invalid part of the settings is kept: $content" json "$settings" "contains($content)"
    cp "$ROOT/settings.json" "$settings"

    rm "$HOME/.claude/skills/snap-setup-project"
    mkdir "$HOME/.claude/skills/snap-setup-project"
    run "$SETUP_MACHINE"
    check "An own skill snap-setup-project is reported" has "is no link"
    check "An own skill snap-setup-project is kept" not test -L "$HOME/.claude/skills/snap-setup-project"
}

test_hook() {
    local settings="$HOME/.claude/settings.json" status="$SNAP/agents/setup/status-project.sh" command content
    command="$(jq -r '.hooks.SessionStart[0].hooks[0].command' "$settings")"
    run_in "$CORE" sh -c "$command"
    check "The stored hook runs" json <(echo "$OUTPUT") '.systemMessage | contains("SNAP is enabled")'
    mv "$status" "$status.moved"
    run_in "$CORE" sh -c "$command"
    check "The stored hook reports a checkout that moved" json <(echo "$OUTPUT") '.systemMessage | contains("does not exist")'
    mv "$status.moved" "$status"

    echo '{"own": 1, "hooks": {"SessionStart": [{"hooks": [{"type": "command", "command": "/old/agents/setup/status-project.sh --hook"}]},
        {"hooks": [{"type": "command", "command": "own"}]}]}}' > "$settings"
    run "$SETUP_MACHINE" --check
    check "The hook of another checkout is reported" has "does not run the status hook"
    run "$SETUP_MACHINE"
    check "It is replaced and the rest is kept" json "$settings" \
        '.own == 1 and ([.hooks.SessionStart[].hooks[].command] | length == 2 and .[0] == "own" and (.[1] | contains("/old/") | not))'
    jq '.hooks.SessionStart |= reverse' "$settings" > "$ROOT/settings.json"
    cp "$ROOT/settings.json" "$settings"
    run "$SETUP_MACHINE" --check
    check "A hook of the user can follow it" has "✓ $settings runs the status hook"

    for content in '{' '{"hooks":[]}' '{"hooks":{"SessionStart":"text"}}'; do
        echo "$content" > "$settings"
        run "$SETUP_MACHINE"
        check "Invalid user settings are reported: $content" has "$settings has no valid format"
        check "Invalid user settings are kept: $content" test "$(cat "$settings")" = "$content"
    done
    rm "$settings"
}

create_fixture
# The other tests start from the machine the first one sets up.
test_machine
test_worktree
test_packages
test_declined_approval
test_hook
test_own_files
finish
