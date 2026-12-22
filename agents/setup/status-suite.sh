#!/usr/bin/env bash
set -uo pipefail

# Reports the status of the suite, as described in snap/docs/suite/agent-setup.md: the git status of the main
# worktree of snap/ and of every package next to it, and what differs from the setup of the suite.
# Run by the hook of snap/.claude/settings.json at the start of a session in snap/ or one of its worktrees. It fetches the
# packages and changes no file. It does not fetch snap/, since status-project.sh already does at the same time, and a
# second fetch would block on the first.
# Usage: status-suite.sh [--hook]
#   --hook  Print the report as Claude Code SessionStart hook JSON.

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
# The packages lie next to the main worktree, and the suite is set up from it.
MAIN="$(git -C "$SCRIPT_DIR" worktree list --porcelain | sed -n '1s/^worktree //p')"
SETUP_SUITE="$MAIN/agents/setup/setup-suite.sh"

has_upstream() { git -C "$1" rev-parse '@{u}' > /dev/null 2>&1; }

# The name, the branch and the git status of a repository, separated by tabs. Fetches it first, apart from snap/.
repository_report() {
    local dir="$1" branch ahead behind line x y details=()
    local staged=0 modified=0 untracked=0 conflicted=0

    if [[ "$dir" != "$MAIN" ]] && has_upstream "$dir" && ! "$SCRIPT_DIR/fetch.sh" "$dir"; then details+=("fetch failed"); fi
    # Checked after the fetch, which removes the upstream of a branch that was deleted on the remote.
    if has_upstream "$dir"; then
        read -r ahead behind < <(git -C "$dir" rev-list --left-right --count HEAD...@{u})
        [[ "$ahead" -gt 0 ]] && details+=("$ahead to push")
        [[ "$behind" -gt 0 ]] && details+=("$behind to pull")
    else
        details+=("no upstream")
    fi

    # Without the optional locks, git does not write its index, which could collide with a Git client.
    while IFS= read -r line; do
        x="${line:0:1}"; y="${line:1:1}"
        if [[ "$x$y" == "??" ]]; then
            untracked=$((untracked + 1))
        elif [[ "$x" == "U" || "$y" == "U" || "$x$y" == "AA" || "$x$y" == "DD" ]]; then
            conflicted=$((conflicted + 1))
        else
            [[ "$x" != " " ]] && staged=$((staged + 1))
            [[ "$y" != " " ]] && modified=$((modified + 1))
        fi
    done < <(git --no-optional-locks -C "$dir" status --porcelain)
    [[ "$conflicted" -gt 0 ]] && details+=("$conflicted conflicted")
    [[ "$staged" -gt 0 ]] && details+=("$staged staged")
    [[ "$modified" -gt 0 ]] && details+=("$modified modified")
    [[ "$untracked" -gt 0 ]] && details+=("$untracked untracked")

    branch="$(git -C "$dir" symbolic-ref --short -q HEAD || echo "detached")"
    [[ ${#details[@]} -gt 0 ]] || details=("✓ clean")
    printf '%s\t%s\t%s\n' "$(basename "$dir")" "$branch" "$(IFS=,; echo "${details[*]}" | sed 's/,/, /g')"
}

# Each repository in parallel, so the fetches take as long as the slowest one. The setup of the suite reports a missing
# package.
repositories_report() {
    local rows url dir
    rows="$(mktemp -d)"
    repository_report "$MAIN" > "$rows/$(basename "$MAIN")" &
    while IFS= read -r url; do
        dir="$(dirname "$MAIN")/$(basename "$url" .git)"
        [[ -e "$dir/.git" ]] && repository_report "$dir" > "$rows/$(basename "$dir")" &
    done < <(jq -r '.packages[].url' "$MAIN/packages.json" 2> /dev/null)
    wait
    cat "$rows"/* 2> /dev/null | column -t -s $'\t'
    rm -rf "$rows"
}

suite_report() {
    local output
    if output="$("$SETUP_SUITE" --check 2>&1)"; then
        echo "✓ The suite is set up."
    else
        echo "Setup of the suite, run $SETUP_SUITE:"
        # Everything but what is fine, so an error that ends the check early is shown next to the reported problems.
        grep -v '^✓' <<< "$output" || echo "✗ The check failed without a reason."
    fi
}

report="$(
    repositories_report
    echo
    suite_report
)"

if $AS_HOOK; then
    jq -n --arg report "$report" '{
        systemMessage: ("Suite status\n" + $report),
        hookSpecificOutput: {
            hookEventName: "SessionStart",
            additionalContext: ("Status of the SNAP suite at session start:\n" + $report)
        }
    }'
else
    echo "$report"
fi
