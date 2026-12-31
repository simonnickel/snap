#!/usr/bin/env bash
set -euo pipefail

# Sets up the suite on a machine with the checkout it runs from, as described in snap/docs/suite/agent-setup.md. It has to
# be the main worktree of the checkout, since the packages would break once another worktree is removed.
# Run by the user. With --check, also run by status-suite.sh at the start of a session in snap/.
# - Clones each package of packages.json that is missing next to snap/. It changes nothing in the Git state of the others.
# - Sets up snap/ and every repository of the suite next to it with setup-project.sh, since their links are local and
#   missing in a clone. This saves running the skill snap-setup-project in each of them.
# - Gives sessions in snap/ access to these repositories.
# Usage: setup-suite.sh [--check | --approve]
#   --check    Report what differs from the expected setup without changing anything.
#   --approve  Store the approval a session needs to load the instructions, for every repository.

usage() { echo "Usage: $(basename "$0") [--check | --approve]" >&2; exit 2; }

CHECK_ONLY=false
APPROVE=""
while [[ $# -gt 0 ]]; do
    case "$1" in
        --check) CHECK_ONLY=true ;;
        --approve) APPROVE="--approve" ;;
        *) usage ;;
    esac
    shift
done

if $CHECK_ONLY && [[ -n "$APPROVE" ]]; then usage; fi

SCRIPT_DIR="$(cd -P "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CHECKOUT="$(cd -P "$SCRIPT_DIR/../.." && pwd)"
SETUP_PROJECT="$SCRIPT_DIR/snap-setup-project/scripts/setup-project.sh"
MAIN="$(cd -P "$(git -C "$CHECKOUT" worktree list --porcelain | sed -n '1s/^worktree //p')" && pwd)"
if [[ "$CHECKOUT" != "$MAIN" ]]; then
    echo "✗ $CHECKOUT is a worktree. Run $MAIN/agents/setup/setup-suite.sh, since every package would point to the worktree." >&2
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
        output="$("$SETUP_PROJECT" ${APPROVE:+"$APPROVE"} --checkout "$CHECKOUT" "$dir" 2>&1)" || succeeded=false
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

if ! urls="$(jq -r '.packages[].url' "$CHECKOUT/packages.json" 2> /dev/null)"; then
    problem "$CHECKOUT/packages.json could not be read, so the packages are unknown. Fix it and re-run."
    exit 1
fi
while IFS= read -r url <&3; do
    dir="$WORKSPACE/$(basename "$url" .git)"
    ensure_clone "$url" "$dir" || continue
    # Without the import, it does not count as a repository of the suite below.
    if ! grep -q '^@\.snap/AGENTS-suite\.md' "$dir/AGENTS.md" 2> /dev/null; then
        problem "$dir/AGENTS.md does not import the suite layer. Add the imports of package-template/AGENTS.md of snap/ and commit them."
    fi
done 3<<< "$urls"

REPOSITORIES=()
while IFS= read -r dir <&3; do
    [[ "$dir" != "$CHECKOUT" ]] || continue
    REPOSITORIES+=("$dir")
    set_up_repository "$dir"
done 3< <("$SCRIPT_DIR/suite-repositories.sh" "$WORKSPACE")

# MARK: - Access to the repositories

# Lets a session in snap/ work in every repository, in the local settings, which reach every worktree of snap/.
settings="$CHECKOUT/.claude/settings.local.json"
repositories="$(printf '%s\n' ${REPOSITORIES[@]+"${REPOSITORIES[@]}"} | jq -Rn '[inputs | select(length > 0)]')"
content="$([[ -s "$settings" ]] && cat "$settings" || echo '{}')"
if ! missing="$(jq -r --argjson repositories "$repositories" '
        ($repositories - (.permissions.additionalDirectories // []))[]' <<< "$content" 2> /dev/null)"; then
    problem "$settings has no valid format, so the access to the repositories is unknown. Fix it and re-run."
elif [[ -z "$missing" ]]; then
    ok "$settings gives access to every repository of the suite."
elif fixes "$settings gives no access to: ${missing//$'\n'/, }." "Added to $settings the access to: ${missing//$'\n'/, }."; then
    mkdir -p "$(dirname "$settings")"
    updated="$(jq --argjson repositories "$repositories" '
        .permissions.additionalDirectories |= (. // []) + ($repositories - (. // []))' <<< "$content")"
    echo "$updated" > "$settings"
fi

if [[ $PROBLEMS -gt 0 ]]; then
    echo "$PROBLEMS problem(s) found."
    exit 1
fi
if $CHANGED; then
    echo "Done. Start a new session to load the setup."
elif ! $CHECK_ONLY; then
    echo "✓ Suite is set up. Nothing to change."
fi
