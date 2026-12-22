#!/usr/bin/env bash
set -uo pipefail

# Reports the status of SNAP for the folder a session starts in, as described in snap/docs/suite/agent-setup.md: whether
# the project enables SNAP and is set up, and whether the checkout of snap/ it reads is behind its remote.
# Run by the status hook of ~/.claude/settings.json in every project of the machine. It fetches the checkout and changes
# no file.
# Usage: status-project.sh [--hook]
#   --hook  Print the report as Claude Code SessionStart hook JSON.
# The folder is `cwd` of the hook input on stdin, or the working folder without an input.

usage() { echo "Usage: $(basename "$0") [--hook]" >&2; exit 2; }

AS_HOOK=false
while [[ $# -gt 0 ]]; do
    case "$1" in
        --hook) AS_HOOK=true ;;
        *) usage ;;
    esac
    shift
done

SCRIPT_DIR="$(cd -P "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SETUP_PROJECT="$SCRIPT_DIR/snap-setup-project/scripts/setup-project.sh"

FOLDER=""
if [[ ! -t 0 ]]; then
    FOLDER="$(jq -r '.cwd // empty' 2> /dev/null)"
fi
[[ -n "$FOLDER" ]] || FOLDER="$(pwd)"

upstream_of() { git -C "$1" rev-parse --abbrev-ref --symbolic-full-name '@{u}' 2> /dev/null; }

# Whether the checkout is behind its remote. Leaves out its path, which the report of setup-project.sh names.
checkout_report() {
    local checkout="$1" upstream behind
    if upstream_of "$checkout" > /dev/null && ! "$SCRIPT_DIR/fetch.sh" "$checkout"; then
        echo "✗ Fetch of the checkout failed, so whether it is behind its remote is unknown."
    # Read after the fetch, which removes the upstream of a branch that was deleted on the remote.
    elif ! upstream="$(upstream_of "$checkout")"; then
        echo "Checkout has no upstream."
    else
        behind="$(git -C "$checkout" rev-list --count HEAD..@{u})"
        if [[ "$behind" -gt 0 ]]; then
            echo "✗ Checkout is $behind commit(s) behind $upstream. Pull it to update SNAP."
        else
            echo "✓ Checkout is up to date with $upstream."
        fi
    fi
}

# With its errors, so a check that cannot run is reported.
setup="$("$SETUP_PROJECT" --check "$FOLDER" 2>&1)"
checkout="$(sed -n 's/^Checkout: //p' <<< "$setup")"
report="$(
    lines="$(grep -v '^Checkout: ' <<< "$setup")"
    head -1 <<< "$lines"
    # Below the first line, which names the checkout.
    [[ -n "$checkout" ]] && checkout_report "$checkout"
    tail -n +2 <<< "$lines"
)"

if $AS_HOOK; then
    jq -n --arg report "$report" '{
        systemMessage: ("SNAP status\n" + $report),
        hookSpecificOutput: {
            hookEventName: "SessionStart",
            additionalContext: ("Status of SNAP at session start:\n" + $report)
        }
    }'
else
    echo "$report"
fi
