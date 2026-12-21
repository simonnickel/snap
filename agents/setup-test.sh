#!/usr/bin/env bash
set -uo pipefail

# Tests setup.sh in a temporary workspace, as described in test-fixture.sh.
# Usage: setup-test.sh

source "$(dirname "${BASH_SOURCE[0]}")/setup/test-fixture.sh"

test_machine() {
    run "$SETUP" --check
    check "--check before the setup reports problems" fails
    check "--check lists the packages without access" has "gives no access to: $CORE, $STYLE"
    check "--check changes nothing" not test -e "$SNAP/.snap" -o -e "$HOME/.claude/CLAUDE.md"

    run "$SETUP"
    check "The setup succeeds" succeeds
    run "$SETUP" --check
    check "--check after the setup reports no problem" succeeds
    run "$SETUP"
    check "A second run changes nothing" changed_nothing

    check "The workspace folder gets no files" not test -e "$WORKSPACE/AGENTS.md" -o -e "$WORKSPACE/.claude"
    check "snap/ has no change to commit" is_clean "$SNAP"
    check "A package has no change to commit" is_clean "$CORE"
    check "snap/ gets the suite skills" test -L "$SNAP/.claude/skills/snap-suite-check"
    check "A package gets the suite skills" test -L "$CORE/.claude/skills/snap-suite-check"
    check "A repository that is no package stays as it is" not test -e "$WORKSPACE/project/.snap"
}

test_declined_approval() {
    write_approval '{hasTrustDialogAccepted: true, hasClaudeMdExternalIncludesApproved: false, hasClaudeMdExternalIncludesWarningShown: true}'
    run "$SETUP" --check
    check "A declined approval is a problem of the machine" has "✗ snap-core: The import of the layers was declined"
    rm "$CLAUDE_JSON"
}

test_content_of_the_user() {
    local settings="$SNAP/.claude/settings.local.json"
    jq '.permissions.additionalDirectories = ["/own"] | .own = 1' "$settings" > "$ROOT/settings.json"
    cp "$ROOT/settings.json" "$settings"
    run "$SETUP"
    check "The access to the packages is added to own settings" \
        json "$settings" '.own == 1 and (.permissions.additionalDirectories | length == 3 and .[0] == "/own")'
    cp "$settings" "$ROOT/settings.json"
    local content
    for content in '{' '[]'; do
        echo "$content" > "$settings"
        run "$SETUP"
        check "Invalid settings are reported: $content" has "has no valid format"
        check "Invalid settings are kept: $content" test "$(cat "$settings")" = "$content"
    done
    content='{"permissions":[]}'
    echo "$content" > "$settings"
    run "$SETUP"
    check "An invalid part of the settings is reported: $content" has "has no valid format"
    check "An invalid part of the settings is kept: $content" json "$settings" "contains($content)"
    cp "$ROOT/settings.json" "$settings"

    rm "$HOME/.claude/CLAUDE.md"
    echo "Own" > "$HOME/.claude/CLAUDE.md"
    run "$SETUP"
    check "An own ~/.claude/CLAUDE.md is reported" has "is no link"
    check "An own ~/.claude/CLAUDE.md is kept" test "$(cat "$HOME/.claude/CLAUDE.md")" = "Own"
}

create_fixture
# The other tests start from the machine the first one sets up.
test_machine
test_declined_approval
test_content_of_the_user
finish
