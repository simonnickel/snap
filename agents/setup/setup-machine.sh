#!/usr/bin/env bash
set -euo pipefail

# Sets up a machine for SNAP with the checkout it runs from, as described in snap/docs/suite/agent-setup.md. It has to be
# the main worktree of the checkout, since the machine would break once another worktree is removed.
# Run by the user, once per machine and after a skill is added or removed:
# - Links the skill snap-setup-project into ~/.claude/skills/ and adds the status hook to ~/.claude/settings.json.
# - Sets up snap/ and every package next to it with setup-project.sh, since their links are local and missing in a
#   clone. This saves running the skill snap-setup-project in each of them.
# - Gives sessions in snap/ access to the packages.
# Usage: setup-machine.sh [--check]
#   --check  Report what differs from the expected setup without changing anything.

CHECK_ONLY=false
case "${1:-}" in
    "") ;;
    --check) CHECK_ONLY=true ;;
    *) echo "Usage: $(basename "$0") [--check]" >&2; exit 2 ;;
esac

SETUP_DIR="$(cd -P "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SNAP_DIR="$(cd -P "$SETUP_DIR/../.." && pwd)"
SETUP_PROJECT="$SETUP_DIR/snap-setup-project/scripts/setup-project.sh"
MAIN_DIR="$(cd -P "$(git -C "$SNAP_DIR" worktree list --porcelain | sed -n '1s/^worktree //p')" && pwd)"
if [[ "$SNAP_DIR" != "$MAIN_DIR" ]]; then
    echo "✗ $SNAP_DIR is a worktree. Run $MAIN_DIR/agents/setup/setup-machine.sh, since the whole machine would point to the worktree." >&2
    exit 1
fi
WORKSPACE_DIR="$(dirname "$SNAP_DIR")"

PROBLEMS=0

ok() { echo "✓ $1"; }
fixed() { echo "+ $1"; }
problem() { echo "✗ $1"; PROBLEMS=$((PROBLEMS + 1)); }

# MARK: - Machine

skill="$HOME/.claude/skills/snap-setup-project"
if [[ -L "$skill" && "$(readlink "$skill")" == "$SETUP_DIR/snap-setup-project" ]]; then
    ok "$skill links to $SETUP_DIR/snap-setup-project"
elif [[ -e "$skill" && ! -L "$skill" ]]; then
    problem "$skill is no link. Move it away and re-run."
elif $CHECK_ONLY; then
    problem "$skill does not link to $SETUP_DIR/snap-setup-project"
else
    mkdir -p "$(dirname "$skill")"
    ln -sfn "$SETUP_DIR/snap-setup-project" "$skill"
    fixed "$skill linked to $SETUP_DIR/snap-setup-project"
fi

# The hook runs in every project of the machine. It reports itself once the checkout moved, since the script moves with it.
user_settings="$HOME/.claude/settings.json"
hook="$(jq -n --arg status "$SETUP_DIR/status.sh" '
    {systemMessage: "SNAP status\n✗ The status script does not exist. Run agents/setup/setup-machine.sh in the checkout of snap/."} as $missing
    | {
        type: "command",
        command: "S=\($status | @sh); if [ -x \"$S\" ]; then \"$S\" --hook; else printf %s \($missing | tojson | @sh); fi",
        timeout: 30,
        statusMessage: "Checking SNAP status..."
    }')"
# Finds a status hook of any checkout.
is_status_hook='(.command // "") | contains("/agents/setup/status.sh")'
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
    ok "$user_settings runs the status hook"
elif $CHECK_ONLY; then
    problem "$user_settings does not run the status hook of $SETUP_DIR"
else
    echo "$updated" > "$user_settings"
    fixed "$user_settings runs the status hook"
fi

# MARK: - Repositories

is_package() { grep -q '^@\.snap/AGENTS-suite\.md' "$1/AGENTS.md" 2> /dev/null; }

# snap/ and every repository of the workspace folder whose AGENTS.md imports the suite layer, set up with this checkout.
PACKAGES=()
for dir in "$WORKSPACE_DIR"/*/; do
    dir="$(cd -P "$dir" && pwd)"
    [[ -e "$dir/.git" ]] || continue
    if [[ "$dir" != "$SNAP_DIR" ]]; then
        is_package "$dir" || continue
        PACKAGES+=("$dir")
    fi
    if $CHECK_ONLY; then
        if output="$("$SETUP_PROJECT" --check --checkout "$SNAP_DIR" "$dir" 2>&1)"; then
            ok "$(basename "$dir") is set up"
        else
            while IFS= read -r line; do problem "$(basename "$dir"): ${line#✗ }"; done < <(grep '^✗ ' <<< "$output" || echo "$output")
        fi
    else
        echo "Setting up $(basename "$dir"):"
        "$SETUP_PROJECT" --checkout "$SNAP_DIR" "$dir" | sed 's/^/  /' || problem "$(basename "$dir") is not fully set up, see above"
    fi
done

# MARK: - Access to the packages

# Lets a session in snap/ work in every package, in the local settings, which reach every worktree of snap/.
settings="$SNAP_DIR/.claude/settings.local.json"
packages="$(printf '%s\n' ${PACKAGES[@]+"${PACKAGES[@]}"} | jq -Rn '[inputs | select(length > 0)]')"
content="$([[ -s "$settings" ]] && cat "$settings" || echo '{}')"
if ! missing="$(jq -r --argjson packages "$packages" '
        ($packages - (.permissions.additionalDirectories // []))[]' <<< "$content" 2> /dev/null)"; then
    problem "$settings has no valid format, so the access to the packages is unknown. Fix it and re-run."
elif [[ -z "$missing" ]]; then
    ok "$settings gives access to every package"
elif $CHECK_ONLY; then
    problem "$settings gives no access to: ${missing//$'\n'/, }"
else
    mkdir -p "$(dirname "$settings")"
    updated="$(jq --argjson packages "$packages" '
        .permissions.additionalDirectories |= (. // []) + ($packages - (. // []))' <<< "$content")"
    echo "$updated" > "$settings"
    fixed "$settings gives access to: ${missing//$'\n'/, }"
fi

if [[ $PROBLEMS -gt 0 ]]; then
    echo "$PROBLEMS problem(s) found."
    exit 1
fi
$CHECK_ONLY || echo "Done. Start a new session to load the setup."
