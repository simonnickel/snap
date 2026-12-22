#!/usr/bin/env bash
set -uo pipefail

# Tests setup-machine.sh in a temporary workspace, as described in test-fixture.sh.
# Usage: setup-machine-test.sh

source "$(dirname "${BASH_SOURCE[0]}")/test-fixture.sh"

test_machine() {
    run "$SETUP_MACHINE" --check
    check "--check before the setup reports problems" fails
    check "--check lists the missing link of the skill" has "snap-setup-project does not link to"
    check "--check changes nothing" not test -e "$HOME/.claude/skills" -o -e "$HOME/.claude/settings.json"

    run "$SETUP_MACHINE"
    check "The setup succeeds" succeeds
    check "It asks for a new session" has "Start a new session"
    check "It links the skill" links_to "$HOME/.claude/skills/snap-setup-project" "$SNAP/agents/setup/snap-setup-project"
    run "$SETUP_MACHINE" --check
    check "--check after the setup reports no problem" succeeds
    run "$SETUP_MACHINE"
    check "A second run changes nothing" changed_nothing
    check "It says so" has "The machine is set up. Nothing to change."
    run "$SETUP_MACHINE" --check extra
    check "An unknown argument is rejected" has "Usage: setup-machine.sh"

    check "snap/ is not set up" not test -e "$SNAP/.snap"
    check "A package is not set up" not test -e "$CORE/.snap"
    check "The workspace folder gets no files" not test -e "$WORKSPACE/AGENTS.md" -o -e "$WORKSPACE/.claude"
}

test_worktree() {
    local worktree="$SNAP/.worktrees/branch"
    git -C "$SNAP" worktree add -q -b branch "$worktree"
    run "$worktree/agents/setup/setup-machine.sh"
    check "A run from a worktree is rejected" fails
    check "It names the main worktree" has "Run $SETUP_MACHINE"
    check "It changes nothing" links_to "$HOME/.claude/skills/snap-setup-project" "$SNAP/agents/setup/snap-setup-project"
}

test_own_skill() {
    rm "$HOME/.claude/skills/snap-setup-project"
    mkdir "$HOME/.claude/skills/snap-setup-project"
    run "$SETUP_MACHINE"
    check "An own skill snap-setup-project is reported" has "is no link"
    check "An own skill snap-setup-project is kept" not test -L "$HOME/.claude/skills/snap-setup-project"
    rmdir "$HOME/.claude/skills/snap-setup-project"
    run "$SETUP_MACHINE"
}

test_hook() {
    local settings="$HOME/.claude/settings.json" status="$SNAP/agents/setup/status-project.sh" command content
    command="$(jq -r '.hooks.SessionStart[0].hooks[0].command' "$settings")"
    run_in "$WORKSPACE/project" sh -c "$command"
    check "The stored hook runs" json <(echo "$OUTPUT") '.systemMessage | startswith("SNAP status") and (contains("does not exist") | not)'
    mv "$status" "$status.moved"
    run_in "$WORKSPACE/project" sh -c "$command"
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
test_own_skill
test_hook
finish
