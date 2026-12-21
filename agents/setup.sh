#!/usr/bin/env bash
set -euo pipefail

# Sets up a machine for SNAP with the checkout it runs from, as described in snap/docs/suite/agent-setup.md.
# Run by the user, once per machine and after a skill is added or removed:
# - Links the check and the skill snap-setup into ~/.claude/.
# - Sets up snap/ and every package next to it with setup-project.sh.
# - Gives sessions in snap/ access to the packages.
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
MAIN_DIR="$(cd -P "$(git -C "$SNAP_DIR" worktree list --porcelain | sed -n '1s/^worktree //p')" && pwd)"
WORKSPACE_DIR="$(dirname "$MAIN_DIR")"

PROBLEMS=0

ok() { echo "✓ $1"; }
fixed() { echo "+ $1"; }
problem() { echo "✗ $1"; PROBLEMS=$((PROBLEMS + 1)); }

# Links a path to its target. What is in its place is replaced only with `owned`, since it may hold content of the user.
ensure_link() {
    local path="$1" target="$2" owned="$3"
    if [[ -L "$path" && "$(readlink "$path")" == "$target" ]]; then
        ok "$path links to $target"
    elif [[ -e "$path" && ! -L "$path" ]] && ! $owned; then
        problem "$path is no link. Move its content elsewhere, remove it and re-run."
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

ensure_link "$HOME/.claude/CLAUDE.md" "$SETUP_DIR/check.md" false
ensure_link "$HOME/.claude/skills/snap-setup" "$SETUP_DIR/snap-setup" true

# MARK: - Repositories

is_package() { grep -q '^@\.snap/AGENTS-suite\.md' "$1/AGENTS.md" 2> /dev/null; }

# snap/ and every repository of the workspace folder whose AGENTS.md imports the suite layer, set up with this checkout.
PACKAGES=()
for dir in "$WORKSPACE_DIR"/*/; do
    dir="$(cd -P "$dir" && pwd)"
    [[ -e "$dir/.git" ]] || continue
    if [[ "$dir" != "$MAIN_DIR" ]]; then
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
settings="$MAIN_DIR/.claude/settings.local.json"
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
