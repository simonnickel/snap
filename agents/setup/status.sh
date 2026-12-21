#!/usr/bin/env bash
set -uo pipefail

# Reports the status of SNAP for the folder a session starts in, as described in snap/docs/suite/agent-setup.md.
# Run by the status hook of ~/.claude/settings.json in every project of the machine. It changes no file.
# Where the local settings give the project access to other repositories, as those of snap/ do for the packages, it adds
# the git status of each and problems with the setup of the machine.
# Usage: status.sh [--hook]
#   --hook  Print the report as Claude Code SessionStart hook JSON.
# The folder is `cwd` of the hook input on stdin, or the working folder without an input.

AS_HOOK=false
case "${1:-}" in
    "") ;;
    --hook) AS_HOOK=true ;;
    *) echo "Usage: $(basename "$0") [--hook]" >&2; exit 2 ;;
esac

SCRIPT_DIR="$(cd -P "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SETUP_PROJECT="$SCRIPT_DIR/snap-setup-project/scripts/setup-project.sh"

# Bounds the fetch, so an unreachable remote does not hold up the session start.
FETCH_TIMEOUT_SECONDS=10

FOLDER=""
if [[ ! -t 0 ]]; then
    FOLDER="$(jq -r '.cwd // empty' 2> /dev/null)"
fi
[[ -n "$FOLDER" ]] || FOLDER="$(pwd)"
FOLDER="$(cd -P "$FOLDER" 2> /dev/null && pwd || echo "$FOLDER")"

# MARK: - Fetch

FAILED_FETCHES="$(mktemp -d)"
trap 'rm -rf "$FAILED_FETCHES"' EXIT

common_folder() { git -C "$1" rev-parse --path-format=absolute --git-common-dir; }

# The file that marks a failed fetch of a repository, the same for each of its worktrees.
failure_marker() { echo "$FAILED_FETCHES/$(common_folder "$1" | cksum | tr -d ' ')"; }

# Fetches the repositories in parallel, each only once, since two fetches of one repository block each other.
fetch() {
    local folder
    while IFS= read -r folder; do
        (
            GIT_TERMINAL_PROMPT=0 git -C "$folder" fetch --quiet --prune > /dev/null 2>&1 &
            pid=$!
            # Detached from the output and stopped together with its sleep, so no process holds the output open.
            (
                sleep "$FETCH_TIMEOUT_SECONDS" &
                sleeper=$!
                trap 'kill "$sleeper" 2>/dev/null; exit' TERM
                wait "$sleeper" && kill "$pid" 2>/dev/null
            ) > /dev/null 2>&1 &
            watchdog=$!
            wait "$pid" || touch "$(failure_marker "$folder")"
            kill "$watchdog" 2>/dev/null
        ) 2>/dev/null &
    done < <(for folder in "$@"; do common_folder "$folder"; done | sort -u)
    wait
}

# MARK: - Repositories

# The repositories of permissions.additionalDirectories in the local settings of the main worktree, which hold for every
# worktree, one per line.
listed_repositories() {
    local main dir
    main="$(git -C "$1" worktree list --porcelain 2>/dev/null | sed -n '1s/^worktree //p')"
    [[ -n "$main" && -f "$main/.claude/settings.local.json" ]] || return 0
    jq -r '.permissions.additionalDirectories[]?' "$main/.claude/settings.local.json" 2>/dev/null | while IFS= read -r dir; do
        [[ "$dir" == /* && -e "$dir/.git" ]] && echo "${dir%/}"
    done
}

# The git status of the repositories.
repositories_report() {
    local dir name details branch upstream ahead behind status line x y
    local staged modified untracked conflicted
    for dir in "$@"; do
        name="$(basename "$dir")"
        details=()

        branch="$(git -C "$dir" symbolic-ref --short -q HEAD || echo "detached")"
        upstream="$(git -C "$dir" rev-parse --abbrev-ref --symbolic-full-name '@{u}' 2>/dev/null)"

        if [[ -z "$upstream" ]]; then
            details+=("no upstream")
        else
            read -r ahead behind < <(git -C "$dir" rev-list --left-right --count HEAD...@{u})
            [[ "$ahead" -gt 0 ]] && details+=("$ahead to push")
            [[ "$behind" -gt 0 ]] && details+=("$behind to pull")
        fi

        staged=0; modified=0; untracked=0; conflicted=0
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
        done < <(git -C "$dir" status --porcelain)
        [[ "$conflicted" -gt 0 ]] && details+=("$conflicted conflicted")
        [[ "$staged" -gt 0 ]] && details+=("$staged staged")
        [[ "$modified" -gt 0 ]] && details+=("$modified modified")
        [[ "$untracked" -gt 0 ]] && details+=("$untracked untracked")

        [[ -e "$(failure_marker "$dir")" ]] && details+=("fetch failed")

        if [[ ${#details[@]} -eq 0 ]]; then
            status="✓ clean"
        else
            status="$(IFS=,; echo "${details[*]}" | sed 's/,/, /g')"
        fi
        printf '%-22s %-14s %s\n' "$name" "$branch" "$status"
    done
}

# The problems with the setup of the machine. The full output is available through setup-machine.sh --check.
machine_report() {
    local output
    if output="$("$SCRIPT_DIR/setup-machine.sh" --check 2>&1)"; then
        echo "✓ The machine is set up."
    else
        echo "Setup of the machine, run $SCRIPT_DIR/setup-machine.sh:"
        # Without a reported problem, the check itself failed.
        grep '^✗' <<< "$output" || echo "✗ $output"
    fi
}

# MARK: - Checkout

# Whether the checkout is behind its remote.
checkout_report() {
    local checkout="$1" upstream behind
    upstream="$(git -C "$checkout" rev-parse --abbrev-ref --symbolic-full-name '@{u}' 2>/dev/null)"
    if [[ -e "$(failure_marker "$checkout")" ]]; then
        echo "✗ The fetch of $checkout failed, so whether it is behind its remote is unknown."
    elif [[ -z "$upstream" ]]; then
        echo "The checkout $checkout has no upstream."
    else
        behind="$(git -C "$checkout" rev-list --count HEAD..@{u})"
        if [[ "$behind" -gt 0 ]]; then
            echo "✗ The checkout $checkout is $behind commit(s) behind $upstream. Pull it to update SNAP."
        else
            echo "✓ The checkout $checkout is up to date with $upstream."
        fi
    fi
}

# MARK: - Report

setup="$("$SETUP_PROJECT" --check "$FOLDER")"
checkout="$(sed -n 's/^Checkout: //p' <<< "$setup")"

# The repository of the session comes first in the overview.
repositories=()
while IFS= read -r repository; do repositories+=("$repository"); done < <(listed_repositories "$FOLDER")
if [[ ${#repositories[@]} -gt 0 ]]; then
    repositories=("$(git -C "$FOLDER" rev-parse --show-toplevel)" "${repositories[@]}")
fi

fetch ${checkout:+"$checkout"} ${repositories[@]+"${repositories[@]}"}

report="$(
    grep -v '^Checkout: ' <<< "$setup"
    [[ -n "$checkout" ]] && checkout_report "$checkout"
    if [[ ${#repositories[@]} -gt 0 ]]; then
        echo
        repositories_report "${repositories[@]}"
        echo
        machine_report
    fi
)"$'\n'

if $AS_HOOK; then
    jq -n --arg report "$report" '{
        systemMessage: ("SNAP status\n" + $report),
        hookSpecificOutput: {
            hookEventName: "SessionStart",
            additionalContext: ("Status of SNAP at session start:\n" + $report)
        }
    }'
else
    printf '%s' "$report"
fi
