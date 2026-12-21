#!/usr/bin/env bash
set -euo pipefail

# Applies the setup of the machine and the workspace folder described in snap/docs/suite/agent-setup.md,
# from the checkout it runs from.
# Usage: setup.sh [--check]
#   --check  Report what differs from the expected setup without changing anything.

CHECK_ONLY=false
case "${1:-}" in
    "") ;;
    --check) CHECK_ONLY=true ;;
    *) echo "Usage: $(basename "$0") [--check]" >&2; exit 2 ;;
esac

AGENTS_DIR="$(cd -P "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SNAP_DIR="$(dirname "$AGENTS_DIR")"
SETUP_DIR="$AGENTS_DIR/setup"
SETUP_PROJECT="$SETUP_DIR/snap-setup/scripts/setup-project.sh"
# The workspace folder holds the main worktree of snap/, also when the script runs from another worktree.
MAIN_DIR="$(git -C "$SNAP_DIR" worktree list --porcelain | sed -n '1s/^worktree //p')"
WORKSPACE_DIR="$(cd -P "$(dirname "$MAIN_DIR")" && pwd)"
SNAP_RELATIVE="${SNAP_DIR#"$WORKSPACE_DIR"/}"

PROBLEMS=0

ok() { echo "✓ $1"; }
fixed() { echo "+ $1"; }
problem() { echo "✗ $1"; PROBLEMS=$((PROBLEMS + 1)); }

# Links a path the setup owns to its target. A folder in its place is replaced, a regular file only where it is owned.
ensure_link() {
    local path="$1" target="$2" owned_file="$3" hint="$4"
    if [[ -L "$path" && "$(readlink "$path")" == "$target" ]]; then
        ok "$path links to $target"
    elif [[ -f "$path" && ! -L "$path" ]] && ! $owned_file; then
        problem "$path is a regular file. $hint"
    elif $CHECK_ONLY; then
        problem "$path does not link to $target"
    else
        mkdir -p "$(dirname "$path")"
        # A link created inside an existing folder would leave the folder in place.
        [[ -L "$path" ]] || rm -rf "$path"
        ln -sfn "$target" "$path"
        fixed "$path linked to $target"
    fi
}

# MARK: - Machine

# ~/.claude/CLAUDE.md holds only the check. A regular file may hold instructions of the user, so it is never replaced.
ensure_link "$HOME/.claude/CLAUDE.md" "$SETUP_DIR/check.md" false \
    "Move its instructions elsewhere, remove it and re-run."
ensure_link "$HOME/.claude/skills/snap-setup" "$SETUP_DIR/snap-setup" true ""

# MARK: - Workspace folder

workspace_file="$WORKSPACE_DIR/AGENTS.md"
workspace_content="@$SNAP_RELATIVE/agents/AGENTS-global.md

@$SNAP_RELATIVE/agents/AGENTS-shared.md"
if [[ -f "$workspace_file" && ! -L "$workspace_file" && "$(cat "$workspace_file")" == "$workspace_content" ]]; then
    ok "$workspace_file imports the global and the suite layer"
elif $CHECK_ONLY; then
    problem "$workspace_file does not import only the global and the suite layer of $SNAP_DIR"
else
    rm -rf "$workspace_file"
    echo "$workspace_content" > "$workspace_file"
    fixed "$workspace_file written"
fi

ensure_link "$WORKSPACE_DIR/.claude/skills" "$AGENTS_DIR/skills" true ""
# A regular settings file may hold settings of the user, so it is never replaced.
ensure_link "$WORKSPACE_DIR/.claude/settings.json" "$SETUP_DIR/workspace-settings.json" false \
    "Move its settings into snap/agents/setup/workspace-settings.json, remove it and re-run."

# MARK: - Repositories

# snap/ and every repository of the workspace folder whose origin is listed in packages.json, set up with this checkout.
for dir in "$WORKSPACE_DIR"/*/; do
    dir="${dir%/}"
    [[ -e "$dir/.git" ]] || continue
    [[ "$(cd -P "$dir" && pwd)" == "$(cd -P "$MAIN_DIR" && pwd)" ]] \
        || "$SETUP_PROJECT" --check-package --checkout "$SNAP_DIR" "$dir" > /dev/null 2>&1 \
        || continue
    if $CHECK_ONLY; then
        if output="$("$SETUP_PROJECT" --check --checkout "$SNAP_DIR" "$dir" 2>&1)"; then
            ok "$(basename "$dir") is set up"
            continue
        fi
        # In the state enabled, only the lines marked ✗ are problems. Otherwise the state itself is the problem.
        state="$(sed -n 's/^State: //p' <<< "$output" | head -n 1)"
        while IFS= read -r line; do
            case "$line" in
                "State: "*|"Checkout: "*|"✓ "*) ;;
                "✗ "*) problem "$(basename "$dir"): ${line#✗ }" ;;
                *) [[ "$state" == "enabled" ]] || problem "$(basename "$dir"): $line" ;;
            esac
        done <<< "$output"
    else
        echo "Setting up $(basename "$dir"):"
        "$SETUP_PROJECT" --checkout "$SNAP_DIR" "$dir" | sed 's/^/  /' || problem "$(basename "$dir") is not fully set up, see above"
    fi
done

if [[ $PROBLEMS -gt 0 ]]; then
    echo "$PROBLEMS problem(s) found."
    exit 1
fi
$CHECK_ONLY || echo "Done. Start a new session to load the setup."
