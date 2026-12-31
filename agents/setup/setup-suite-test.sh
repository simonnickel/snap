#!/usr/bin/env bash
set -uo pipefail

# Tests setup-suite.sh in a temporary workspace, as described in test-fixture.sh.
# Usage: setup-suite-test.sh

source "$(dirname "${BASH_SOURCE[0]}")/test-fixture.sh"

test_suite() {
    run "$SETUP_SUITE" --check
    check "--check before the setup reports problems" fails
    check "--check lists the packages without access" has "gives no access to: $CORE, $STYLE"
    check "--check changes nothing" not test -e "$SNAP/.snap"

    run "$SETUP_SUITE" --approve
    check "The setup succeeds" succeeds
    check "It asks for a new session" has "Start a new session"
    check "It leaves the machine to setup-machine.sh" not test -e "$HOME/.claude/skills" -o -e "$HOME/.claude/settings.json"
    run "$SETUP_SUITE" --check
    check "--check after the setup reports no problem" succeeds
    run "$SETUP_SUITE"
    check "A second run changes nothing" changed_nothing
    check "It says so" has "Suite is set up. Nothing to change."
    run "$SETUP_SUITE" --check extra
    check "An unknown argument is rejected" has "Usage: setup-suite.sh"

    check "The workspace folder gets no files" not test -e "$WORKSPACE/AGENTS.md" -o -e "$WORKSPACE/.claude"
    check "snap/ has no change to commit" is_clean "$SNAP"
    check "A package has no change to commit" is_clean "$CORE"
    check "snap/ gets the suite skills" test -L "$SNAP/.claude/skills/snap-suite-audit"
    check "A package gets the suite skills" test -L "$CORE/.claude/skills/snap-suite-audit"
    check "A repository without the import of the suite layer stays as it is" not test -e "$WORKSPACE/project/.snap"
}

test_worktree() {
    local worktree="$SNAP/.worktrees/branch"
    git -C "$SNAP" worktree add -q -b branch "$worktree"
    run "$worktree/agents/setup/setup-suite.sh"
    check "A run from a worktree is rejected" fails
    check "It names the main worktree" has "Run $SETUP_SUITE"
    check "It changes nothing" links_to "$CORE/.snap/AGENTS-global.md" "$SNAP/agents/AGENTS-global.md"
}

test_packages() {
    rm -rf "$STYLE/.snap" "$STYLE/.claude"
    mv "$STYLE" "$ROOT/style"
    run "$SETUP_SUITE" --check
    check "A missing package is reported" has "✗ The package $STYLE is missing"
    check "--check does not clone it" not test -e "$STYLE"
    run "$SETUP_SUITE"
    check "A package that cannot be cloned is reported" has "could not be cloned to $STYLE"
    check "The rest is still set up" has "Setting up snap-core"
    mv "$ROOT/style" "$REMOTES/snap-style"
    run "$SETUP_SUITE"
    check "A missing package is cloned and set up" test -L "$STYLE/.snap/AGENTS-suite.md"
    check "The setup succeeds with it" succeeds

    echo "# Package" > "$STYLE/AGENTS.md"
    run "$SETUP_SUITE"
    check "A package without the import of the suite layer is reported" has "$STYLE/AGENTS.md does not import the suite layer"
    check "It is left as it is" test "$(cat "$STYLE/AGENTS.md")" = "# Package"
    git -C "$STYLE" checkout -q AGENTS.md

    echo '{' > "$SNAP/packages.json"
    run "$SETUP_SUITE" --check
    check "An unreadable packages.json fails instead of counting as no packages" fails
    check "It is reported as a problem" has "✗ $SNAP/packages.json could not be read"
    git -C "$SNAP" checkout -q packages.json
}

test_other_repository() {
    local experiments="$WORKSPACE/snap-experiments"
    create_repository "$experiments" "$SNAP/package-template/AGENTS.md"
    run "$SETUP_SUITE" --check
    check "A repository of the suite that is no package is checked" has "✗ snap-experiments: " "gives no access to: $experiments"
    run "$SETUP_SUITE" --approve
    check "It is set up" test -L "$experiments/.claude/skills/snap-suite-audit"
    run "$SETUP_SUITE" --check
    check "It has no problem afterwards" succeeds
}

test_approval() {
    write_approval '{hasTrustDialogAccepted: true, hasClaudeMdExternalIncludesApproved: false, hasClaudeMdExternalIncludesWarningShown: true}'
    run "$SETUP_SUITE" --check
    check "A missing approval is a problem of the suite" has "✗ snap-core: Import of the layers is not approved"
    run "$SETUP_SUITE"
    check "The setup does not approve on its own" fails
    run "$SETUP_SUITE" --approve
    check "--approve approves every package" json "$CLAUDE_JSON" '[.projects[].hasClaudeMdExternalIncludesApproved] == [true, true]'
    run "$SETUP_SUITE" --check --approve
    check "--check does not approve" has "Usage: setup-suite.sh"
}

# The files a user has on their own.
test_own_files() {
    local settings="$SNAP/.claude/settings.local.json"
    jq '.permissions.additionalDirectories = ["/own"] | .own = 1' "$settings" > "$ROOT/settings.json"
    cp "$ROOT/settings.json" "$settings"
    run "$SETUP_SUITE"
    check "The access to the packages is added to own settings" \
        json "$settings" '.own == 1 and (.permissions.additionalDirectories | length == 3 and .[0] == "/own")'
    cp "$settings" "$ROOT/settings.json"
    local content
    for content in '{' '[]'; do
        echo "$content" > "$settings"
        run "$SETUP_SUITE"
        check "Invalid settings are reported: $content" has "$settings has no valid format"
        check "Invalid settings are kept: $content" test "$(cat "$settings")" = "$content"
    done
    content='{"permissions":[]}'
    echo "$content" > "$settings"
    run "$SETUP_SUITE"
    check "An invalid part of the settings is reported: $content" has "$settings has no valid format"
    check "An invalid part of the settings is kept: $content" json "$settings" "contains($content)"
    cp "$ROOT/settings.json" "$settings"
}

create_fixture
# The other tests start from the suite the first one sets up.
test_suite
test_worktree
test_packages
test_approval
test_own_files
test_other_repository
finish
