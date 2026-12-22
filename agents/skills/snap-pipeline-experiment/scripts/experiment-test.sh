#!/usr/bin/env bash
set -uo pipefail

# Tests how experiment.py sets up a run, in a temporary workspace as described in snap/agents/setup/test-fixture.sh.
# A stand-in replaces `claude`, so no run costs anything.
# Usage: experiment-test.sh

source "$(dirname "${BASH_SOURCE[0]}")/../../../setup/test-fixture.sh"

test_experiment() {
    local folder="$SNAP/docs/experiments/records/test"
    mkdir -p "$ROOT/bin" "$folder"
    # Prints `REPORT` if it is set, and otherwise where the session of a run reads the instructions and the skills from.
    cat > "$ROOT/bin/claude" <<'CLAUDE'
#!/bin/sh
[ "$1" = --version ] && { echo stand-in; exit; }
[ -n "$REPORT" ] && { echo "$REPORT"; exit; }
readlink .snap/AGENTS-global.md .claude/skills/snap-pipeline
printf '%s\n' "$@" > "$(dirname "$0")/arguments"
CLAUDE
    chmod +x "$ROOT/bin/claude"

    echo '[{"label": "baseline"}]' > "$folder/options.json"
    run_in "$SNAP" env PATH="$ROOT/bin:$PATH" python3 -B "$EXPERIMENT" test some-idea
    check "An option without a model and an effort is rejected" has "has no model and no effort"

    echo '[{"label": "baseline", "model": "opus", "effort": "medium"}]' > "$folder/options.json"
    run_in "$SNAP" env PATH="$ROOT/bin:$PATH" python3 -B "$EXPERIMENT" test some-idea
    check "An alias of a model is rejected" has "needs a full model id"

    echo '[{"label": "baseline", "model": "claude-opus-5-6", "effort": "hgih"}]' > "$folder/options.json"
    run_in "$SNAP" env PATH="$ROOT/bin:$PATH" python3 -B "$EXPERIMENT" test some-idea
    check "An unknown effort is rejected" has "needs an effort of"
    check "A rejected option starts no run" test ! -e "$folder/runs.jsonl"

    echo '[{"label": "baseline", "model": "claude-opus-5-6", "effort": "medium"}]' > "$folder/options.json"
    run_in "$SNAP" env PATH="$ROOT/bin:$PATH" python3 -B "$EXPERIMENT" test some-idea
    check "A run succeeds" succeeds
    check "A run reads the instructions and the skills of its own worktree" \
        test "$(cat "$folder"/results/*.json | grep -c '/\.worktrees/experiments/test/.*/agents/')" = 2
    check "A run uses the model and the effort of its option" \
        grep -qF -- "--model claude-opus-5-6 --effort medium" <<< "$(tr '\n' ' ' < "$ROOT/bin/arguments")"
    check "A run reports its result as JSON" \
        grep -qF -- "--output-format json" <<< "$(tr '\n' ' ' < "$ROOT/bin/arguments")"
    check "A run is told not to read the inputs and results of experiments in any repository" \
        grep -qF "Do not read or search \`docs/experiments/\` of any repository" "$ROOT/bin/arguments"
    check "A run starts without hooks" grep -qxF '{"disableAllHooks": true}' "$ROOT/bin/arguments"

    rm "$folder"/results/*.json
    run_in "$SNAP" env PATH="$ROOT/bin:$PATH" \
        REPORT='{"result": "Done", "total_cost_usd": 1.5, "credential_expires_at": "2027-01-01"}' \
        python3 -B "$EXPERIMENT" test some-idea
    check "The result keeps the final message and the cost" \
        test "$(python3 -c 'import json, sys; print(json.load(sys.stdin))' < "$(ls "$folder"/results/*.json)")" = \
        "{'result': 'Done', 'total_cost_usd': 1.5}"

    git -C "$SNAP" worktree add -q -b without-import "$SNAP/.worktrees/without-import"
    echo "# No import" > "$SNAP/.worktrees/without-import/AGENTS.md"
    commit_all "$SNAP/.worktrees/without-import" "Remove the import"
    echo '[{"label": "old", "model": "claude-opus-5-6", "effort": "medium", "commit": "without-import"}]' > "$folder/options.json"
    run_in "$SNAP" env PATH="$ROOT/bin:$PATH" python3 -B "$EXPERIMENT" test some-idea
    check "A commit without the import is rejected" has "has no import of .snap/"
}

create_fixture
test_experiment
finish
