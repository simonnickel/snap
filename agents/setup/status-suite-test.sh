#!/usr/bin/env bash
set -uo pipefail

# Tests status-suite.sh in a temporary workspace, as described in test-fixture.sh.
# Usage: status-suite-test.sh

source "$(dirname "${BASH_SOURCE[0]}")/test-fixture.sh"

STATUS_SUITE="$SNAP/agents/setup/status-suite.sh"

# Whether the row of a repository ends with a status.
row() { grep -Eq "^$1 +main +$2\$" <<< "$OUTPUT"; }

test_repositories() {
    git clone -q --bare "$SNAP" "$REMOTES/snap"
    git -C "$SNAP" remote add origin "$REMOTES/snap"
    git -C "$SNAP" fetch -q
    git -C "$SNAP" branch -q -u origin/main
    run "$STATUS_SUITE"
    check "snap/ is reported" row snap "✓ clean"
    check "Every package is reported" eval 'row snap-core "no upstream" && row snap-style "no upstream"'

    git -C "$SNAP" commit -q --allow-empty -m "Unpushed"
    echo "Text" >> "$SNAP/README.md"
    touch "$SNAP/new"
    run "$STATUS_SUITE"
    check "Open work in snap/ is reported" row snap "1 to push, 1 modified, 1 untracked"
    git -C "$SNAP" checkout -q README.md
    rm "$SNAP/new"
}

test_setup() {
    run "$STATUS_SUITE"
    check "The problems of the setup are listed" has "✗ snap: This project uses SNAP, but it is not set up here."
    echo '{' > "$SNAP/packages.json"
    run "$STATUS_SUITE"
    check "An error is listed next to another problem" has "✗ snap: " "✗ $SNAP/packages.json could not be read"
    "$SETUP_PROJECT" "$SNAP" > /dev/null
    run "$STATUS_SUITE"
    check "An error is listed without what is fine" eval 'has "✗ $SNAP/packages.json could not be read" && lacks "✓ snap is set up."'
    git -C "$SNAP" checkout -q packages.json

    "$SETUP_SUITE" --approve > /dev/null
    run "$STATUS_SUITE"
    check "A suite that is set up is reported" has "✓ The suite is set up."
    run "$STATUS_SUITE" --hook
    check "--hook prints the report as JSON" eval 'jq -e ".systemMessage | contains(\"The suite is set up.\")" <<< "$OUTPUT"'
}

create_fixture
test_repositories
test_setup
finish
