#!/usr/bin/env bash
set -euo pipefail

# Sets up a machine for SNAP with the checkout it runs from, as described in snap/docs/suite/agent-setup.md. It has to be
# the main worktree of the checkout, since the machine would break once another worktree is removed.
# Run by the user:
# - Links the skill snap-setup-project into ~/.claude/skills/, so every project of the machine can enable SNAP.
# - Adds the status hook to ~/.claude/settings.json, so every project of the machine reports the status of SNAP.
# Usage: setup-machine.sh [--check]
#   --check  Report what differs from the expected setup without changing anything.

usage() { echo "Usage: $(basename "$0") [--check]" >&2; exit 2; }

CHECK_ONLY=false
while [[ $# -gt 0 ]]; do
    case "$1" in
        --check) CHECK_ONLY=true ;;
        *) usage ;;
    esac
    shift
done

SCRIPT_DIR="$(cd -P "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CHECKOUT="$(cd -P "$SCRIPT_DIR/../.." && pwd)"
MAIN="$(cd -P "$(git -C "$CHECKOUT" worktree list --porcelain | sed -n '1s/^worktree //p')" && pwd)"
if [[ "$CHECKOUT" != "$MAIN" ]]; then
    echo "✗ $CHECKOUT is a worktree. Run $MAIN/agents/setup/setup-machine.sh, since the whole machine would point to the worktree." >&2
    exit 1
fi

PROBLEMS=0
CHANGED=false

ok() { echo "✓ $1"; }
changed() { echo "+ $1"; CHANGED=true; }
problem() { echo "✗ $1"; PROBLEMS=$((PROBLEMS + 1)); }

# With --check, reports a deviation from the setup as a problem. Otherwise reports its fix and returns 0, so the caller
# makes it.
fixes() {
    local deviation="$1" fix="$2"
    if $CHECK_ONLY; then
        problem "$deviation"
        return 1
    fi
    changed "$fix"
}

skill="$HOME/.claude/skills/snap-setup-project"
if [[ -L "$skill" && "$(readlink "$skill")" == "$SCRIPT_DIR/snap-setup-project" ]]; then
    ok "$skill links to $SCRIPT_DIR/snap-setup-project."
elif [[ -e "$skill" && ! -L "$skill" ]]; then
    problem "$skill is no link. Move it away and re-run."
elif fixes "$skill does not link to $SCRIPT_DIR/snap-setup-project." "Linked $skill to $SCRIPT_DIR/snap-setup-project."; then
    mkdir -p "$(dirname "$skill")"
    ln -sfn "$SCRIPT_DIR/snap-setup-project" "$skill"
fi

# The hook runs in every project of the machine. It reports itself once the checkout moved, since the script moves with
# it.
user_settings="$HOME/.claude/settings.json"
hook="$(jq -n --arg status "$SCRIPT_DIR/status-project.sh" '
    {systemMessage: "SNAP status\n✗ The status script does not exist. Run agents/setup/setup-machine.sh in the checkout of snap/."} as $missing
    | {
        type: "command",
        command: "S=\($status | @sh); if [ -x \"$S\" ]; then \"$S\" --hook; else printf %s \($missing | tojson | @sh); fi",
        timeout: 30,
        statusMessage: "Checking SNAP status..."
    }')"
# Finds a status hook of any checkout.
is_status_hook='(.command // "") | contains("/agents/setup/status-project.sh")'
content="$([[ -s "$user_settings" ]] && cat "$user_settings" || echo '{}')"
# Replaces a status hook of another checkout and keeps every other hook.
if ! updated="$(jq --argjson hook "$hook" '
        .hooks.SessionStart = (
            [(.hooks.SessionStart // [])[]
                | .hooks = [(.hooks // [])[] | select('"$is_status_hook"' | not)]
                | select(.hooks | length > 0)]
            + [{hooks: [$hook]}])' \
        <<< "$content" 2> /dev/null)"; then
    problem "$user_settings has no valid format, so the status hook is unknown. Fix it and re-run."
elif jq -e --argjson hook "$hook" '[.hooks.SessionStart[]?.hooks[]? | select('"$is_status_hook"')] == [$hook]' <<< "$content" > /dev/null; then
    ok "$user_settings runs the status hook."
elif fixes "$user_settings does not run the status hook of $CHECKOUT." "Added the status hook to $user_settings."; then
    echo "$updated" > "$user_settings"
fi

if [[ $PROBLEMS -gt 0 ]]; then
    echo "$PROBLEMS problem(s) found."
    exit 1
fi
if $CHANGED; then
    echo "Done. Start a new session to load the setup."
elif ! $CHECK_ONLY; then
    echo "✓ The machine is set up. Nothing to change."
fi
