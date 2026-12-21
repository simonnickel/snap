#!/usr/bin/env bash
set -uo pipefail

# Tests how experiment.py sets up a run, in a temporary workspace as described in snap/agents/setup/test-fixture.sh.
# A stand-in replaces `claude`, so no run costs anything. It does not test the comparison.
# Usage: experiment-test.sh

source "$(dirname "${BASH_SOURCE[0]}")/../../../setup/test-fixture.sh"

test_experiment() {
    local folder="$SNAP/docs/pipeline/experiments/test"
    mkdir -p "$ROOT/bin" "$folder"
    # Prints where the session of a run reads the instructions and the skills from.
    cat > "$ROOT/bin/claude" <<'CLAUDE'
#!/bin/sh
[ "$1" = --version ] && { echo stand-in; exit; }
readlink .snap/AGENTS-global.md .claude/skills/snap-pipeline
printf '%s\n' "$@" > "$(dirname "$0")/arguments"
CLAUDE
    chmod +x "$ROOT/bin/claude"

    echo '[{"label": "baseline"}]' > "$folder/options.json"
    run_in "$SNAP" env PATH="$ROOT/bin:$PATH" python3 -B "$EXPERIMENT" run test some-idea
    check "A run succeeds" succeeds
    check "A run reads the instructions and the skills of its own worktree" \
        test "$(grep -c '/\.worktrees/experiments/test/.*/agents/' <<< "$OUTPUT")" = 2
    check "A run starts without hooks" grep -qxF '{"disableAllHooks": true}' "$ROOT/bin/arguments"

    git -C "$SNAP" worktree add -q -b without-import "$SNAP/.worktrees/without-import"
    echo "# No import" > "$SNAP/.worktrees/without-import/AGENTS.md"
    commit_all "$SNAP/.worktrees/without-import" "Remove the import"
    echo '[{"label": "old", "commit": "without-import"}]' > "$folder/options.json"
    run_in "$SNAP" env PATH="$ROOT/bin:$PATH" python3 -B "$EXPERIMENT" run test some-idea
    check "A commit without the import is rejected" has "has no import of .snap/"
}

create_fixture
test_experiment
finish
