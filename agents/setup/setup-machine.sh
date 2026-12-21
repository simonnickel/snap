#!/usr/bin/env bash
set -euo pipefail

# Sets up a machine for SNAP with the checkout it runs from, as described in snap/docs/suite/agent-setup.md. It has to be
# the main worktree of the checkout, since the machine would break once another worktree is removed.
# Run by the user, once per machine and after a skill is added or removed. With --check, also run by status-suite.sh at
# the start of a session in snap/ and by the skill snap-suite-check.
# - Links the skill snap-setup-project into ~/.claude/skills/ and adds the status hook to ~/.claude/settings.json.
# - Clones each package of packages.json that is missing next to snap/. It changes nothing in the Git state of the others.
# - Sets up snap/ and every package with setup-project.sh, since their links are local and missing in a clone. This saves
#   running the skill snap-setup-project in each of them.
# - Gives sessions in snap/ access to the packages.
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
SETUP_PROJECT="$SCRIPT_DIR/snap-setup-project/scripts/setup-project.sh"
MAIN="$(cd -P "$(git -C "$CHECKOUT" worktree list --porcelain | sed -n '1s/^worktree //p')" && pwd)"
if [[ "$CHECKOUT" != "$MAIN" ]]; then
    echo "✗ $CHECKOUT is a worktree. Run $MAIN/agents/setup/setup-machine.sh, since the whole machine would point to the worktree." >&2
    exit 1
fi
WORKSPACE="$(dirname "$CHECKOUT")"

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

# MARK: - Machine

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

# MARK: - Repositories

set_up_repository() {
    local dir="$1" name output line succeeded=true
    name="$(basename "$dir")"
    if $CHECK_ONLY; then
        if output="$("$SETUP_PROJECT" --check --checkout "$CHECKOUT" "$dir" 2>&1)"; then
            ok "$name is set up."
        else
            while IFS= read -r line; do problem "$name: ${line#✗ }"; done < <(grep '^✗ ' <<< "$output" || echo "$output")
        fi
    else
        echo "Setting up $name:"
        output="$("$SETUP_PROJECT" --checkout "$CHECKOUT" "$dir" 2>&1)" || succeeded=false
        sed 's/^/  /' <<< "$output"
        if grep -q '^+ ' <<< "$output"; then CHANGED=true; fi
        $succeeded || problem "$name is not fully set up, see above."
    fi
}

# Clones a package that is missing. Returns 0 only if it is there afterwards.
ensure_clone() {
    local url="$1" dir="$2"
    [[ -e "$dir" ]] && return 0
    fixes "The package $dir is missing." "Cloning $url to $dir." || return 1
    # Without a prompt, a URL that needs a login is reported instead of holding up the setup.
    if ! GIT_TERMINAL_PROMPT=0 git clone --quiet "$url" "$dir"; then
        problem "$url could not be cloned to $dir, see above."
        return 1
    fi
}

set_up_repository "$CHECKOUT"

PACKAGES=()
urls="$(jq -r '.packages[].url' "$CHECKOUT/packages.json")"
while IFS= read -r url <&3; do
    dir="$WORKSPACE/$(basename "$url" .git)"
    ensure_clone "$url" "$dir" || continue
    # setup-project.sh would add only the import of the global layer.
    if ! grep -q '^@\.snap/AGENTS-suite\.md' "$dir/AGENTS.md" 2> /dev/null; then
        problem "$dir/AGENTS.md does not import the suite layer. Add the imports of package-template/AGENTS.md of snap/ and commit them."
        continue
    fi
    PACKAGES+=("$dir")
    set_up_repository "$dir"
done 3<<< "$urls"

# MARK: - Access to the packages

# Lets a session in snap/ work in every package, in the local settings, which reach every worktree of snap/.
settings="$CHECKOUT/.claude/settings.local.json"
packages="$(printf '%s\n' ${PACKAGES[@]+"${PACKAGES[@]}"} | jq -Rn '[inputs | select(length > 0)]')"
content="$([[ -s "$settings" ]] && cat "$settings" || echo '{}')"
if ! missing="$(jq -r --argjson packages "$packages" '
        ($packages - (.permissions.additionalDirectories // []))[]' <<< "$content" 2> /dev/null)"; then
    problem "$settings has no valid format, so the access to the packages is unknown. Fix it and re-run."
elif [[ -z "$missing" ]]; then
    ok "$settings gives access to every package that is set up."
elif fixes "$settings gives no access to: ${missing//$'\n'/, }." "Added to $settings the access to: ${missing//$'\n'/, }."; then
    mkdir -p "$(dirname "$settings")"
    updated="$(jq --argjson packages "$packages" '
        .permissions.additionalDirectories |= (. // []) + ($packages - (. // []))' <<< "$content")"
    echo "$updated" > "$settings"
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
